# REVERSE ANYTHING X — Project Structure and Architecture

This document explains the repository layout, the responsibility of each Python module, how a target moves through the analysis pipeline, and where each generated artifact belongs.

## 1. Repository layout

```text
REVERSE-ANYTHING-X/
├── .github/
│   └── workflows/tests.yml
├── docs/
│   ├── assets/                 # Architecture, workflow and evidence diagrams
│   ├── ENGINE_SETUP.md
│   ├── REA_INTEGRATION.md
│   ├── ANALYSIS_REPORTS.md
│   ├── USER_GUIDE.md
│   ├── SECURITY.md
│   └── ...
├── skills/                     # Platform-specific analysis playbooks
├── src/
│   └── reverse_anything_x/     # Canonical Python package
│       ├── __init__.py         # Single source for __version__
│       ├── __main__.py         # python -m reverse_anything_x
│       ├── cli.py              # CLI commands and argument validation
│       ├── core.py             # Workspace, inventory, hashes, SQLite and ZIP inspection
│       ├── binary_formats.py   # PE, ELF and Mach-O header metadata
│       ├── adapters.py         # Tool discovery, staged execution and reports
│       ├── evidence.py         # Provenance-labelled evidence index
│       └── ghidra_scripts/
│           └── RaxExport.java  # Optional Ghidra post-analysis export
├── tests/                      # Unit and integration tests
├── pyproject.toml              # Distribution metadata and CLI entry points
├── README.md
├── SKILL.md
├── ROADMAP.md
└── SECURITY.md
```

The Python import namespace is `reverse_anything_x`. Do not add a second implementation under a legacy package name. Keep one canonical implementation and test its public entry points.

## 2. Module responsibilities

| Module | Responsibility | Must not do |
|---|---|---|
| `cli.py` | Parse commands, validate approval and paths, display tool status | Duplicate analysis logic |
| `core.py` | Create workspace, inventory files, hash inputs, inspect ZIP entries and SQLite schema | Execute target files or export database rows |
| `binary_formats.py` | Parse bounded PE/ELF/Mach-O header metadata | Claim full disassembly or source recovery |
| `adapters.py` | Discover local engines, stage verified copies, run approved adapters, capture logs and manifests | Modify INPUT or silently install tools |
| `evidence.py` | Normalise Ghidra/radare2 facts with provenance and direct-call edges | Invent missing edges or claim a complete call graph |
| `ghidra_scripts/RaxExport.java` | Export selected function, symbol, string and call-edge evidence from Ghidra | Replace Ghidra's analysis engine |

## 3. Architecture

![REVERSE ANYTHING X architecture](assets/architecture.svg)

The CLI is the entry point. The core inventory and binary metadata parsers are built into the package. External engines are optional adapters. The evidence index combines only the structured facts that those engines actually export.

## 4. Analysis data flow

![Approved analysis data flow](assets/deep-analysis-flow.svg)

1. The user places an authorised copy in `WORKSPACE/INPUT`.
2. The CLI validates the path and requires explicit approval for deep analysis.
3. The adapter computes SHA-256 and stages a verified copy under `WORKSPACE/ANALYSIS/deep/`.
4. The matching installed engines process the staged copy.
5. The evidence module normalises available Ghidra/radare2 exports.
6. The CLI writes a manifest and report; INPUT is checked again for integrity.

Staging is not a security sandbox. Use an isolated machine for suspicious files.

## 5. Optional REA layer

![REA integration](assets/rea-integration.svg)

REA is a separately installed optional companion for Electron ASAR analysis and targeted native-function investigation. It is not a bundled dependency and may communicate with a configured model provider. See [REA Integration](REA_INTEGRATION.md).

## 6. Versioning and commands

The package version is defined once in `src/reverse_anything_x/__init__.py`. Setuptools reads it from that file when building the distribution.

- `reverse-anything` — primary CLI command.
- `reverse-anything-x` — branded alias.
- `python -m reverse_anything_x` — module entry point.
- `reverse-anything --version` — installed version.
- `reverse-anything doctor` — discover optional tools.
- `reverse-anything analyze` — read-only inventory.
- `reverse-anything deep-analyze --file <path> --approve` — approved staged analysis.

## 7. Development and verification

```powershell
python -m pip install -e .
python -m unittest discover -s tests -v
python -m compileall -q src
reverse-anything --version
reverse-anything --help
```

CI runs the test suite on Ubuntu and Windows with Python 3.10, 3.11, 3.12 and 3.13. A change to an adapter should include tests for tool selection, missing tools, error handling, manifest output and INPUT integrity.

## 8. Contribution rules

- Add implementation only under `src/reverse_anything_x/`.
- Add or update tests whenever behavior changes.
- Update the README and relevant specialist documentation in the same change.
- Add diagrams under `docs/assets/` and link them with relative paths.
- Do not claim a roadmap item is implemented until code and tests exist.
- Never commit private samples, decompiler output, secrets or workspace artifacts.
