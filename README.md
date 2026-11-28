# REVERSE ANYTHING X

<p align="center">
  <img src="docs/assets/reverse-anything-x-banner.svg" alt="REVERSE ANYTHING X — Reverse Engineering Anything" width="100%">
</p>

<p align="center">
  <strong>Reverse Engineering Anything. Understand. Recover. Rebuild.</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Local-first" src="https://img.shields.io/badge/Architecture-Local--first-0A7B63">
  <img alt="Skills" src="https://img.shields.io/badge/AI%20Skills-9-7C3AED">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-blue.svg">
  <img alt="Status" src="https://img.shields.io/badge/Status-Experimental-orange">
</p>

**REVERSE ANYTHING X** is a local-first software reverse-engineering toolkit that combines a Python CLI with specialist AI-agent skills. It helps developers inspect software they own or are authorised to analyse, understand application structure, assess what source material can be recovered, and plan a clean reconstruction based on verifiable evidence.

The project is designed for practical software analysis across Android, iOS/macOS, Windows/.NET, native binaries, web applications, and local databases. Actual automation depends on the artifact type and the tools installed on the user's machine; the current release does not provide a universal decompiler.

> **Important:** "Reverse Engineering Anything" is the project tagline, not a claim that every file or application can be fully recovered. Decompiled output is not the same as original source code. REVERSE ANYTHING X clearly separates original source, decompiled representations, inferred behaviour, and newly reconstructed code.

## What it does

| Capability | Current release | Details |
|---|---:|---|
| File inventory and SHA-256 manifest | Included | Read-only inventory; target files are not executed |
| File-format and platform classification | Included | Extension and file-signature heuristics |
| ZIP-compatible package listing | Included | Lists entries without extracting archive contents during inventory |
| SQLite schema inspection | Included | Read-only; does not export database row contents |
| Android APK static decompilation | Optional adapter | Uses locally installed JADX and/or Apktool after explicit approval |
| iOS/macOS analysis | Specialist skill | Guided inspection of app bundles, plist files, frameworks and symbols |
| Windows/.NET analysis | Specialist skill | Guided PE and managed-assembly inspection |
| Native binary analysis | Specialist skill | Static-analysis workflow for native executable formats |
| Web application analysis | Specialist skill | Analysis of supplied source files, bundles, source maps and manifests |
| Project reconstruction planning | Included | Evidence-based plan for a separate, new implementation |
| Dynamic sandbox / malware lab | Not included | Unknown target files are never executed by the current release |

<p align="center">
  <img src="docs/assets/architecture.svg" alt="REVERSE ANYTHING X architecture diagram" width="100%">
</p>

## Quick start — Windows 10/11

**Requirements:** Python 3.10 or newer. No third-party Python package is required for inventory and SQLite schema inspection.

```powershell
# 1. Open PowerShell in the cloned repository
py -3 --version

# 2. Create and activate a virtual environment
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install REVERSE ANYTHING X
python -m pip install --upgrade pip
python -m pip install -e .

# 4. Create the separate workspace
reverse-anything init-workspace

# 5. Check optional analysis tools
reverse-anything doctor
```

Copy an authorised target into the sibling `WORKSPACE/INPUT` folder, then run:

```powershell
reverse-anything analyze
```

Reports are written to `WORKSPACE/ANALYSIS`; SHA-256 hashes are written to `WORKSPACE/LOGS`. The inventory command does not launch the application or modify the input files.

The previous `omniverse` CLI command remains available as a compatibility alias. The Python import package also remains `omniverse` for compatibility with existing scripts.

## Workspace layout

```text
ParentFolder/
├── reverse-anything-x/          # Repository: CLI, skills, docs and tests
└── WORKSPACE/                   # Created by "reverse-anything init-workspace"
    ├── INPUT/                   # Original samples — treated as read-only
    ├── ANALYSIS/                # Inventories, reports and optional decompiler output
    ├── REBUILT_PROJECT/         # New implementation, only after approval
    ├── TESTS/                   # Test plans and evidence
    └── LOGS/                    # Hash manifests and run logs
```

<p align="center">
  <img src="docs/assets/workspace-layout.svg" alt="Workspace folder layout" width="90%">
</p>

## AI-agent skills

The repository includes a master orchestrator skill and specialist skills under `skills/`:

1. `reverse-anything-orchestrator` — selects and coordinates the workflow.
2. `android-recovery` — APK/AAB evidence, manifest, resources and DEX inspection.
3. `ios-macos-analysis` — IPA/app bundles, plist, frameworks and symbols.
4. `windows-dotnet-analysis` — PE and managed .NET inspection.
5. `native-binary-analysis` — native binary static-analysis workflow.
6. `web-application-analysis` — HTML, CSS, JS bundles, source maps and manifests.
7. `database-recovery` — supplied local databases and SQLite schema.
8. `reconstruction` — plans a separate new project after approval.

Skill files are instructions for an AI assistant; they do not install JADX, Ghidra, ILSpy, or platform SDKs. Import the relevant skill folder using the documented skill mechanism of your AI client. Start with the root `SKILL.md`, then load the relevant specialist skill.

Example prompt:

```text
Read the REVERSE ANYTHING X root SKILL.md and select the correct specialist skill.
Inspect only ../WORKSPACE/INPUT. Start with the local inventory and preserve the input files.
Attempt source recovery only where the supplied artifacts and installed tools support it.
Separate original source, decompiled output, inferred behaviour, and newly reconstructed code.
Prepare a reconstruction plan. Do not write to REBUILT_PROJECT until I approve it.
```

See the complete [User Guide](docs/USER_GUIDE.md).

## Optional Android APK decompilation

The included adapter supports `.apk` files only. Install JADX and Apktool from their official sources and make sure their command-line executables are available in `PATH`. Check availability:

```powershell
reverse-anything doctor
```

After reviewing the APK and confirming you are authorised to inspect it:

```powershell
reverse-anything android-decompile --file app.apk --approve-decompile
```

Outputs go to `WORKSPACE/ANALYSIS/decompiled/<apk-name>/`. The adapter uses static tools; it does not install or launch the APK. JADX typically produces Java-like decompiled representations; Apktool decodes resources, manifest and Smali. Neither guarantees exact original Java/Kotlin source. AAB and IPA decompilation are not implemented by this adapter.

## Evidence and recovery levels

Every report must distinguish four types of material:

- **Tier A — Original source:** source/project files that are actually present and verified.
- **Tier B — Decompiled output:** a tool-generated representation of compiled code; not the original source.
- **Tier C — Inferred behaviour:** conclusions supported by resources, metadata, logs, schemas or observations.
- **Tier D — New reconstruction:** newly written code intended to reproduce documented behaviour.

See [Recovery Evidence Tiers](docs/RECOVERY_TIERS.md).

## Run the tests

```powershell
python -m unittest discover -s tests -v
python -m compileall -q src
```

GitHub Actions runs the unit test suite on pushes and pull requests.

## Responsible use and security

- Use only software and data you own or are authorised to inspect.
- Do not bypass DRM, licensing, authentication, code signing, encryption, or access controls.
- Never execute unknown APK/EXE/IPA files on your main computer.
- The current release performs static analysis only; dynamic execution is not provided.
- A client application does not normally contain private server source code or a remote database.
- Do not publish third-party app binaries, decompiled code, credentials, personal data or customer databases in this repository.
- Read [SECURITY.md](SECURITY.md) and [docs/SECURITY.md](docs/SECURITY.md) before analysis.

## Roadmap

See [ROADMAP.md](ROADMAP.md). The project is experimental: supported paths and platform adapters will expand as they are implemented and tested.

## GitHub keywords / topics

Suggested repository topics for discoverability:

`reverse-engineering` · `reverse-engineering-tools` · `software-analysis` · `static-analysis` · `decompilation` · `source-recovery` · `software-reconstruction` · `android-apk` · `apk-analysis` · `binary-analysis` · `dotnet` · `ios-analysis` · `sqlite` · `web-analysis` · `ai-agent` · `agent-skills` · `python` · `local-first`

## License

MIT. See [LICENSE](LICENSE).
