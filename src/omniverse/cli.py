from __future__ import annotations
import argparse, shutil, subprocess, sys, os
from pathlib import Path
from .core import default_workspace, init_workspace, analyze_workspace

TOOLS = {"jadx": ("jadx", "jadx.bat"), "apktool": ("apktool", "apktool.bat"),
         "ghidra": ("analyzeHeadless", "analyzeHeadless.bat"), "radare2": ("r2",),
         "ilspycmd": ("ilspycmd",), "dotnet": ("dotnet",), "git": ("git",),
         "gh": ("gh",), "otool": ("otool",), "codesign": ("codesign",), "plutil": ("plutil",)}

def locate(names):
    for name in names:
        found = shutil.which(name)
        if found: return found
    return None

def do_doctor():
    print(f"REVERSE ANYTHING X 4.0.1 | Python {sys.version.split()[0]}")
    for name, candidates in TOOLS.items():
        found = locate(candidates)
        print(f"{name:12} {found if found else 'NOT FOUND'}")
    print("Detection only: FOUND does not prove a tool supports every target artifact.")

def android_decompile(args):
    if not args.approve_decompile:
        raise SystemExit("Refusing to run decompilers without explicit approval. Review the target, then add --approve-decompile.")
    workspace = args.workspace.expanduser().resolve()
    input_root = (workspace / "INPUT").resolve()
    apk = (input_root / args.file).resolve()
    if input_root not in apk.parents or not apk.is_file(): raise SystemExit("The APK must be an existing file inside WORKSPACE/INPUT.")
    if apk.suffix.lower() != ".apk": raise SystemExit("This adapter supports APK only; AAB/IPA are not implemented.")
    out = workspace / "ANALYSIS" / "decompiled" / apk.stem
    out.mkdir(parents=True, exist_ok=True)
    results=[]
    for tool, names in (("jadx", TOOLS["jadx"]), ("apktool", TOOLS["apktool"])):
        exe = locate(names)
        if not exe:
            results.append(f"{tool}: NOT FOUND")
            continue
        dest = out / tool; dest.mkdir(parents=True, exist_ok=True)
        cmd = [exe, "-d", str(dest), str(apk)] if tool == "jadx" else [exe, "d", "-f", str(apk), "-o", str(dest)]
        if os.name == "nt" and exe.lower().endswith((".bat", ".cmd")):
            cmd = [os.environ.get("COMSPEC", "cmd.exe"), "/d", "/c", *cmd]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=900, check=False)
            (dest / "stdout.log").write_text(p.stdout or "", encoding="utf-8", errors="replace")
            (dest / "stderr.log").write_text(p.stderr or "", encoding="utf-8", errors="replace")
            results.append(f"{tool}: exit code {p.returncode}")
        except subprocess.TimeoutExpired: results.append(f"{tool}: TIMEOUT after 900 seconds")
        except OSError as exc: results.append(f"{tool}: ERROR {type(exc).__name__}: {exc}")
    (out / "DECOMPILATION_STATUS.md").write_text("# APK Static Decompilation Status\n\n" + "\n".join(f"- {x}" for x in results) + "\n\nDecompiler output is not guaranteed to match original source. APK was not executed.\n", encoding="utf-8")
    print("\n".join(results)); print(f"Output: {out}")

def main():
    p=argparse.ArgumentParser(prog="reverse-anything", description="REVERSE ANYTHING X — local-first software reverse-engineering toolkit")
    s=p.add_subparsers(dest="cmd", required=True)
    i=s.add_parser("init-workspace"); i.add_argument("--path", type=Path, default=default_workspace())
    s.add_parser("doctor")
    a=s.add_parser("analyze"); a.add_argument("--workspace", type=Path, default=default_workspace())
    d=s.add_parser("android-decompile"); d.add_argument("--workspace", type=Path, default=default_workspace()); d.add_argument("--file", required=True); d.add_argument("--approve-decompile", action="store_true")
    args=p.parse_args()
    if args.cmd=="init-workspace": print(f"Workspace ready: {init_workspace(args.path)}")
    elif args.cmd=="doctor": do_doctor()
    elif args.cmd=="analyze": print(analyze_workspace(args.workspace))
    elif args.cmd=="android-decompile": android_decompile(args)

if __name__=="__main__": main()
