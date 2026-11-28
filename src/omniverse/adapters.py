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
        candidates = ["analyzeHeadless.bat" if windows else "analyzeHeadless"]
        home = os.environ.get("GHIDRA_HOME")
        if home:
            candidates.extend([
                str(Path(home) / "support" / ("analyzeHeadless.bat" if windows else "analyzeHeadless")),
                str(Path(home) / "Ghidra" / "support" / ("analyzeHeadless.bat" if windows else "analyzeHeadless")),
            ])
        return tuple(candidates)
    if name == "jadx":
        candidates = ["jadx.bat" if windows else "jadx"]
        home = os.environ.get("JADX_HOME")
        if home:
            candidates.append(str(Path(home) / "bin" / ("jadx.bat" if windows else "jadx")))
        return tuple(candidates)
    if name == "apktool":
        return ("apktool.bat", "apktool") if windows else ("apktool",)
    if name == "ilspycmd":
        return ("ilspycmd.exe", "ilspycmd") if windows else ("ilspycmd",)
    if name == "radare2":
        return ("r2.exe", "r2") if windows else ("r2",)
    return (name,)


def discover_tool(name: str) -> str | None:
    """Find a supported local tool using PATH and documented home variables."""
    return _which(_tool_candidates(name))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_managed_dotnet_pe(path: Path) -> bool:
    """Best-effort PE CLI-header check; does not load or execute the target."""
    try:
        with path.open("rb") as stream:
            data = stream.read(2 * 1024 * 1024)
        if len(data) < 0x40 or data[:2] != b"MZ":
            return False
        pe_offset = int.from_bytes(data[0x3C:0x40], "little")
        if pe_offset + 24 > len(data) or data[pe_offset:pe_offset + 4] != b"PE\0\0":
            return False
        optional = pe_offset + 24
        magic = int.from_bytes(data[optional:optional + 2], "little")
        directory_offset = 96 if magic == 0x10B else 112 if magic == 0x20B else None
        if directory_offset is None:
            return False
        cli_entry = optional + directory_offset + (14 * 8)
        if cli_entry + 8 > len(data):
            return False
        rva = int.from_bytes(data[cli_entry:cli_entry + 4], "little")
        size = int.from_bytes(data[cli_entry + 4:cli_entry + 8], "little")
        return rva != 0 and size != 0
    except (OSError, ValueError, IndexError):
        return False


def detect_target(path: Path) -> str:
    """Classify a supplied artifact using extension plus a few binary signatures."""
    ext = path.suffix.lower()
    try:
        with path.open("rb") as stream:
            head = stream.read(4096)
    except OSError:
        head = b""
    if ext == ".apk":
        return "android"
    if ext == ".aab":
        return "android-bundle"
    if ext in {".jar", ".war", ".ear"}:
        return "java-archive"
    if ext == ".ipa":
        return "ios-package"
    if ext in {".dll", ".exe", ".ocx", ".sys"} or head.startswith(b"MZ"):
        return "dotnet" if is_managed_dotnet_pe(path) else "native-pe"
    if head.startswith(b"\x7fELF"):
        return "native-elf"
    if head[:4] in {
        b"\xfe\xed\xfa\xce", b"\xce\xfa\xed\xfe",
        b"\xfe\xed\xfa\xcf", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe",
    }:
        return "native-macho"
    if ext in {".so", ".dylib", ".o", ".a"}:
        return "native-library"
    if ext in {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".css", ".map"}:
        return "web-source"
    return "unknown"


def _command_for_batch(executable: str, args: list[str]) -> list[str]:
    if os.name == "nt" and executable.lower().endswith((".bat", ".cmd")):
        return [os.environ.get("COMSPEC", "cmd.exe"), "/d", "/c", executable, *args]
    return [executable, *args]


def _run(tool: str, executable: str, args: list[str], output_dir: Path, timeout: int) -> ToolResult:
    output_dir.mkdir(parents=True, exist_ok=True)
    command = _command_for_batch(executable, args)
    started = time.monotonic()
    try:
        completed = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, check=False,
            errors="replace", cwd=str(output_dir),
        )
        (output_dir / "stdout.log").write_text(completed.stdout or "", encoding="utf-8")
        (output_dir / "stderr.log").write_text(completed.stderr or "", encoding="utf-8")
        duration = round(time.monotonic() - started, 3)
        status = "success" if completed.returncode == 0 else "failed"
        detail = "" if completed.returncode == 0 else "Review stderr.log for the tool error."
        return ToolResult(tool, status, command, str(output_dir), completed.returncode, duration, detail)
    except subprocess.TimeoutExpired as exc:
        (output_dir / "stdout.log").write_text(str(exc.stdout or ""), encoding="utf-8", errors="replace")
        (output_dir / "stderr.log").write_text(str(exc.stderr or ""), encoding="utf-8", errors="replace")
        return ToolResult(tool, "timeout", command, str(output_dir), duration_seconds=round(time.monotonic() - started, 3),
                          detail=f"Timed out after {timeout} seconds.")
    except OSError as exc:
        return ToolResult(tool, "error", command, str(output_dir), duration_seconds=round(time.monotonic() - started, 3),
                          detail=f"{type(exc).__name__}: {exc}")


def _not_implemented(name: str, root: Path, detail: str) -> ToolResult:
    return ToolResult(name, "not-implemented", [], str(root), detail=detail)


def run_deep_analysis(target: Path, workspace: Path, timeout: int = 1800) -> dict:
    """Run matching local static-analysis tools against a staged copy of an approved INPUT file."""
    if timeout < 1:
        raise ValueError("timeout must be at least one second")
    workspace = workspace.expanduser().resolve()
    input_root = (workspace / "INPUT").resolve()
    target = target.expanduser().resolve()
    if not target.is_file() or input_root not in target.parents:
        raise ValueError("Target must be an existing file inside WORKSPACE/INPUT.")

    kind = detect_target(target)
    fingerprint = sha256_file(target)
    safe_stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", target.stem)[:48] or "target"
    safe_label = re.sub(r"[^A-Za-z0-9_.-]+", "_", target.name)[:60] or "target"
    root = workspace / "ANALYSIS" / "deep" / f"{safe_label}_{fingerprint[:12]}"
    staged_dir = root / "input"
    staged_dir.mkdir(parents=True, exist_ok=True)
    staged_target = staged_dir / target.name
    if not staged_target.exists() or sha256_file(staged_target) != fingerprint:
        shutil.copy2(target, staged_target)
    if sha256_file(staged_target) != fingerprint:
        raise RuntimeError("Staged-copy SHA-256 mismatch; refusing to run analysis engines.")

    results: list[ToolResult] = []
    selected: list[str] = []

    if kind == "android":
        selected = ["jadx", "apktool"]
        for name, args, output_name in (
            ("jadx", ["-d", str(root / "jadx"), str(staged_target)], "jadx"),
            ("apktool", ["d", "-f", str(staged_target), "-o", str(root / "apktool")], "apktool"),
        ):
            executable = discover_tool(name)
            output_dir = root / output_name
            if executable:
                results.append(_run(name, executable, args, output_dir, timeout))
            else:
                results.append(ToolResult(name, "not-found", [], str(output_dir),
                                          detail=f"{name} was not found. Install it locally and check PATH/{name.upper()}_HOME."))

    elif kind in {"native-pe", "native-elf", "native-macho", "native-library"}:
        selected = ["ghidra", "radare2"]
        ghidra = discover_tool("ghidra")
        if ghidra:
            project_dir = root / "ghidra-project"
            project_dir.mkdir(parents=True, exist_ok=True)
            results.append(_run("ghidra", ghidra, [
                str(project_dir), f"RAX_{safe_stem}", "-import", str(staged_target),
                "-analysisTimeoutPerFile", str(timeout), "-log", str(root / "ghidra.log"),
            ], root / "ghidra-run", timeout + 120))
        else:
            results.append(ToolResult("ghidra", "not-found", [], str(root / "ghidra-project"),
                                      detail="Set GHIDRA_HOME or add analyzeHeadless to PATH."))
        radare = discover_tool("radare2")
        if radare:
            results.append(_run("radare2", radare, [
                "-A", "-q", "-c", "iI;ij;aflj;q", str(staged_target),
            ], root / "radare2", timeout))
        else:
            results.append(ToolResult("radare2", "not-found", [], str(root / "radare2"),
                                      detail="Install radare2 locally and add r2 to PATH."))

    elif kind == "dotnet":
        selected = ["ilspycmd", "ghidra"]
        ilspy = discover_tool("ilspycmd")
        if ilspy:
            results.append(_run("ilspycmd", ilspy, [
                "-p", "-o", str(root / "ilspy"), str(staged_target),
            ], root / "ilspy-run", timeout))
        else:
            results.append(ToolResult("ilspycmd", "not-found", [], str(root / "ilspy"),
                                      detail="Install the ILSpy command-line tool (ilspycmd) locally."))
        ghidra = discover_tool("ghidra")
        if ghidra:
            project_dir = root / "ghidra-project"
            project_dir.mkdir(parents=True, exist_ok=True)
            results.append(_run("ghidra", ghidra, [
                str(project_dir), f"RAX_{safe_stem}", "-import", str(staged_target),
                "-analysisTimeoutPerFile", str(timeout),
            ], root / "ghidra-run", timeout + 120))
        else:
            results.append(ToolResult("ghidra", "not-found", [], str(root / "ghidra-project"),
                                      detail="Optional cross-inspection unavailable; set GHIDRA_HOME or PATH."))

    elif kind in {"android-bundle", "ios-package", "java-archive"}:
        results.append(_not_implemented(
            kind, root,
            "The artifact is recognised, but a dedicated automated adapter is not implemented in this release. No external tool was run.",
        ))

    elif kind == "web-source":
        results.append(_not_implemented(
            "web-static", root,
            "Web source-map, dependency and route graph extraction is planned; no browser or network access was performed.",
        ))
    else:
        results.append(_not_implemented(
            "format-detection", root,
            "Unknown file type. No external engine was launched; identify the format before selecting a specialist workflow.",
        ))

    try:
        input_unchanged = sha256_file(target) == fingerprint
    except OSError:
        input_unchanged = False

    report = {
        "schema_version": 1,
        "target": str(target),
        "staged_target": str(staged_target),
        "target_type": kind,
        "sha256": fingerprint,
        "size_bytes": target.stat().st_size,
        "analysis_root": str(root),
        "selected_adapters": selected,
        "results": [asdict(item) for item in results],
        "safety": {
            "target_executed": False,
            "network_access": False,
            "input_modified": not input_unchanged,
            "input_unchanged": input_unchanged,
            "tools_processed_staged_copy": True,
            "note": "Static-analysis tools process a staged copy only after explicit user approval. Tool output is evidence, not proof of original source recovery.",
        },
    }
    (root / "analysis_manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = [
        "# Deep Analysis Report", "",
        f"- Original input: `{target.name}`",
        f"- SHA-256: `{fingerprint}`",
        f"- Size: {target.stat().st_size:,} bytes",
        f"- Detected type: **{kind}**",
        f"- Staged copy: `{staged_target}`",
        f"- Analysis directory: `{root}`", "",
        "## Adapter results", "",
    ]
    lines.extend(
        f"- **{item.tool}** — {item.status}"
        + (f" (exit {item.return_code})" if item.return_code is not None else "")
        + (f"; {item.duration_seconds:.3f}s" if item.duration_seconds else "")
        + (f": {item.detail}" if item.detail else "")
        for item in results
    )
    lines += [
        "", "## Evidence and safety", "",
        f"- Original INPUT hash unchanged after analysis: **{input_unchanged}**.",
        "- External tools received a staged copy; the original input is kept separate.",
        "- The target application was not launched and this workflow made no network requests.",
        "- Decompiler output is a derived representation, not original source code.",
        "- A successful process exit does not prove that every function or resource was recovered.",
        "- Review tool logs and validate findings before relying on them.",
    ]
    (root / "DEEP_ANALYSIS_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report
