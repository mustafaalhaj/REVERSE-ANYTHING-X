from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

from .binary_formats import FormatError, write_binary_report
from .evidence import build_evidence_index


@dataclass
class ToolResult:
    tool: str
    status: str
    command: list[str]
    output_dir: str
    return_code: int | None = None
    duration_seconds: float = 0.0
    detail: str = ""


def _which(names: Iterable[str]) -> str | None:
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    return None


def _tool_candidates(name: str) -> tuple[str, ...]:
    windows = os.name == "nt"
    if name == "ghidra":
        launcher = "analyzeHeadless.bat" if windows else "analyzeHeadless"
        home = os.environ.get("GHIDRA_HOME")
        candidates = [launcher]
        if home:
            candidates.extend([str(Path(home) / "support" / launcher),
                               str(Path(home) / "Ghidra" / "support" / launcher)])
        return tuple(candidates)
    if name == "jadx":
        launcher = "jadx.bat" if windows else "jadx"
        home = os.environ.get("JADX_HOME")
        candidates = ["jadx.exe", launcher]
        if home:
            candidates.insert(1, str(Path(home) / "bin" / "jadx.exe"))
            candidates.append(str(Path(home) / "bin" / launcher))
        return tuple(candidates)
    if name == "apktool":
        return ("apktool.bat", "apktool") if windows else ("apktool",)
    if name == "ilspycmd":
        return ("ilspycmd.exe", "ilspycmd") if windows else ("ilspycmd",)
    if name == "radare2":
        return ("r2.exe", "r2") if windows else ("r2",)
    if name == "rea":
        return ("rea.cmd", "rea.exe", "rea") if windows else ("rea",)
    return (name,)


def discover_tool(name: str) -> str | None:
    """Find an installed command using PATH and supported environment variables."""
    return _which(_tool_candidates(name))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_managed_dotnet_pe(path: Path) -> bool:
    """Best-effort PE CLI data-directory check; never loads or executes the target."""
    try:
        with path.open("rb") as stream:
            data = stream.read(2 * 1024 * 1024)
        if len(data) < 0x40 or data[:2] != b"MZ":
            return False
        pe = int.from_bytes(data[0x3C:0x40], "little")
        if pe + 24 > len(data) or data[pe:pe + 4] != b"PE\0\0":
            return False
        optional_size = int.from_bytes(data[pe + 20:pe + 22], "little")
        opt = pe + 24
        magic = int.from_bytes(data[opt:opt + 2], "little")
        if magic == 0x10B:
            count_offset, directory_offset = 92, 96
        elif magic == 0x20B:
            count_offset, directory_offset = 108, 112
        else:
            return False
        if optional_size < directory_offset + 15 * 8 or opt + optional_size > len(data):
            return False
        directory_count = int.from_bytes(data[opt + count_offset:opt + count_offset + 4], "little")
        if directory_count <= 14:
            return False
        entry = opt + directory_offset + 14 * 8
        rva = int.from_bytes(data[entry:entry + 4], "little")
        size = int.from_bytes(data[entry + 4:entry + 8], "little")
        return rva != 0 and size != 0
    except (OSError, ValueError, IndexError):
        return False

def detect_target(path: Path) -> str:
    """Classify by signature first, using extension only for package/source hints."""
    ext = path.suffix.lower()
    try:
        with path.open("rb") as stream:
            head = stream.read(4096)
    except OSError:
        head = b""
    if head.startswith(b"MZ"):
        return "dotnet" if is_managed_dotnet_pe(path) else "native-pe"
    if head.startswith(b"\x7fELF"):
        return "native-elf"
    if head[:4] in {b"\xfe\xed\xfa\xce", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xcf",
                    b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca"}:
        return "native-macho"
    if ext == ".apk":
        return "android"
    if ext == ".aab":
        return "android-bundle"
    if ext == ".ipa":
        return "ios-package"
    if ext in {".jar", ".war", ".ear"}:
        return "java-archive"
    if ext in {".so", ".dylib", ".o", ".a"}:
        return "native-library"
    if ext in {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".css", ".map", ".asar"}:
        return "web-source"
    return "unknown"


def _command_for_batch(executable: str, args: list[str]) -> list[str]:
    if os.name == "nt" and executable.lower().endswith((".bat", ".cmd")):
        # Batch files are interpreted by cmd.exe even when subprocess uses shell=False.
        # Reject untrusted cmd metacharacters rather than risking argument re-interpretation.
        unsafe = set("&|<>^%!\r\n")
        if any(any(char in value for char in unsafe) for value in [executable, *args]):
            raise ValueError("Batch-wrapper arguments contain cmd.exe metacharacters. Move the workspace/sample to a path without &, |, <, >, ^, %, or !.")
        return [os.environ.get("COMSPEC", "cmd.exe"), "/d", "/v:off", "/c", executable, *args]
    return [executable, *args]


def _run(tool: str, executable: str, args: list[str], output_dir: Path, timeout: int) -> ToolResult:
    """Run a local static-analysis CLI without a shell and stream logs to disk."""
    output_dir.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    try:
        command = _command_for_batch(executable, args)
        with (output_dir / "stdout.log").open("w", encoding="utf-8", errors="replace") as stdout, \
             (output_dir / "stderr.log").open("w", encoding="utf-8", errors="replace") as stderr:
            completed = subprocess.run(command, stdout=stdout, stderr=stderr, text=True,
                                       timeout=timeout, check=False, cwd=str(output_dir))
        duration = round(time.monotonic() - started, 3)
        status = "success" if completed.returncode == 0 else "failed"
        detail = "" if status == "success" else "Review stderr.log and verify the installed engine version."
        return ToolResult(tool, status, command, str(output_dir), completed.returncode, duration, detail)
    except ValueError as exc:
        return ToolResult(tool, "error", [], str(output_dir), detail=str(exc))
    except subprocess.TimeoutExpired:
        return ToolResult(tool, "timeout", command, str(output_dir),
                          duration_seconds=round(time.monotonic() - started, 3),
                          detail=f"Timed out after {timeout} seconds; partial logs were preserved.")
    except OSError as exc:
        return ToolResult(tool, "error", command, str(output_dir),
                          duration_seconds=round(time.monotonic() - started, 3),
                          detail=f"{type(exc).__name__}: {exc}")


def _missing(name: str, output: Path, detail: str) -> ToolResult:
    return ToolResult(name, "not-found", [], str(output), detail=detail)


def _not_implemented(name: str, output: Path, detail: str) -> ToolResult:
    return ToolResult(name, "not-implemented", [], str(output), detail=detail)


def _run_ghidra(executable: str, staged: Path, root: Path, safe_stem: str, timeout: int) -> ToolResult:
    project = root / "ghidra-project"
    exports = root / "ghidra-evidence"
    run_dir = root / "ghidra-run"
    project.mkdir(parents=True, exist_ok=True)
    exports.mkdir(parents=True, exist_ok=True)
    script_dir = Path(__file__).resolve().parent / "ghidra_scripts"
    script = script_dir / "RaxExport.java"
    args = [str(project), f"RAX_{safe_stem}", "-import", str(staged),
            "-analysisTimeoutPerFile", str(timeout), "-scriptPath", str(script_dir)]
    if script.is_file():
        args.extend(["-postScript", script.name, str(exports)])
    return _run("ghidra", executable, args, run_dir, timeout + 120)


def _run_radare2(executable: str, staged: Path, root: Path, timeout: int) -> ToolResult:
    out = root / "radare2"
    result = _run("radare2", executable,
                  ["-A", "-q", "-c", "ij;aflj;q", str(staged)], out, timeout)
    stdout = out / "stdout.log"
    if result.status == "success" and stdout.is_file():
        raw = stdout.read_text(encoding="utf-8", errors="replace")
        # radare2 may print more than one JSON value; preserve raw output if parsing is ambiguous.
        decoder = json.JSONDecoder()
        values, pos = [], 0
        while pos < len(raw):
            while pos < len(raw) and (raw[pos].isspace() or raw[pos] == ";"):
                pos += 1
            if pos >= len(raw):
                break
            try:
                value, end = decoder.raw_decode(raw, pos)
            except json.JSONDecodeError:
                break
            values.append(value)
            pos = end
        if values:
            (out / "radare2_evidence.json").write_text(json.dumps(values, indent=2), encoding="utf-8")
        else:
            result.detail = "Command completed; output was retained as raw text because JSON could not be parsed reliably."
    return result


def run_deep_analysis(target: Path, workspace: Path, timeout: int = 1800,
                      rea_function: str | None = None, rea_provider: str = "ghidra") -> dict:
    """Run selected local static engines against a verified staged copy under ANALYSIS."""
    if timeout < 1 or timeout > 86400:
        raise ValueError("timeout must be between 1 and 86400 seconds")
    if rea_provider not in {"ghidra", "hopper", "ida"}:
        raise ValueError("REA provider must be one of: ghidra, hopper, ida")
    if rea_function is not None and (not rea_function.strip() or rea_function.startswith("-") or any(ch in rea_function for ch in "\r\n")):
        raise ValueError("REA function must be a non-empty function name or address, not a CLI option or multiline value.")
    workspace = workspace.expanduser().resolve()
    input_root = (workspace / "INPUT").resolve()
    candidate = Path(os.path.abspath(target.expanduser()))
    if not candidate.is_file():
        raise ValueError("Target must be an existing file inside WORKSPACE/INPUT.")
    # Check the caller-supplied path before canonicalising it; then compare
    # canonical paths so Windows short/long path aliases are handled safely.
    cursor = candidate
    while True:
        if cursor.is_symlink():
            raise ValueError("Symbolic links are not accepted as analysis targets.")
        if cursor.resolve() == input_root:
            break
        if cursor.parent == cursor:
            break
        cursor = cursor.parent
    target = candidate.resolve(strict=True)
    try:
        target.relative_to(input_root)
    except ValueError as exc:
        raise ValueError("Target must be inside WORKSPACE/INPUT.") from exc

    before = sha256_file(target)
    kind = detect_target(target)
    if rea_function and kind not in {"native-pe", "native-elf", "native-macho", "native-library"}:
        raise ValueError("--rea-function is currently supported for native PE/ELF/Mach-O binaries only.")
    safe_stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", target.stem)[:48] or "target"
    safe_label = re.sub(r"[^A-Za-z0-9_.-]+", "_", target.name)[:60] or "target"
    root = workspace / "ANALYSIS" / "deep" / f"{safe_label}_{before[:12]}"
    staged_dir = root / "input"
    staged_dir.mkdir(parents=True, exist_ok=True)
    staged = staged_dir / target.name
    if not staged.exists() or sha256_file(staged) != before:
        shutil.copyfile(target, staged)
    if sha256_file(staged) != before or sha256_file(target) != before:
        raise RuntimeError("Input changed while staging; analysis was stopped before any engine was launched.")

    results: list[ToolResult] = []
    selected: list[str] = []
    metadata: dict = {}
    if kind in {"native-pe", "native-elf", "native-macho", "native-library"}:
        try:
            metadata = write_binary_report(staged, root)
        except (OSError, FormatError) as exc:
            results.append(ToolResult("binary-metadata", "failed", [], str(root), detail=str(exc)))

    if kind == "android":
        selected = ["jadx", "apktool"]
        jobs = [
            ("jadx", ["-d", str(root / "jadx"), str(staged)], root / "jadx"),
            ("apktool", ["d", "-f", str(staged), "-o", str(root / "apktool")], root / "apktool"),
        ]
        for name, args, output in jobs:
            executable = discover_tool(name)
            results.append(_run(name, executable, args, root / f"{name}-run", timeout) if executable
                           else _missing(name, output, f"Install {name} and add its CLI to PATH."))

    elif kind in {"native-pe", "native-elf", "native-macho", "native-library"}:
        selected = ["binary-metadata", "ghidra", "radare2"]
        ghidra = discover_tool("ghidra")
        results.append(_run_ghidra(ghidra, staged, root, safe_stem, timeout) if ghidra
                       else _missing("ghidra", root / "ghidra-project", "Set GHIDRA_HOME or add analyzeHeadless to PATH."))
        radare = discover_tool("radare2")
        results.append(_run_radare2(radare, staged, root, timeout) if radare
                       else _missing("radare2", root / "radare2", "Install radare2 and add r2 to PATH."))

    elif kind == "dotnet":
        selected = ["ilspycmd", "ghidra"]
        ilspy = discover_tool("ilspycmd")
        args = ["-p", "-o", str(root / "ilspy"), str(staged)]
        results.append(_run("ilspycmd", ilspy, args, root / "ilspy-run", timeout) if ilspy
                       else _missing("ilspycmd", root / "ilspy", "Install the ILSpy command-line tool."))
        ghidra = discover_tool("ghidra")
        results.append(_run_ghidra(ghidra, staged, root, safe_stem, timeout) if ghidra
                       else _missing("ghidra", root / "ghidra-project", "Optional cross-inspection: set GHIDRA_HOME or PATH."))

    elif kind == "android-bundle":
        results.append(_not_implemented(kind, root, "AAB is detected but bundletool-based extraction is not yet integrated."))
    elif kind == "ios-package":
        results.append(_not_implemented(kind, root, "IPA is detected; dedicated automated extraction and Mach-O correlation are planned."))
    elif kind == "java-archive":
        results.append(_not_implemented(kind, root, "JAR/WAR/EAR are detected; dedicated archive and bytecode indexing is planned."))
    elif kind == "web-source" and target.suffix.lower() == ".asar":
        selected = ["rea"]
        rea = discover_tool("rea")
        if rea:
            results.append(_run("rea", rea, ["analyze-javascript-application", str(staged), "--json"], root / "rea", timeout))
        else:
            results.append(_missing("rea", root / "rea", "Install REA CLI and Node.js; see docs/REA_INTEGRATION.md."))
    elif kind == "web-source":
        results.append(_not_implemented("web-static", root, "Single source files are inventoried only; REA JavaScript analysis expects an application directory or ASAR archive."))
    else:
        results.append(_not_implemented("format-detection", root, "Unknown format; no external engine was launched."))

    if rea_function:
        rea = discover_tool("rea")
        if rea:
            results.append(_run("rea", rea, ["function", str(staged), rea_function,
                                             "--provider", rea_provider, "--json"], root / "rea-function", timeout))
            if "rea" not in selected:
                selected.append("rea")
        else:
            results.append(_missing("rea", root / "rea-function", "Install the REA CLI; see docs/REA_INTEGRATION.md."))

    handoff_lines = [
        "# Optional REA Agent Handoff", "",
        f"- Target type: **{kind}**",
        f"- Staged target: `{staged}`",
        "- REA is an optional companion MCP/CLI agent, not a bundled dependency.",
        "- It analyses locally; its model provider receives the results according to that provider's data policy.",
        "",
    ]
    if kind in {"native-pe", "native-elf", "native-macho", "native-library"}:
        handoff_lines += [
            "## Native investigation",
            "",
            "Install and configure REA, then choose a function name or address from the Ghidra exports or your own inspection.",
            "",
            f'`rea function "{staged}" {rea_function or "FUNCTION_OR_ADDRESS"} --provider {rea_provider} --json`',
            "",
            "Suggested agent prompt:",
            "",
            f'Use REA to inspect `{staged}`. Start with a binary overview, list candidate functions and strings, then trace one behaviour through callers, callees, pseudocode, assembly and referenced constants. Cite exact addresses and distinguish tool output from inference. Do not execute the target.',
        ]
    elif kind == "web-source" and target.suffix.lower() == ".asar":
        handoff_lines += [
            "## JavaScript / Electron investigation",
            "",
            f'`rea analyze-javascript-application "{staged}" --json`',
            "",
            "Suggested agent prompt:",
            "",
            f'Use REA to map modules, imports, IPC channels and source locations in `{staged}`. Trace one user-visible feature end to end and cite the exact source locations. Do not launch the application.',
        ]
    else:
        handoff_lines += [
            "## Companion investigation",
            "",
            "Use the REA MCP server with the original target path and a focused question. Select a workflow supported by the installed REA release and provider.",
        ]
    (root / "REA_HANDOFF.md").write_text("\n".join(handoff_lines) + "\n", encoding="utf-8")

    evidence_index = build_evidence_index(root)
    rea_attempted = any(item.tool == "rea" and item.status != "not-found" for item in results)
    after = sha256_file(target)
    if after != before:
        raise RuntimeError("Original INPUT hash changed during analysis; inspect the workspace before continuing.")
    report = {
        "schema_version": 2, "target": str(target), "staged_target": str(staged),
        "target_type": kind, "sha256": before, "size_bytes": target.stat().st_size,
        "analysis_root": str(root), "selected_adapters": selected, "binary_metadata": metadata,
        "evidence_index": {"node_count": evidence_index["node_count"], "edge_count": evidence_index["edge_count"],
                          "json": str(root / "evidence_index.json"), "markdown": str(root / "EVIDENCE_INDEX.md")},
        "results": [asdict(item) for item in results],
        "safety": {
            "target_executed": False, "cli_network_access": False, "third_party_network_access": "not-controlled",
            "rea_provider_network_access": "possible" if rea_attempted else "not-invoked",
            "input_modified": False, "input_unchanged": after == before,
            "tools_processed_staged_copy": True,
            "note": "The staged-copy workflow is not a sandbox. External parsers process untrusted input; optional REA may contact its configured model provider. Use an isolated machine for suspicious samples and review provider data policies.",
        },
    }
    (root / "analysis_manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = ["# Deep Analysis Report", "", f"- Input: `{target.name}`",
             f"- SHA-256: `{before}`", f"- Detected type: **{kind}**",
             f"- Size: {target.stat().st_size:,} bytes", f"- Output: `{root}`", "",
             "## Engine results", ""]
    lines.extend(f"- **{x.tool}** — {x.status}" +
                 (f" (exit {x.return_code})" if x.return_code is not None else "") +
                 (f": {x.detail}" if x.detail else "") for x in results)
    lines += ["", "## Evidence interpretation", "",
              '- Unified evidence index: ' + str(evidence_index["node_count"]) + ' nodes, ' + str(evidence_index["edge_count"]) + ' edges; see EVIDENCE_INDEX.md.',
              "- Binary metadata is a structural header summary, not full disassembly.",
              "- Ghidra and radare2 results must be reviewed in their native output and logs.",
              "- Decompiler output is derived representation, not original source code.",
              "- A successful process exit does not prove complete analysis.",
              "- The original INPUT file is hash-checked before and after the run."]
    (root / "DEEP_ANALYSIS_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report
