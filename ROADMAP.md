# REVERSE ANYTHING X — Roadmap

## Implemented in 4.1.0

- Multi-engine static-analysis adapter framework.
- Best-effort detection for APK, AAB, IPA, Java archives, managed/native PE, ELF, Mach-O, native libraries and web-source candidates.
- Android APK adapters for locally installed JADX and Apktool.
- Native-binary adapters for Ghidra headless and radare2.
- Managed .NET adapter for ILSpy, with optional Ghidra cross-inspection.
- Staged-copy processing, SHA-256 identity, per-tool timeouts, execution duration, logs, JSON manifest and Markdown report.
- Explicit approval gate and input/workspace path validation.
- Engine installation guide, report reference, FAQ, and architecture/engine/workflow SVG diagrams.
- Unit tests for staged-copy preservation, missing engines, unsupported formats and path boundaries.

## Next milestones — not implemented yet

### Analysis depth
- PE section/RVA parsing with correct RVA-to-file-offset mapping and import/export metadata.
- ELF program-header, section, dynamic symbol and relocation summaries.
- Mach-O load-command, architecture-slice and symbol summaries.
- Android manifest/resource summary and correlation between JADX and Apktool output.
- Ghidra headless post-scripts to export functions, strings, symbols, imports, decompiler output and call graphs.
- Structured radare2 JSON parsing into a unified function/symbol database.
- ILSpy output indexing and metadata correlation.

### Evidence intelligence
- Cross-engine evidence graph linking files, functions, classes, strings, resources and dependencies.
- Searchable symbol/string index and cross-reference navigation.
- Reproducible project database and incremental analysis cache.
- Evidence provenance, confidence labels and report diffing.

### AI-assisted reconstruction
- Optional local-model interface with explicit user-controlled provider configuration.
- Evidence-grounded explanation agent that cites files, functions and tool output.
- Reconstruction planner with human approval gates and generated acceptance tests.
- No autonomous modification of target input or execution of unknown binaries.

### User experience
- Desktop GUI with project browser, evidence graph and report viewer.
- Exportable HTML/PDF reports.
- Plugin/adapter SDK and integration tests against pinned tool versions.

### Security
- Optional isolated worker/container integration for hostile samples.
- Resource limits and safer subprocess handling.
- Tool version checks and signed provenance metadata.

Roadmap items are plans, not current features. Each item must be implemented and tested before being advertised as supported.
