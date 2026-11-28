# OMNIVERSE INFINITY X

<p align="center">
  <img src="docs/assets/omniverse-banner.svg" alt="OMNIVERSE INFINITY X — Reverse Engineering and Reconstruction Toolkit" width="100%">
</p>

<p align="center">
  <strong>Inspect deeply. Recover what is recoverable. Rebuild with evidence.</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Local-first" src="https://img.shields.io/badge/Architecture-Local--first-0A7B63">
  <img alt="Skills" src="https://img.shields.io/badge/Skills-9-7C3AED">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-blue.svg">
  <img alt="Status" src="https://img.shields.io/badge/Status-Experimental-orange">
</p>

**OMNIVERSE INFINITY X** is a local-first toolkit and set of AI-agent skills for authorized software inspection, reverse-engineering assistance, source-recovery assessment, database-schema analysis, and evidence-driven project reconstruction.

Place an application or project in `WORKSPACE/INPUT`, run the local inventory, and use the specialist skills to investigate the platform and plan a new implementation. The original input remains separate from the rebuilt project.

> **Reality check:** no tool can guarantee recovery of the exact original source from every compiled application. This project distinguishes original source, decompiled output, inferred behavior, and newly reconstructed code. It does not claim that a decompiler's output is the original source.

## At a glance

<p align="center">
  <img src="docs/assets/architecture.svg" alt="OMNIVERSE architecture diagram" width="100%">
</p>

| Capability | Included in this release | Notes |
|---|---:|---|
| File inventory and SHA-256 manifest | Yes | Read-only; no target execution |
| Format and platform classification | Yes | Extension and file-signature heuristics |
| ZIP-compatible package listing | Yes | Lists entries; does not extract the archive during inventory |
| SQLite schema inspection | Yes | Read-only; does not dump row contents |
| Android APK static decompilation | Optional adapter | Uses locally installed JADX and/or Apktool after explicit approval |
| iOS/macOS analysis | Specialist skill | Tool-guided procedure; no automatic native decompiler adapter yet |
| Windows/.NET analysis | Specialist skill | Tool-guided procedure; no automatic ILSpy/Ghidra adapter yet |
| Native binary analysis | Specialist skill | Static-analysis workflow; no automatic decompiler adapter yet |
| Web bundle analysis | Specialist skill | Analyzes supplied files; no live-site crawler |
| Reconstruction workspace | Yes | Separate destination; requires an approved plan |
| Dynamic sandbox / malware lab | No | Deliberately not included |

## Quick start — Windows 11

**Requirements:** Python 3.10 or newer. No third-party Python package is required for inventory and SQLite schema inspection.

```powershell
# 1. Open PowerShell in the cloned repository
py -3 --version

# 2. Create and activate a virtual environment
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install the local CLI
python -m pip install --upgrade pip
python -m pip install -e .

# 4. Create the separate workspace next to this repository
omniverse init-workspace

# 5. Check optional analysis tools
omniverse doctor
```

Copy a **copy** of the authorised target into the sibling `WORKSPACE/INPUT` folder, then run:

```powershell
omniverse analyze
```

The reports are written to `WORKSPACE/ANALYSIS`; hashes are written to `WORKSPACE/LOGS`. The inventory command does not launch the application or modify the input files.

## The workspace layout

```text
ParentFolder/
├── omniverse-infinity-x/       # This repository: skills, CLI, docs and tests
└── WORKSPACE/                  # Created by `omniverse init-workspace`
    ├── INPUT/                  # Original samples — treated as read-only
    ├── ANALYSIS/               # Inventories, reports and optional decompiler output
    ├── REBUILT_PROJECT/        # New implementation, only after approval
    ├── TESTS/                  # Test plans and evidence
    └── LOGS/                   # Hash manifests and run logs
```

<p align="center">
  <img src="docs/assets/workspace-layout.svg" alt="Workspace folder layout" width="90%">
</p>

## Use the AI skills

This repository includes a master `SKILL.md` and specialist skills under `skills/`:

1. `omniverse-orchestrator` — selects and coordinates the workflow.
2. `android-recovery` — APK/AAB evidence, manifest, resources and DEX.
3. `ios-macos-analysis` — IPA/app bundles, plist, frameworks and symbols.
4. `windows-dotnet-analysis` — PE and managed .NET inspection.
5. `native-binary-analysis` — native binary static-analysis workflow.
6. `web-application-analysis` — HTML, CSS, JS bundles, source maps and manifests.
7. `database-recovery` — supplied local databases and SQLite schema.
8. `reconstruction` — creates a plan for a separate, new project after approval.

Skill files are instructions for an AI assistant; they do not install JADX, Ghidra, ILSpy, or platform SDKs. Import the relevant skill folder using the documented skill mechanism of your AI client. Then ask the assistant to read the root `SKILL.md` and the relevant specialist `skills/<name>/SKILL.md`.

Example prompt:

```text
Read the OMNIVERSE INFINITY X root SKILL.md and select the correct specialist skill.
Inspect only ../WORKSPACE/INPUT. Start with the local inventory and preserve the input files.
Attempt source recovery only where the supplied artifacts and installed tools support it.
Separate original source, decompiled output, inferred behavior, and newly reconstructed code.
Prepare a reconstruction plan. Do not write to REBUILT_PROJECT until I approve it.
```

See the complete guide: **[docs/USER_GUIDE.md](docs/USER_GUIDE.md)**.

## Optional Android APK decompilation

The included adapter supports `.apk` files only. Install JADX and Apktool from their official sources and make sure their command-line executables are available in `PATH`. Check availability:

```powershell
omniverse doctor
```

After reviewing the APK and confirming you are authorised to inspect it:

```powershell
omniverse android-decompile --file app.apk --approve-decompile
```

Outputs go to `WORKSPACE/ANALYSIS/decompiled/<apk-name>/`. The adapter uses static tools; it does not install or launch the APK. JADX typically produces Java-like decompiled representations; Apktool decodes resources, manifest and Smali. Neither guarantees exact original Java/Kotlin source. AAB and IPA decompilation are not implemented by this adapter.

## Run the tests

```powershell
python -m unittest discover -s tests -v
python -m compileall -q src
```

GitHub Actions runs the unit test suite on pushes and pull requests.

## Safety and legal scope

- Use only software and data you own or are authorised to inspect.
- Do not bypass DRM, licensing, authentication, code signing, device protections or access controls.
- Never execute unknown APK/EXE/IPA files on your main computer.
- The current release performs static analysis only; dynamic execution is not provided.
- A client application does not normally contain private server source code or a remote database.
- Do not publish app binaries, decompiled third-party code, credentials, personal data or customer databases in this repository.
- Read [SECURITY.md](SECURITY.md) and [docs/RECOVERY_TIERS.md](docs/RECOVERY_TIERS.md) before analysis.

## Roadmap

See [ROADMAP.md](ROADMAP.md). The project is experimental: supported paths and platform adapters will expand as they are implemented and tested.

## License

MIT. See [LICENSE](LICENSE).
