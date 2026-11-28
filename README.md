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
  <img alt="Release" src="https://img.shields.io/badge/Release-4.3.0-6D5DFB">
  <img alt="CI" src="https://github.com/mustafaalhaj/REVERSE-ANYTHING-X/actions/workflows/tests.yml/badge.svg">
</p>

**REVERSE ANYTHING X** is an AI-first, MCP-native reverse-engineering toolkit. It exposes a programmable tool interface that lets MCP-compatible AI agents call its local analysis pipeline, while specialist engines such as Ghidra, radare2, JADX, Apktool and ILSpy provide the underlying analysis. A Python CLI and specialist agent skills remain available as complementary interfaces.

The project is designed for practical software analysis across Android, iOS/macOS, Windows/.NET, native binaries, web applications, and local databases. Actual automation depends on the artifact type and the tools installed on the user's machine; the current release does not provide a universal decompiler.

> **Important:** "Reverse Engineering Anything" is the project tagline, not a claim that every file or application can be fully recovered. Decompiled output is not the same as original source code. REVERSE ANYTHING X clearly separates original source, decompiled representations, inferred behaviour, and newly reconstructed code.

## What it does

| Capability | Current release | Details |
|---|---:|---|
| File inventory and SHA-256 manifest | Included | Read-only inventory; target files are not executed |
| File-format and platform classification | Included | Extension and file-signature heuristics |
| ZIP-compatible package listing | Included | Lists entries without extracting archive contents during inventory |
| SQLite schema inspection | Included | Read-only; does not export database row contents |
| Android APK static decompilation | Implemented adapter | Runs locally installed JADX and/or Apktool after explicit approval |
| iOS/macOS analysis | Specialist skill | Guided inspection of app bundles, plist files, frameworks and symbols |
| Windows/.NET analysis | Implemented adapter | Detects managed PE candidates and invokes locally installed ILSpy; optional Ghidra cross-inspection |
| Native binary analysis | Implemented adapters | Built-in PE/ELF/Mach-O header metadata plus local Ghidra headless and radare2 analysis |
| Unified evidence index | Implemented foundation | Normalises Ghidra CSV and radare2 JSON facts with provenance and Ghidra direct-call edges |
| MCP server for AI agents | Implemented optional interface | Exposes status, workspace setup, inventory, approval-gated static analysis and report reading to MCP-compatible clients |\n| Optional REA companion | Optional local adapter | REA CLI handoff for Electron ASAR analysis and targeted native-function investigation when configured |
| Web application analysis | Specialist skill | Analysis of supplied source files, bundles, source maps and manifests |
| Project reconstruction planning | Included | Evidence-based plan for a separate, new implementation |
| Dynamic sandbox / malware lab | Not included | Unknown target files are never executed by the current release |

<p align="center">
  <img src="docs/assets/architecture.svg" alt="REVERSE ANYTHING X architecture diagram" width="100%">
</p>

## Project overview

REVERSE ANYTHING X is built around a simple idea: **understand the software artifact before attempting to rebuild it**. Instead of promising a one-click recovery of every application, it organises the reverse-engineering process into repeatable stages: identify, inspect, analyse, document, and — when approved — reconstruct.

The toolkit is intended for software developers, maintainers, security researchers working within an authorised scope, migration teams, and engineers who need to understand legacy applications or software artifacts for which the original project files are incomplete or unavailable.

### Typical use cases

- **Legacy application assessment:** map the files, frameworks, resources, manifests, and database structures present in an application package.
- **Android application inspection:** review APK metadata, resources, manifest information, DEX-related artifacts, and optionally run supported static decompilation tools.
- **Desktop software analysis:** identify executable formats and assess whether a supplied Windows binary appears to contain managed .NET components or native code.
- **Web application review:** organise supplied HTML, CSS, JavaScript bundles, source maps, manifests, and static assets for further inspection.
- **Database structure discovery:** inspect SQLite tables, indexes, views, and schema definitions without exporting user records by default.
- **Software migration and reconstruction:** turn verified findings into a technical specification and a separately implemented replacement project.
- **Technical documentation:** produce inventories, hashes, evidence notes, limitations, and a reproducible analysis trail.

### Analysis workflow

1. **Identify** — classify the supplied files and detect likely formats and platforms.
2. **Preserve** — keep the original input separate and record SHA-256 hashes.
3. **Inspect** — inventory files, list supported package contents, and inspect local database schemas.
4. **Select tools** — check which optional tools are installed before attempting specialised analysis.
5. **Analyse** — use the relevant specialist skill and record the evidence behind each conclusion.
6. **Assess recovery** — distinguish original source files from decompiled output and inferred behaviour.
7. **Plan reconstruction** — document architecture, features, dependencies, data structures, unknowns, and acceptance criteria.
8. **Rebuild with approval** — create a new implementation in a separate directory and verify it with tests.

### What the reports help answer

- What files and file types are present?
- Which platforms or technologies are suggested by the available evidence?
- Which optional analysis tools are installed on this machine?
- What database structures can be identified without exposing record contents?
- Which findings are confirmed, which are tool-generated, and which remain assumptions?
- What can realistically be recovered from the supplied artifact?
- What additional source files, credentials, API contracts, or backend components are still missing?
- What would be required to build and test a clean replacement?

### Design principles

- **Local-first:** analysis is performed on the user's machine; the CLI does not upload target files to a remote service.
- **Evidence-driven:** findings should be traceable to files, metadata, tool output, or explicitly stated assumptions.
- **Non-destructive:** original input is kept separate from analysis output and new project files.
- **Modular:** specialist skills provide focused workflows for different software platforms and artifact types.
- **Tool-aware:** optional tools are detected rather than assumed to be installed.
- **Honest recovery claims:** decompilation is approximate; a reconstructed implementation is new work, not recovered original source.
- **Approval-gated:** sensitive analysis steps and reconstruction writes require explicit user approval.

### Important technical limitations

Reverse engineering has limits. A compiled client application usually cannot reveal private server-side source code, remote databases, deployment secrets, or services that are not included in the supplied files. Obfuscation, optimisation, stripping, encryption, missing symbols, and platform protections can reduce what can be understood. Even when decompilation succeeds, names, comments, formatting, build configuration, and original project structure may be missing.

The current release is primarily a static-analysis and workflow toolkit. It is not a universal decompiler, dynamic malware sandbox, debugger, or automatic source-code restoration system. See the [Roadmap](ROADMAP.md) for planned integrations that are not yet implemented.


## Detailed capability map

REVERSE ANYTHING X is an AI-first analysis toolkit with MCP as its agent-facing interface. The CLI remains useful for direct human operation; specialist skills guide reasoning, and external engines perform the specialised analysis.

| Layer | Responsibility | What it does not imply |
|---|---|---|
| MCP server | Exposes status, inventory, approval-gated analysis and report-reading tools to MCP-compatible agents | It is a local tool interface, not a hosted multi-tenant service |\n| Python CLI | Creates the workspace, inventories files, hashes inputs, detects formats, checks local tools, inspects SQLite schema, and orchestrates approved local analysis adapters | It is not a full reverse-engineering suite by itself |
| Master orchestrator | Chooses a workflow, applies safety rules, and coordinates specialist instructions | It does not magically install tools or inspect files without access |
| Specialist skills | Provide platform-specific checklists and analysis guidance | A skill is not a compiled integration or proof that a tool ran |
| External analysis tools | Perform specialised decompilation or binary inspection when installed locally | Their presence and output do not guarantee complete source recovery |
| Reconstruction workflow | Converts verified findings into a plan and a new implementation | Rebuilt code is not the original application source |

### Platform and artifact coverage

- **Android:** APK inventory and an optional approved static decompilation route using JADX and/or Apktool. The adapter currently accepts APK files; AAB processing is not implemented.
- **Apple platforms:** the iOS/macOS specialist skill guides examination of supplied IPA or app-bundle contents, property lists, frameworks, and symbols. Automated IPA decompilation is not currently included.
- **Windows and .NET:** the adapter performs a best-effort managed PE check and can invoke locally installed ILSpy for project-style decompilation; Ghidra is available as an optional cross-inspection engine.
- **Native executables:** the adapter writes dependency-free PE/ELF/Mach-O header reports, can create a Ghidra headless project with a post-script exporting functions, symbols and strings, and can retain radare2 JSON evidence when the engine is installed. A provenance-labelled evidence index normalises Ghidra CSV and radare2 JSON findings; full cross-engine call-graph fusion remains planned.
- **Web applications:** the web skill organises supplied source, bundles, source maps, manifests, and assets. For Electron `.asar` files, an optional locally installed REA CLI adapter can perform static JavaScript application analysis; it does not crawl a live website.
- **Databases:** the CLI can inspect SQLite schema in read-only mode. It does not dump application records, passwords, tokens, or personal data.

### Expected analysis deliverables

Depending on the files supplied, the workflow can produce a file inventory, SHA-256 manifest, format/platform notes, SQLite schema summaries, optional APK decompiler output and logs, a recovery-evidence assessment, a provenance-labelled unified evidence index, an optional `REA_HANDOFF.md` for a connected agent, a list of unknowns, and a reconstruction plan. Not every report is generated for every target: output depends on the detected artifact types and installed tools.

A useful final report should answer five questions: **What was inspected? Which tools actually ran? What evidence was found? What remains unknown? What can be rebuilt responsibly?**

### Who is it for?

- Developers maintaining legacy or undocumented applications.
- Software owners assessing whether supplied build artifacts are sufficient for maintenance or migration.
- Engineers planning a replacement when original project files are missing.
- Security and research teams conducting authorised static analysis.
- Technical teams documenting application structure, dependencies, and database schemas.

## Reverse-engineering glossary

- **Static analysis:** examining files, metadata, code representations, and structures without running the target program.
- **Decompilation:** translating compiled code into a higher-level representation; the result may differ substantially from the original source.
- **Disassembly:** representing machine instructions in assembly language.
- **Source recovery:** locating original source files when they are present, or assessing which parts can be approximated from available artifacts.
- **Software reconstruction:** implementing a new project from documented behaviour and verified evidence.
- **Evidence tier:** a label that tells readers whether a finding is original source, decompiler output, an inference, or newly written code.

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

The canonical Python package is `reverse_anything_x`. Use the `reverse-anything` or `reverse-anything-x` command.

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

Outputs go to a hash-qualified folder under `WORKSPACE/ANALYSIS/deep/`. The adapter stages a copy before invoking static tools; it does not install or launch the APK. JADX typically produces Java-like decompiled representations; Apktool decodes resources, manifest and Smali. Neither guarantees exact original Java/Kotlin source. AAB and IPA decompilation are not implemented by this adapter.

## Multi-engine deep analysis (4.3.0)

REVERSE ANYTHING X now has a real adapter layer inspired by the complementary strengths of Ghidra, radare2, JADX, Apktool and ILSpy. It does not reimplement those mature engines; it detects the artifact, selects the matching local tools, runs them with explicit approval, and organises the evidence in one analysis folder.

| Target | Engines | Current integration |
|---|---|---|
| Android APK | JADX + Apktool | Java-like decompilation plus resources, manifest and Smali decoding |
| Native PE / ELF / Mach-O | Built-in parser + Ghidra headless + radare2 | PE sections / image base, ELF header metadata, Mach-O architecture headers, Ghidra project import and evidence export script, radare2 raw/JSON evidence where parseable |
| Managed .NET PE | ILSpy + optional Ghidra | Managed PE detection, project-style decompilation and optional Ghidra cross-inspection |
| Web source/bundles | Built-in inventory | Detailed dependency/source-map graph extraction is planned |
| iOS IPA / AAB | Not yet automated | Detection/planning only; dedicated adapters are future work |
| Agent-guided investigations | REA (optional CLI / MCP) | Native function investigation and JavaScript/Electron ASAR tracing when REA is separately installed and configured |

Install the tools you want to use separately from their official projects. REVERSE ANYTHING X does not silently download or install third-party binaries.

```powershell
# Detect installed engines
reverse-anything doctor

# Inventory the target folder first
reverse-anything analyze

# Run matching engines on an APK (after reviewing it)
reverse-anything deep-analyze --file app.apk --approve

# Run matching engines on a Windows executable or native binary
reverse-anything deep-analyze --file sample.exe --approve

# Optionally ask REA to inspect a known native function/address
reverse-anything deep-analyze --file sample.exe --approve --rea-function main --rea-provider ghidra

# Increase the per-engine timeout when needed
reverse-anything deep-analyze --file firmware.bin --approve --timeout 3600
```

The target must be inside `WORKSPACE/INPUT`. Symbolic links are rejected; the input SHA-256 is checked before staging, after staging and after analysis. Results are stored under `WORKSPACE/ANALYSIS/deep/<target-name>_<sha256-prefix>/`, including the staged input copy, native `BINARY_METADATA.md` / `binary_metadata.json` summaries, `DEEP_ANALYSIS_REPORT.md`, `analysis_manifest.json`, engine logs and generated tool projects/output. Ghidra's optional `RaxExport.java` post-script attempts to export functions, symbols and defined strings as CSV. Available Ghidra and radare2 exports are normalised into `EVIDENCE_INDEX.md` and `evidence_index.json`, with source-engine and source-file provenance. Ghidra direct-call references are linked as graph edges when exported; data-flow links and cross-engine call-graph fusion are not implemented. The `android-decompile` command remains a compatibility alias to the same staged-copy pipeline.

**Important:** this release is an orchestration layer, not a replacement for the engines themselves. Ghidra/radare2/ILSpy/JADX/Apktool must be installed and configured on the local machine. Tool output is a derived representation, not proof of original source recovery. The target is not launched by this workflow; nevertheless, parsers process untrusted files, so only analyse artifacts you are authorised to inspect and use an isolated machine for suspicious samples. Dedicated AAB/IPA automation, Java archive bytecode indexing, dynamic debugging, cross-engine call-graph fusion and a fully autonomous AI reasoning agent are not yet implemented; REA remains an optional, separately installed companion. Binary metadata parsing is a lightweight header summary, not a substitute for specialist disassembly.

## Engine map and analysis flow

<p align="center">
  <img src="docs/assets/engine-matrix.svg" alt="Engine integration matrix" width="100%">
</p>

<p align="center">
  <img src="docs/assets/deep-analysis-flow.svg" alt="Approved deep-analysis workflow" width="100%">
</p>

<p align="center">
  <img src="docs/assets/evidence-graph.svg" alt="Unified evidence graph with Ghidra direct-call edges and radare2 facts" width="100%">
</p>

<p align="center">
  <img src="docs/assets/rea-integration.svg" alt="REVERSE ANYTHING X and REA complementary analysis layers" width="100%">
</p>

See [Project Structure](docs/PROJECT_STRUCTURE.md) for the module map and architecture, the [Engine Setup Guide](docs/ENGINE_SETUP.md) for specialist-tool installation, the [MCP Integration Guide](docs/MCP_INTEGRATION.md) for AI-agent connectivity, the [REA Integration Guide](docs/REA_INTEGRATION.md) for optional companion workflows, [Analysis Reports](docs/ANALYSIS_REPORTS.md) for output interpretation, and the [FAQ](docs/FAQ.md) for common questions.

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

GitHub Actions runs the unit test suite on Python 3.10–3.13 for pushes and pull requests.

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
