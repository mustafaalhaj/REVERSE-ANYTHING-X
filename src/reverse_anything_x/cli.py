from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

from . import __version__
from .adapters import discover_tool, run_deep_analysis
from .core import analyze_workspace, default_workspace, init_workspace

TOOLS = {
    "jadx": ("jadx", "jadx.bat"), "apktool": ("apktool", "apktool.bat"),
    "ghidra": ("analyzeHeadless", "analyzeHeadless.bat"), "radare2": ("r2",),
    "ilspycmd": ("ilspycmd",), "rea": ("rea", "rea.cmd"), "node": ("node",), "npm": ("npm", "npm.cmd"), "dotnet": ("dotnet",), "git": ("git",),
    "gh": ("gh",), "otool": ("otool",), "codesign": ("codesign",), "plutil": ("plutil",),
}
ENGINE_NAMES = {"jadx", "apktool", "ghidra", "radare2", "ilspycmd", "rea"}


def locate(names):
    for name in names:
        found = shutil.which(name)
        if found:
            return found
    return None


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be an integer") from exc
    if number < 1 or number > 86400:
        raise argparse.ArgumentTypeError("must be between 1 and 86400 seconds")
    return number


def do_doctor():
    print(f"REVERSE ANYTHING X {__version__} | Python {sys.version.split()[0]}")
    for name, candidates in TOOLS.items():
        found = discover_tool(name) if name in ENGINE_NAMES else locate(candidates)
        print(f"{name:12} {found if found else 'NOT FOUND'}")
    print("\nDoctor checks executable discovery only; it does not validate engine versions or analyse a target.")
    print("Set GHIDRA_HOME / JADX_HOME where supported, or add command-line tools to PATH.")
    print("REA is optional; configure its MCP/provider separately. See docs/REA_INTEGRATION.md.")


def _validated_target(workspace: Path, relative_file: str) -> Path:
    workspace = workspace.expanduser().resolve()
    input_root = (workspace / "INPUT").resolve()
    candidate = input_root / relative_file
    try:
        lexical = Path(os.path.abspath(candidate))
        relative = lexical.relative_to(input_root)
    except ValueError:
        raise SystemExit("The target must be inside WORKSPACE/INPUT.")
    cursor = input_root
    for part in relative.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise SystemExit("Symbolic links are not accepted as analysis targets.")
    target = candidate.resolve()
    if input_root not in target.parents or not target.is_file():
        raise SystemExit("The target must be an existing file inside WORKSPACE/INPUT.")
    return target


def deep_analyze(args):
    if not args.approve:
        raise SystemExit("Static-analysis tools process untrusted files. Review the target and pass --approve to continue.")
    target = _validated_target(args.workspace, args.file)
    report = run_deep_analysis(target, args.workspace, timeout=args.timeout,
                               rea_function=args.rea_function, rea_provider=args.rea_provider)
    print(f"Detected target type: {report['target_type']}")
    print(f"SHA-256: {report['sha256']}")
    for item in report["results"]:
        detail = f" — {item['detail']}" if item["detail"] else ""
        print(f"{item['tool']}: {item['status']}{detail}")
    print(f"Report: {Path(report['analysis_root']) / 'DEEP_ANALYSIS_REPORT.md'}")


def android_decompile(args):
    if not args.approve_decompile:
        raise SystemExit("Refusing to run decompilers without explicit approval. Add --approve-decompile after reviewing the target.")
    target = _validated_target(args.workspace, args.file)
    if target.suffix.lower() != ".apk":
        raise SystemExit("This command supports APK files only. AAB and IPA automation is not implemented.")
    report = run_deep_analysis(target, args.workspace, timeout=args.timeout)
    print(f"Detected target type: {report['target_type']}")
    for item in report["results"]:
        detail = f" — {item['detail']}" if item["detail"] else ""
        print(f"{item['tool']}: {item['status']}{detail}")
    print(f"Report: {Path(report['analysis_root']) / 'DEEP_ANALYSIS_REPORT.md'}")


def main():
    parser = argparse.ArgumentParser(
        prog="reverse-anything",
        description="REVERSE ANYTHING X — local-first, multi-engine reverse-engineering toolkit",
        epilog="Read docs/USER_GUIDE.md and docs/ENGINE_SETUP.md before analysing unfamiliar artifacts.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    init = sub.add_parser("init-workspace", help="Create the separate analysis workspace")
    init.add_argument("--path", type=Path, default=default_workspace())

    sub.add_parser("doctor", help="Find supported local analysis tools")

    analyze = sub.add_parser("analyze", help="Create a read-only inventory and evidence reports")
    analyze.add_argument("--workspace", type=Path, default=default_workspace())

    deep = sub.add_parser("deep-analyze", help="Run matching installed engines on an approved staged copy")
    deep.add_argument("--workspace", type=Path, default=default_workspace())
    deep.add_argument("--file", required=True, help="Path relative to WORKSPACE/INPUT")
    deep.add_argument("--approve", action="store_true", help="Approve local static-analysis tool processing")
    deep.add_argument("--timeout", type=positive_int, default=1800, help="Per-tool timeout in seconds")
    deep.add_argument("--rea-function", help="Optionally ask REA to inspect a named native function/address")
    deep.add_argument("--rea-provider", choices=("ghidra", "hopper", "ida"), default="ghidra", help="Native provider for optional REA function analysis")

    decompile = sub.add_parser("android-decompile", help="Compatibility command for APK decompilation")
    decompile.add_argument("--workspace", type=Path, default=default_workspace())
    decompile.add_argument("--file", required=True)
    decompile.add_argument("--approve-decompile", action="store_true")
    decompile.add_argument("--timeout", type=positive_int, default=1800)

    args = parser.parse_args()
    if args.cmd == "init-workspace":
        print(f"Workspace ready: {init_workspace(args.path)}")
    elif args.cmd == "doctor":
        do_doctor()
    elif args.cmd == "analyze":
        print(analyze_workspace(args.workspace))
    elif args.cmd == "deep-analyze":
        deep_analyze(args)
    elif args.cmd == "android-decompile":
        android_decompile(args)


if __name__ == "__main__":
    main()
