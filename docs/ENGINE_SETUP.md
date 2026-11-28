# Engine Setup Guide

This guide configures optional third-party engines for REVERSE ANYTHING X. The Python package does not bundle, download, or install these tools. Install them from their official project pages, review their own licences, and use versions supported by your operating system.

## 1. Prerequisites

- Python 3.10 or newer for REVERSE ANYTHING X.
- A supported Java runtime for Ghidra, JADX and Apktool (check the selected release's own requirements).
- .NET runtime/SDK required by the installed ILSpy command-line release.
- Enough disk space for copied samples, Ghidra projects and decompiler output.

## 2. Engine matrix

| Engine | Main target | Adapter command | Output |
|---|---|---|---|
| Ghidra headless | Native PE, ELF, Mach-O; optional .NET cross-inspection | `analyzeHeadless` | Ghidra project and optional `ghidra-evidence/*.csv` exports |
| radare2 | Native PE, ELF, Mach-O and libraries | `r2` | Analysis logs under `radare2/` |
| JADX | Android APK / DEX | `jadx` | Java-like decompiled view under `jadx/` |
| Apktool | Android APK resources / Smali | `apktool` | Decoded resources and Smali under `apktool/` |
| ILSpy | Managed .NET assemblies | `ilspycmd` | Decompiled project under `ilspy/` |

<p align="center">
  <img src="assets/engine-matrix.svg" alt="Supported reverse engineering engine map" width="100%">
</p>

## 3. Official installation sources

- [Ghidra releases](https://github.com/NationalSecurityAgency/ghidra/releases)
- [radare2 releases](https://github.com/radareorg/radare2/releases)
- [JADX releases](https://github.com/skylot/jadx/releases)
- [Apktool installation](https://apktool.org/)
- [ILSpy releases](https://github.com/icsharpcode/ILSpy/releases)

Always read the installation instructions shipped by the selected release. Do not download executable files from unofficial mirrors.

## 4. Windows configuration

### Ghidra

1. Download and extract the official Ghidra release.
2. Install the Java version required by that release.
3. Set `GHIDRA_HOME` to the extracted Ghidra directory.
4. Confirm that `%GHIDRA_HOME%\support\analyzeHeadless.bat` exists.

Example for the current PowerShell session (replace the path):

```powershell
$env:GHIDRA_HOME = "C:\Tools\ghidra"
```

### JADX

1. Download and extract the official release.
2. Ensure its `bin` directory contains `jadx.bat`.
3. Add that directory to PATH or set `JADX_HOME`.

```powershell
$env:JADX_HOME = "C:\Tools\jadx"
$env:Path = "$env:JADX_HOME\bin;$env:Path"
```

### Apktool

Follow the official Windows installation instructions. Ensure `apktool.bat` and the required JAR are configured as described by Apktool.

### radare2

Install a release that provides the `r2` command and add its executable directory to PATH.

### ILSpy

Install the ILSpy command-line tool that provides `ilspycmd`. Ensure the .NET runtime required by that tool is installed and the executable is on PATH.

Open a new terminal after making permanent PATH changes. When a Windows `.bat` wrapper is required, keep the repository, workspace and sample paths free of command-shell metacharacters such as `&`, `|`, `<`, `>`, `^`, `%` and `!`; the adapter rejects these arguments rather than passing them to `cmd.exe`.

## 5. Verify the setup

From the repository's virtual environment:

```powershell
reverse-anything doctor
```

The doctor command checks whether command-line executables can be located. It does not prove that the installed version is compatible or that every target can be analysed. Native binaries also receive a built-in PE/ELF/Mach-O header summary without requiring an external engine.

## 6. Run analysis

First create the workspace and copy an authorised sample into INPUT:

```powershell
reverse-anything init-workspace
reverse-anything analyze
```

Review the file inventory, hash and target type. Then approve the appropriate local engine run:

```powershell
reverse-anything deep-analyze --file sample.apk --approve
reverse-anything deep-analyze --file sample.exe --approve
reverse-anything deep-analyze --file libsample.so --approve --timeout 3600
```

Only run the command matching your file. The adapter rejects symbolic-link path components, stages a copy beneath the analysis output, and checks the original SHA-256 before staging, after staging and after engine completion. Native binaries receive a built-in header summary; Ghidra may export functions, symbols and strings as CSV through the bundled post-script. The original file in INPUT is not intentionally modified. Staging is not a sandbox.

## 7. Troubleshooting

| Symptom | Check |
|---|---|
| Engine reports NOT FOUND | Confirm executable name and PATH; set GHIDRA_HOME or JADX_HOME where supported |
| Ghidra cannot start | Verify Java runtime compatibility and Ghidra's own launch script |
| JADX cannot start | Verify Java runtime and that the command is `jadx` / `jadx.bat` |
| Apktool fails | Check official wrapper/JAR setup and inspect `stderr.log` |
| ILSpy cannot start | Verify .NET runtime and the `ilspycmd` installation |
| Engine exits non-zero | Read its `stderr.log`, check tool version, file integrity and available disk space |
| Engine times out | Retry with a larger `--timeout` only if you trust the sample and understand the resource cost |

## 8. Security and privacy

The approval flag means you authorise local static-analysis tools to parse the staged sample. It does not make the toolchain a sandbox. A parser or decompiler can contain vulnerabilities and may process hostile input. Use a disposable, isolated analysis machine for suspicious samples; do not run the target application. Do not analyse software you are not authorised to inspect, and do not upload private samples or generated reports to public repositories.


## 9. Optional REA companion

REA is an optional companion CLI/MCP agent. It is not bundled with REVERSE ANYTHING X. Install REA separately from its official project instructions and ensure its `rea` command is available in PATH. The CLI also checks for Node.js and npm because JavaScript/Electron workflows may require them.

Check discovery:

```powershell
reverse-anything doctor
rea --help
```

For a native binary, select a function name or address after reviewing the Ghidra/radare2 evidence:

```powershell
reverse-anything deep-analyze --file sample.exe --approve --rea-function main --rea-provider ghidra
```

Supported provider choices exposed by the CLI are `ghidra`, `hopper`, and `ida`. Availability depends on your separately configured REA installation and provider.

For an Electron ASAR archive:

```powershell
reverse-anything deep-analyze --file app.asar --approve
```

If REA is detected, the adapter invokes its JavaScript-application analysis workflow. If REA is missing, the report records `not-found` and writes an `REA_HANDOFF.md` describing the optional investigation.

REA may send code snippets or analysis context to the model provider configured in REA. Review that provider's data-handling policy before using private, customer, proprietary or otherwise sensitive samples. The normal REVERSE ANYTHING X inventory and static adapters do not require REA.
