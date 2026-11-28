# REVERSE ANYTHING X — User Guide

![REVERSE ANYTHING X architecture](assets/architecture.svg)

This guide covers installation, workspace setup, engine configuration, static analysis, report interpretation and safe reconstruction.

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

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
reverse-anything init-workspace
reverse-anything doctor
```

The canonical Python package is `reverse_anything_x`. The installed commands are `reverse-anything` and `reverse-anything-x`.

## 2. Add a target

Copy—not move—an authorised target into the sibling `WORKSPACE/INPUT` folder. Keep the original in a safe location.

## 3. Run the static inventory

```bash
reverse-anything analyze
```

This produces an executive summary, CSV inventory, format/platform report, JSON summary, optional SQLite schema reports, ZIP-compatible container listings, and SHA-256 logs. Inventory does not launch executables, extract archive contents, or modify INPUT.

## 4. Check available engines

```bash
reverse-anything doctor
```

Install only the engines needed for the artifact, using the official instructions in [Engine Setup](ENGINE_SETUP.md). REVERSE ANYTHING X does not silently download or install third-party executables.

## 5. Multi-engine static analysis

![Approved static analysis workflow](assets/deep-analysis-flow.svg)

After reviewing the inventory and confirming authorisation, run the matching adapter against a staged copy:

```powershell
# Android APK: JADX + Apktool
reverse-anything deep-analyze --file sample.apk --approve

# Native PE / ELF / Mach-O: Ghidra + radare2
reverse-anything deep-analyze --file sample.exe --approve

# Managed .NET: ILSpy + optional Ghidra
reverse-anything deep-analyze --file managed.dll --approve
```

Use `--timeout 3600` for a longer per-engine timeout when appropriate. Outputs are placed in a hash-qualified folder under `ANALYSIS/deep/`. Missing engines and unsupported formats are recorded honestly. The adapter rejects symbolic-link targets and checks the original SHA-256 before staging, after staging and after engine completion. Staging is not a sandbox.

## 6. Platform coverage

| Artifact | Integrated engines | Limits |
|---|---|---|
| Android APK | JADX and Apktool | AAB processing is not implemented |
| Native PE / ELF / Mach-O | Built-in header parser, Ghidra headless and radare2 | Header metadata is not full disassembly |
| Managed .NET PE | ILSpy and optional Ghidra | Decompiled C# is not original source |
| IPA / Apple app | Inventory and specialist guidance | Dedicated automated IPA decompilation is not implemented |
| Java archives | Format detection | Dedicated bytecode indexing is planned |
| Web source/bundles | Inventory and specialist guidance | No live website crawling or dependency graph extraction |

## 7. Use the specialist skills

Read the root `SKILL.md`, then load the relevant specialist skill from `skills/`: Android, iOS/macOS, Windows/.NET, native binaries, web applications, databases, or reconstruction.

## 8. Rebuild into a separate project

Review all reports first. Prepare a feature inventory, architecture/dependency map, data model, API contract, unknowns, acceptance criteria and test matrix. Obtain explicit approval before writing into `WORKSPACE/REBUILT_PROJECT`. Newly written code is Tier D, not recovered original source.

## 9. Run tests

```powershell
python -m unittest discover -s tests -v
python -m compileall -q src
```

## 10. Privacy and security

- Do not place API keys, keystores, passwords, customer databases, or unrelated personal data in INPUT.
- Do not commit WORKSPACE contents to GitHub.
- Review every generated report before sharing it.
- External parsers process untrusted files; use an isolated machine for suspicious samples.
- Do not bypass DRM, licensing, authentication, encryption, signing or access controls.
