# REVERSE ANYTHING X — Roadmap

## Implemented in 4.3.0

- Canonical Python package: `reverse_anything_x`.
- Branded CLI commands: `reverse-anything` and `reverse-anything-x`.
- Consistent project naming across user guides, specialist skills, setup docs, report references, CI and package metadata.
- Tests for canonical package imports and CLI entry points.
- Existing compatibility clutter and duplicate legacy skill/asset files removed from the active project tree.

## Implemented in 4.2.0

- Multi-engine local static-analysis orchestration for APK, native PE/ELF/Mach-O, and managed .NET artifacts.
- Dependency-free PE metadata parser for architecture, optional-header metadata and section table.
- Dependency-free ELF header inspection for class, endianness, architecture, entry point and header-table offsets/counts.
- Thin and universal Mach-O header/architecture inspection with byte-order handling.
- JSON and Markdown binary metadata reports.
- Ghidra headless import with a bundled post-script that exports function, symbol and string evidence as CSV when supported.
- radare2 analysis output retention and best-effort JSON extraction.
- JADX + Apktool APK workflows and ILSpy managed .NET workflow.
- Staged-copy analysis with input hashes checked before staging, after staging and after engine completion.
- Symbolic-link path rejection and bounded-memory subprocess log streaming.
- Structured manifest, per-engine status, duration, exit code and troubleshooting logs.

## Next milestones — not implemented yet

### Binary analysis depth
- PE RVA-to-file-offset mapping, imports, exports, resources, relocations and Authenticode metadata.
- ELF program-header/section-table traversal, dynamic symbols, relocations, notes and build IDs.
- Mach-O load-command parsing, fat-slice inspection, symbols, dylibs and code-signing metadata.
- Ghidra decompiler output, references, call graphs and cross-reference export through version-tested scripts.
- Robust radare2 structured command orchestration with schema-aware output validation.
- ILSpy decompilation output indexing and metadata correlation.

### Android and Apple
- AAB analysis through bundletool and APK-set generation where authorised.
- Android manifest/resource indexing and correlation between JADX and Apktool output.
- IPA extraction, embedded Mach-O correlation, plist and entitlement evidence.
- Swift/Objective-C metadata and symbol analysis.

### Evidence intelligence and AI
- Cross-engine evidence graph linking files, functions, classes, strings, resources and dependencies.
- Searchable symbol/string index, cross-reference navigation and evidence provenance.
- Optional local-model interface and evidence-grounded explanation agent.
- Reconstruction planner with human approval gates and generated acceptance tests.

### User experience and security
- Desktop GUI with project browser, evidence graph and report viewer.
- Exportable HTML/PDF reports.
- Plugin/adapter SDK and pinned engine integration tests.
- Optional isolated worker/container integration for hostile samples.
- Resource limits, tool version checks and signed provenance metadata.

Roadmap items are plans, not current features. Each item must be implemented and tested before being advertised as supported.
