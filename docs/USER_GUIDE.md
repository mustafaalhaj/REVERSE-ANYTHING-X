# REVERSE ANYTHING X — User Guide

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
- `ANALYSIS/03_SOURCE_RECOVERY_REPORT.md`
- `ANALYSIS/04_DATABASE_SCHEMA_REPORT.md` when SQLite files are present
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

## 5. Optional APK decompilation

Install JADX and Apktool from their official distribution channels and add their CLI executables to PATH. Confirm `reverse-anything doctor` detects them. Then explicitly approve the static decompilation:

```powershell
reverse-anything android-decompile --file sample.apk --approve-decompile
```

Both tools may run if available. Each gets a separate output directory and logs. A non-zero exit code must be investigated. The target APK is not executed. The command only supports APK files in this release.

## 6. Rebuild into a separate project

Do not start reconstruction until the reports have been reviewed. Ask the AI assistant to prepare:

- Feature and screen inventory
- Architecture and dependency map
- Database schema and data-flow map, where evidence exists
- Known API contracts and missing backend components
- Proposed target technology and rationale
- Acceptance criteria and platform test matrix
- Explicit gaps between evidence and assumptions

After reviewing the plan, approve writing only into `WORKSPACE/REBUILT_PROJECT`. Never merge decompiled third-party code or assets without proper rights. Newly written code is Tier D, not recovered source.

## 7. Run tests

```powershell
python -m unittest discover -s tests -v
python -m compileall -q src
```

## 8. Troubleshooting

| Problem | What to check |
|---|---|
| `reverse-anything` not recognised | Activate `.venv`; or run `.venv\\Scripts\\reverse-anything.exe` on Windows |
| `omniverse` command appears in an older script | The old command remains as a compatibility alias |
| `doctor` says JADX missing | Install JADX separately and ensure its executable is on PATH |
| APK decompile says no tool found | Check PATH and terminal restart; inspect `doctor` output |
| SQLite file not recognised | Confirm it is an actual SQLite database beginning with `SQLite format 3` |
| Workspace created in the wrong place | Run `reverse-anything init-workspace --path C:\\desired\\path\\WORKSPACE` and use `--workspace` on analysis commands |
| Decompiler output differs from original | Expected; decompilation is approximate and can lose names, comments, formatting and project structure |

## 9. Privacy checklist

- Do not place API keys, keystores, passwords, customer databases, or unrelated personal data in INPUT.
- Do not commit WORKSPACE contents to GitHub.
- Review every generated report before sharing it.
- Keep the original input immutable and preserve its hash manifest.
