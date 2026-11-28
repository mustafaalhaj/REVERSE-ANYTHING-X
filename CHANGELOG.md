# REVERSE ANYTHING X — Changelog

## 4.3.0 — Unified project identity and evidence workflow

- Established `reverse_anything_x` as the canonical Python package and made the branded CLI entry points primary.
- Added the `reverse-anything-x` command and a package/CLI version check.
- Preserved the latest native-analysis improvements, optional REA integration and provenance-labelled evidence index while migrating the package.
- Standardised specialist skills, user guides, setup docs, report references, CI naming and release metadata.
- Removed duplicate legacy package/skill/banner files from the active tree.
- Added the REA integration guide and companion architecture diagram.
- The GitHub repository URL rename remains a separate repository-settings operation; the connected interface does not expose that endpoint.

## 4.2.0 — Binary metadata, evidence exports and REA handoff

- Added dependency-free PE, ELF, thin Mach-O and universal Mach-O header inspection with JSON and Markdown reports.
- Added Ghidra post-script exports for functions, symbols, strings and direct-call edges.
- Added a unified provenance-labelled evidence index normalising Ghidra CSV and radare2 JSON findings.
- Added radare2 analysis output retention and best-effort JSON evidence parsing.
- Hardened subprocess logging and staged-copy hash verification; rejected symbolic-link targets.
- Added optional REA CLI handoff for native function analysis and Electron ASAR static JavaScript analysis.
- Added generated MCP handoff instructions, evidence graph visualisation and tests for evidence indexing.

## 4.1.0 — Multi-engine analysis foundation

- Added local adapters for Ghidra headless, radare2, JADX, Apktool and ILSpy.
- Added staged-copy analysis, SHA-256 identity, duration tracking, structured manifests and per-engine status reports.
- Added engine setup, analysis report, FAQ documentation and SVG architecture diagrams.

## 4.0.1 — Initial REVERSE ANYTHING X public identity

- Introduced the REVERSE ANYTHING X project identity, tagline and branded CLI.
- Added the master orchestrator and specialist analysis skills.
- Added local inventory, SHA-256 manifest, signature heuristics, ZIP listing and read-only SQLite schema inspection.
