# REVERSE ANYTHING X — User Guide

![REVERSE ANYTHING X architecture](assets/architecture.svg)

This guide covers installation, workspace setup, engine configuration, static analysis, evidence indexing, report interpretation and safe reconstruction.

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

Canonical Python package: `reverse_anything_x`. Installed commands: `reverse-anything` and `reverse-anything-x`. Check the installed version with `reverse-anything --version`.

## 2. Add a target

Copy—not move—an authorised target into the sibling `WORKSPACE/INPUT` folder. Keep the original in a safe location.

## 3. Run the static inventory

```bash
reverse-anything analyze
```

This produces an executive summary, CSV inventory, format/platform report, JSON summary, optional SQLite schema reports, ZIP-compatible container listings and SHA-256 logs. Inventory does not launch executables, extract archive contents, or modify INPUT.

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

## 6. Unified evidence index

For native analysis, REVERSE ANYTHING X collects available Ghidra CSV exports and radare2 JSON facts into:
- `evidence_index.json` — machine-readable nodes and direct-call edges.
- `EVIDENCE_INDEX.md` — human-readable summary with source-engine provenance.

The index is a foundation, not a complete cross-engine call graph. Ghidra direct-call references may be represented as edges; data-flow links and full semantic correlation are not implemented. Verify each finding in its original engine output.

![Evidence graph](assets/evidence-graph.svg)

## 7. Optional REA companion

REA is a separate, optional CLI/MCP companion; it is not bundled and is not required for normal analysis. It can help investigate a selected native function or statically analyse an Electron ASAR archive when installed and configured. See [REA Integration](REA_INTEGRATION.md).

Example native function handoff:

```powershell
reverse-anything deep-analyze --file sample.exe --approve --rea-function main --rea-provider ghidra
```

The analysis folder includes `REA_HANDOFF.md`. A configured REA CLI may run the requested function investigation or ASAR analysis. Review the model provider's data policy before sending private code or samples to any model-backed service.

## 8. Platform coverage

| Artifact | Integrated engines | Limits |
|---|---|---|
| Android APK | JADX and Apktool | AAB processing is not implemented |
| Native PE / ELF / Mach-O | Built-in header parser, Ghidra headless and radare2 | Header metadata is not full disassembly |
| Managed .NET PE | ILSpy and optional Ghidra | Decompiled C# is not original source |
| Electron ASAR | Optional REA CLI | Requires separate REA and Node.js setup |
| IPA / Apple app | Inventory and specialist guidance | Dedicated automated IPA decompilation is not implemented |
| Java archives | Format detection | Dedicated bytecode indexing is planned |
| Web source/bundles | Inventory and specialist guidance | No live website crawling or dependency graph extraction |

## 9. Use the specialist skills

Read the root `SKILL.md`, then load the relevant specialist skill from `skills/`: Android, iOS/macOS, Windows/.NET, native binaries, web applications, databases, or reconstruction.

## 10. Rebuild into a separate project

Review all reports first. Prepare a feature inventory, architecture/dependency map, data model, API contract, unknowns, acceptance criteria and test matrix. Obtain explicit approval before writing into `WORKSPACE/REBUILT_PROJECT`. Newly written code is Tier D, not recovered original source.

## 11. Run tests

```powershell
python -m unittest discover -s tests -v
python -m compileall -q src
```

## 12. Privacy and security

- Do not place API keys, keystores, passwords, customer databases, or unrelated personal data in INPUT.
- Do not commit WORKSPACE contents to GitHub.
- Review every generated report before sharing it.
- External parsers process untrusted files; use an isolated machine for suspicious samples.
- REA is optional and may involve a model provider; review its data policy before using private artifacts.
- Do not bypass DRM, licensing, authentication, encryption, signing or access controls.
