# Changelog

## 4.1.0 — Multi-engine analysis foundation

- Added local adapters for Ghidra headless, radare2, JADX, Apktool and ILSpy.
- Added staged-copy analysis: engines receive a hash-verified copy rather than the original INPUT file.
- Added SHA-256 identity, duration tracking, structured manifests and per-engine status reports.
- Unified the APK compatibility command with the staged-copy analysis pipeline.
- Added CLI timeout validation and clearer doctor output.
- Added automated tests for staging, input preservation, unsupported formats, missing engines and workspace boundaries.
- Added engine setup, analysis report, FAQ documentation and new SVG architecture diagrams.

## 4.0.1 — REVERSE ANYTHING X rebrand

- Renamed the public project identity to REVERSE ANYTHING X.
- Added the `reverse-anything` CLI command while retaining `omniverse` as a compatibility alias.
- Updated the README, package metadata, master skill, user guide, publishing guides, security text and project banner.
- Added searchable Python package keywords and documented recommended GitHub topics.
- Kept the existing Python import package name `omniverse` to avoid breaking existing scripts.

## 4.0.0 — Initial public-ready skills and CLI release

- Added root orchestrator Skill and eight specialist Skills.
- Added local inventory, SHA-256 manifest, file-signature heuristics and ZIP listing.
- Added read-only SQLite schema inspection without exporting row contents.
- Added optional static APK adapter using installed JADX/Apktool after explicit approval.
- Added tool discovery, English user guide, SVG diagrams, GitHub Actions tests and repository safety files.
- Documented unsupported integrations and recovery limitations.
