from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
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
    detail: str = ""


def _which(names: Iterable[str]) -> str | None:
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    return None


def _tool_candidates(name: str) -> tuple[str, ...]:
    windows = os.name == "nt"
    suffix = ".bat" if windows else ""
    if name == "ghidra":
        candidates = ["analyzeHeadless" + suffix]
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
    return _which(_tool_candidates(name))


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
    if ext in {".ipa"}:
        return "ios-package"
    if ext in {".dll", ".exe", ".ocx", ".sys"} or head.startswith(b"MZ"):
        return "dotnet" if is_managed_dotnet_pe(path) else "native-pe"
    if head.startswith(b"\x7fELF"):
        return "native-elf"
    if head[:4] in {b"\xfe\xed\xfa\xce", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xcf", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe"}:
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
    try:
        completed = subprocess.run(
            command, capture_output=True, text=True, timeout=timeout, check=False,
            errors="replace", cwd=str(output_dir),
        )
        (output_dir / "stdout.log").write_text(completed.stdout or "", encoding="utf-8")
        (output_dir / "stderr.log").write_text(completed.stderr or "", encoding="utf-8")
        status = "success" if completed.returncode == 0 else "failed"
        return ToolResult(tool, status, command, str(output_dir), completed.returncode)
    except subprocess.TimeoutExpired as exc:
        (output_dir / "stdout.log").write_text(str(exc.stdout or ""), encoding="utf-8", errors="replace")
        (output_dir / "stderr.log").write_text(str(exc.stderr or ""), encoding="utf-8", errors="replace")
        return ToolResult(tool, "timeout", command, str(output_dir), detail=f"Timed out after {timeout}s")
    except OSError as exc:
        return ToolResult(tool, "error", command, str(output_dir), detail=f"{type(exc).__name__}: {exc}")


def run_deep_analysis(target: Path, workspace: Path, timeout: int = 1800) -> dict:
    """Run only matching, locally installed static-analysis tools on a copied input artifact."""
    target = target.resolve()
    workspace = workspace.resolve()
    input_root = (workspace / "INPUT").resolve()
    if input_root not in target.parents or not target.is_file():
        raise ValueError("Target must be an existing file inside WORKSPACE/INPUT.")
    kind = detect_target(target)
    safe_stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", target.stem)[:60] or "target"
    root = workspace / "ANALYSIS" / "deep" / safe_stem
    root.mkdir(parents=True, exist_ok=True)
    results: list[ToolResult] = []
    selected: list[str] = []

    if kind == "android":
        selected = ["jadx", "apktool"]
        jadx = discover_tool("jadx")
        apktool = discover_tool("apktool")
        if jadx:
            results.append(_run("jadx", jadx, ["-d", str(root / "jadx"), str(target)], root / "jadx", timeout))
        else:
            results.append(ToolResult("jadx", "not-found", [], str(root / "jadx"), detail="Install JADX locally to enable this adapter."))
        if apktool:
            results.append(_run("apktool", apktool, ["d", "-f", str(target), "-o", str(root / "apktool")], root / "apktool", timeout))
        else:
            results.append(ToolResult("apktool", "not-found", [], str(root / "apktool"), detail="Install Apktool locally to enable this adapter."))
    elif kind in {"native-pe", "native-elf", "native-macho", "native-library"}:
        selected = ["ghidra", "radare2"]
        ghidra = discover_tool("ghidra")
        r2 = discover_tool("radare2")
        if ghidra:
            project_dir = root / "ghidra-project"
            project_dir.mkdir(parents=True, exist_ok=True)
            project_name = f"RAX_{safe_stem}"
            results.append(_run("ghidra", ghidra, [str(project_dir), project_name, "-import", str(target),
                                                   "-analysisTimeoutPerFile", str(timeout), "-log", str(root / "ghidra.log")],
                                root / "ghidra-run", timeout + 120))
        else:
            results.append(ToolResult("ghidra", "not-found", [], str(root / "ghidra-project"), detail="Set GHIDRA_HOME or add analyzeHeadless to PATH."))
        if r2:
            results.append(_run("radare2", r2, ["-A", "-q", "-c", "iI;ij;aflj;q", str(target)], root / "radare2", timeout))
        else:
            results.append(ToolResult("radare2", "not-found", [], str(root / "radare2"), detail="Install radare2 locally to enable this adapter."))
    elif kind == "dotnet":
        selected = ["ilspycmd", "ghidra"]
        ilspy = discover_tool("ilspycmd")
        if ilspy:
            results.append(_run("ilspycmd", ilspy, ["-p", "-o", str(root / "ilspy"), str(target)], root / "ilspy-run", timeout))
        else:
            results.append(ToolResult("ilspycmd", "not-found", [], str(root / "ilspy"), detail="Install ilspycmd locally to enable .NET decompilation."))
        ghidra = discover_tool("ghidra")
        if ghidra:
            project_dir = root / "ghidra-project"
            project_dir.mkdir(parents=True, exist_ok=True)
            results.append(_run("ghidra", ghidra, [str(project_dir), f"RAX_{safe_stem}", "-import", str(target),
                                                   "-analysisTimeoutPerFile", str(timeout)], root / "ghidra-run", timeout + 120))
        else:
            results.append(ToolResult("ghidra", "not-found", [], str(root / "ghidra-project"), detail="Optional native/metadata cross-check unavailable."))
    elif kind == "web-source":
        selected = ["web-static"]
        results.append(ToolResult("web-static", "planned", [], str(root), detail="Web bundle graph extraction is the next adapter; no browser or network access was performed."))
    else:
        selected = ["ghidra", "radare2"]
        for name in selected:
            exe = discover_tool(name)
            if exe and name == "ghidra":
                project_dir = root / "ghidra-project"
                project_dir.mkdir(parents=True, exist_ok=True)
                results.append(_run("ghidra", exe, [str(project_dir), f"RAX_{safe_stem}", "-import", str(target),
                                                    "-analysisTimeoutPerFile", str(timeout)], root / "ghidra-run", timeout + 120))
            else:
                results.append(ToolResult(name, "not-found", [], str(root / name), detail="Target type is unknown; inspect format manually before selecting a specialist tool."))

    report = {
        "target": str(target),
        "target_type": kind,
        "analysis_root": str(root),
        "selected_adapters": selected,
        "results": [asdict(item) for item in results],
        "safety": {
            "target_executed": False,
            "network_access": False,
            "input_modified": False,
            "note": "Static tooling was invoked only after explicit user approval. Tool output is evidence, not proof of original source recovery."
        },
    }
    (root / "analysis_manifest.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    lines = ["# Deep Analysis Report", "", f"- Target: `{target.name}`", f"- Detected type: **{kind}**",
             f"- Analysis directory: `{root}`", "", "## Adapter results", ""]
    lines.extend(f"- **{item.tool}** — {item.status}" + (f" (exit {item.return_code})" if item.return_code is not None else "") +
                 (f": {item.detail}" if item.detail else "") for item in results)
    lines += ["", "## Evidence and safety", "", "- Original input was not modified.",
              "- The target application was not launched.",
              "- Decompiler output is a derived representation, not original source code.",
              "- Review each tool log and verify output before relying on findings."]
    (root / "DEEP_ANALYSIS_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report
