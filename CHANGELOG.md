# REVERSE ANYTHING X — Changelog

## 4.3.0 — Unified project identity and package structure

- Established `reverse_anything_x` as the canonical Python package.
- Routed CLI entry points through the branded package and added the `reverse-anything-x` command.
- Removed the old branded package and legacy orchestrator skill instead of keeping duplicate implementation trees.
- Updated tests to import the canonical package and added identity/entry-point checks.
- Standardised specialist skills, user guides, release docs, reports, CI naming and package metadata.
- Corrected duplicate and malformed report documentation and aligned roadmap claims with implemented capabilities.
- Kept the actual repository rename as a GitHub metadata task because the connected GitHub interface does not expose the repository-settings rename operation.

## 4.2.0 — Binary metadata and evidence exports

- Added dependency-free PE, ELF, thin Mach-O and universal Mach-O header inspection with JSON and Markdown reports.
- Added a bundled Ghidra post-script to export function, symbol and string evidence as CSV.
- Added radare2 analysis output retention and best-effort JSON evidence parsing.
- Hardened subprocess logging by streaming stdout/stderr to files instead of buffering unbounded output in memory.
- Added staged-copy hash verification before and after engine processing and rejected symbolic-link path components.
- Corrected Mach-O endian/magic mapping and repaired escaped binary-signature test fixtures.
- Added focused tests for binary headers, malformed inputs and report generation.
- Packaged the Ghidra script in built distributions and expanded setup/report documentation and diagrams.

## 4.1.0 — Multi-engine analysis foundation

- Added local adapters for Ghidra headless, radare2, JADX, Apktool and ILSpy.
- Added staged-copy analysis, SHA-256 identity, duration tracking, structured manifests and per-engine status reports.
- Unified the APK compatibility command with the staged-copy analysis pipeline.
- Added engine setup, analysis report, FAQ documentation and SVG architecture diagrams.

## 4.0.1 — Initial REVERSE ANYTHING X public identity

- Introduced the REVERSE ANYTHING X project identity, tagline and branded CLI.
- Added the master orchestrator and specialist analysis skills.
- Added local inventory, SHA-256 manifest, file-signature heuristics, ZIP listing and read-only SQLite schema inspection.
- Added the initial approval-gated Android APK static-analysis workflow.
