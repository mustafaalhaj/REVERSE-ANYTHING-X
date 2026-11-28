# Changelog

## 4.2.0 — Binary metadata and evidence exports

- Added dependency-free PE, ELF, thin Mach-O and universal Mach-O header inspection with JSON and Markdown reports.
- Added a bundled Ghidra post-script to export function, symbol, string and direct-call evidence as CSV.
- Added a unified provenance-labelled evidence index that links Ghidra call edges and normalises radare2 JSON facts.
- Added radare2 analysis output retention and best-effort JSON evidence parsing.
- Hardened subprocess logging by streaming stdout/stderr to files instead of buffering unbounded output in memory.
- Added Windows batch-wrapper argument guards against cmd.exe metacharacter injection.
- Added optional REA CLI integration for native function analysis and JavaScript/Electron ASAR analysis, plus generated MCP handoff instructions.
- Added staged-copy hash verification before and after engine processing and rejected symbolic-link path components.
- Corrected Mach-O endian/magic mapping and repaired escaped binary-signature test fixtures.
- Added focused tests for binary headers, malformed inputs and report generation.
- Packaged the Ghidra script in built distributions and expanded setup/report documentation and diagrams.

## 4.1.0 — Multi-engine analysis foundation

- Added local adapters for Ghidra headless, radare2, JADX, Apktool and ILSpy.
- Added dependency-free PE/ELF/Mach-O header and section metadata reports.
- Added an optional Ghidra post-script for function, symbol and defined-string CSV evidence.
- Added radare2 JSON evidence capture when output is parseable.
- Added staged-copy analysis, SHA-256 identity, duration tracking, structured manifests and per-engine status reports.
- Unified the APK compatibility command with the staged-copy analysis pipeline.
- Added CLI timeout validation and clearer doctor output.
- Added engine setup, analysis report, FAQ documentation and SVG architecture diagrams.

## 4.0.1 — REVERSE ANYTHING X rebrand

- Renamed the public project identity to REVERSE ANYTHING X.
- Added the `reverse-anything` CLI command while retaining `omniverse` as a compatibility alias.
- Updated project documentation, skills, security text and banner.
- Kept the Python import package name `omniverse` for compatibility.

## 4.0.0 — Initial public-ready skills and CLI release

- Added root orchestrator Skill and eight specialist Skills.
- Added local inventory, SHA-256 manifest, file-signature heuristics and ZIP listing.
- Added read-only SQLite schema inspection without exporting row contents.
- Added optional static APK adapter using installed JADX/Apktool after explicit approval.
- Added tool discovery, user guide, SVG diagrams, GitHub Actions tests and repository safety files.
