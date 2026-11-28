# REVERSE ANYTHING X — Roadmap

## Implemented in 4.1.0
- Multi-engine static-analysis adapter framework.
- Artifact detection for Android APK, .NET PE, native PE, ELF, Mach-O, and web-source candidates.
- Android adapters for locally installed JADX and Apktool.
- Native-binary adapters for Ghidra headless analysis and radare2.
- .NET adapter for ILSpy command-line decompilation, with optional Ghidra cross-inspection.
- Explicit approval gate, per-tool timeouts, separate output folders, logs, JSON manifest, and Markdown report.
- Detection tests for ELF, Mach-O, APK, and non-PE inputs.

## Next milestones — not implemented yet
- Reliable PE section/RVA parsing and managed-runtime metadata reports.
- Ghidra export scripts for functions, strings, symbols, imports, decompiler output and call graphs.
- radare2 JSON parsing into a unified symbol/function database.
- Android manifest/resource summaries and JADX/Apktool output correlation.
- Cross-engine evidence graph linking files, functions, classes, strings, resources and dependencies.
- Web bundle and source-map graph extraction.
- Desktop GUI with project browser, evidence graph and report viewer.
- Optional isolated dynamic-analysis adapters.

Roadmap items are plans, not current features. Each item must be implemented and tested before being advertised as supported.
