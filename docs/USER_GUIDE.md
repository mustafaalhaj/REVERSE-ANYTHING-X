# REVERSE ANYTHING X — User Guide

![REVERSE ANYTHING X architecture](assets/architecture.svg)

This guide explains installation, workspace setup, engine configuration, static analysis, report interpretation and safe reconstruction. For individual engine prerequisites, see [Engine Setup](ENGINE_SETUP.md); for report fields, see [Analysis Reports](ANALYSIS_REPORTS.md); for common questions, see [FAQ](FAQ.md).

## 1. Install

### Windows 10 / 11

```powershell
py -3 --version
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
reverse-anything init-workspace
reverse-anything doctor
```

If PowerShell blocks activation, use the virtual environment executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\reverse-anything.exe init-workspace
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
reverse-anything init-workspace
reverse-anything doctor
```

## 2. Add a target

Copy—not move—the authorised target into the sibling `WORKSPACE/INPUT` folder. Examples include an APK, IPA, EXE, DLL, ZIP export, website source folder, or an SQLite database supplied by its owner. Keep the original in a safe location.

## 3. Run the static inventory

```bash
reverse-anything analyze
```

This produces:

- `ANALYSIS/00_EXECUTIVE_SUMMARY.md`
- `ANALYSIS/01_INPUT_INVENTORY.csv`
- `ANALYSIS/02_FORMAT_AND_PLATFORM_REPORT.md`
- `ANALYSIS/sqlite_*_schema.md` for each readable SQLite database
- `ANALYSIS/container_*.md` for ZIP-compatible containers
- `LOGS/input_hashes.csv`

Inventory is not decompilation. It does not launch executables, extract archive contents, or modify INPUT.

## 4. Use the specialist AI skills

Import or reference the skills directory using your AI assistant's supported skill mechanism. Read the root `SKILL.md` and the relevant specialist skill.

### Android

```text
Read SKILL.md and skills/android-recovery/SKILL.md. Review the inventory for the APK in WORKSPACE/INPUT. Tell me which tools are missing and what static analysis you can safely perform. Do not decompile until I approve.
```

### iOS / macOS

```text
Read SKILL.md and skills/ios-macos-analysis/SKILL.md. Inspect the IPA/app bundle metadata and resources in WORKSPACE/INPUT. Label all conclusions by evidence tier. Do not bypass protections or execute the app.
```

### Windows / .NET

```text
Read SKILL.md and skills/windows-dotnet-analysis/SKILL.md. Determine whether the supplied PE is managed .NET or native, inspect metadata and available symbols, and recommend the appropriate static analysis route. Do not run the binary.
```

### Web

```text
Read SKILL.md and skills/web-application-analysis/SKILL.md. Map the supplied frontend files, manifests, bundles, source maps, assets and routes. Do not access external endpoints.
```

### Databases

```text
Read SKILL.md and skills/database-recovery/SKILL.md. Inspect SQLite schema only. Do not export row values, credentials or personal data.
```

## 5. Multi-engine static analysis

![Approved static analysis workflow](assets/deep-analysis-flow.svg)


Read the [Engine Setup Guide](ENGINE_SETUP.md) and install only the engines you need. Check detection first:

```powershell
reverse-anything doctor
```

After reviewing the inventory and confirming authorisation, run the matching adapter against a staged copy:

```powershell
# Android APK: JADX + Apktool
reverse-anything deep-analyze --file sample.apk --approve

# Native PE / ELF / Mach-O: Ghidra + radare2
reverse-anything deep-analyze --file sample.exe --approve

# Managed .NET: ILSpy + optional Ghidra
reverse-anything deep-analyze --file managed.dll --approve
```

Use `--timeout 3600` for a longer per-engine timeout when appropriate. Outputs are placed in a hash-qualified folder under `ANALYSIS/deep/`. The adapter records missing tools and unsupported formats rather than pretending the analysis succeeded. See [Analysis Reports](ANALYSIS_REPORTS.md) for the output map.

### Native binary evidence

For PE, ELF and Mach-O files, the built-in parser writes `BINARY_METADATA.md` and `binary_metadata.json` with header-level information. If Ghidra is installed, the bundled `RaxExport.java` post-script also attempts to export:

- `ghidra-evidence/functions.csv` — function names, entry addresses, body sizes and flags.
- `ghidra-evidence/symbols.csv` — symbol names, addresses, types and source labels.
- `ghidra-evidence/strings.csv` — defined string data and addresses.
- `ghidra-evidence/call_edges.csv` — direct call sites linking source and target functions.

These are static-analysis leads. Direct call edges are limited to references Ghidra classifies as calls and are not a complete call graph. Header metadata is not disassembly, and a missing CSV may mean Ghidra did not run the script successfully. Review the Ghidra logs before drawing conclusions.

## 6. Unified evidence index

For native analysis, REVERSE ANYTHING X normalises available Ghidra CSV exports and radare2 JSON facts into `evidence_index.json` and `EVIDENCE_INDEX.md`. The index records source-engine provenance and can include direct-call edges exported by Ghidra. It is not a complete call graph or data-flow model; verify every finding in the native engine output.

![Unified evidence graph](assets/evidence-graph.svg)

## 7. Optional REA companion

REA is an optional, separately installed CLI/MCP companion. It can investigate a selected native function or statically analyse an Electron ASAR archive when configured. See [REA Integration](REA_INTEGRATION.md). For a selected native function, use:

```powershell
reverse-anything deep-analyze --file sample.exe --approve --rea-function main --rea-provider ghidra
```

REA may send code or analysis context to its configured model provider. Review that provider's data policy before using private or proprietary samples.

## 8. Optional APK decompilation

Install JADX and Apktool from their official distribution channels and add their CLI executables to PATH. Confirm `reverse-anything doctor` detects them. Then explicitly approve the static decompilation:

```powershell
reverse-anything android-decompile --file sample.apk --approve-decompile
```

Both tools may run if available. Each gets a separate output directory and logs. A non-zero exit code must be investigated. The target APK is not executed. The command only supports APK files in this release.

## 9. Rebuild into a separate project

Do not start reconstruction until the reports have been reviewed. Ask the AI assistant to prepare:

- Feature and screen inventory
- Architecture and dependency map
- Database schema and data-flow map, where evidence exists
- Known API contracts and missing backend components
- Proposed target technology and rationale
- Acceptance criteria and platform test matrix
- Explicit gaps between evidence and assumptions

After reviewing the plan, approve writing only into `WORKSPACE/REBUILT_PROJECT`. Never merge decompiled third-party code or assets without proper rights. Newly written code is Tier D, not recovered source.

## 10. Run tests

```powershell
python -m unittest discover -s tests -v
python -m compileall -q src
```

## 11. Troubleshooting

| Problem | What to check |
|---|---|
| `reverse-anything` not recognised | Activate `.venv`; or run `.venv\\Scripts\\reverse-anything.exe` on Windows |
| `reverse-anything` command is not recognised | Activate the virtual environment or reinstall the project with `python -m pip install -e .` |
| `doctor` says JADX missing | Install JADX separately and ensure its executable is on PATH |
| APK decompile says no tool found | Check PATH and terminal restart; inspect `doctor` output |
| SQLite file not recognised | Confirm it is an actual SQLite database beginning with `SQLite format 3` |
| Workspace created in the wrong place | Run `reverse-anything init-workspace --path C:\\desired\\path\\WORKSPACE` and use `--workspace` on analysis commands |
| Decompiler output differs from original | Expected; decompilation is approximate and can lose names, comments, formatting and project structure |

## 12. Privacy checklist

Staging a sample is a non-destructive workflow safeguard, not a sandbox. External parsers still process untrusted data; use an isolated machine for suspicious samples.

- Do not place API keys, keystores, passwords, customer databases, or unrelated personal data in INPUT.
- Do not commit WORKSPACE contents to GitHub.
- Review every generated report before sharing it.
- Keep the original input immutable and preserve its hash manifest.
