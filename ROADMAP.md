# REVERSE ANYTHING X — Roadmap

## Implemented in 4.2.0

- Multi-engine local static-analysis orchestration for APK, native PE/ELF/Mach-O, and managed .NET artifacts.
- Dependency-free PE metadata parser for architecture, optional-header metadata and section table.
- Dependency-free ELF header inspection for class, endianness, architecture, entry point and header-table offsets/counts.
- Thin and universal Mach-O header/architecture inspection with byte-order handling.
- JSON and Markdown binary metadata reports.
- Ghidra headless import with a bundled post-script that exports function, symbol, string and direct-call evidence as CSV when the installed Ghidra supports the script.
- Unified evidence index that merges Ghidra/radare2 facts with provenance and Ghidra direct-call edges; other cross-reference types remain future work.
- radare2 analysis output retention and best-effort JSON extraction.
- Unified provenance-labelled evidence index that normalises Ghidra CSV and radare2 JSON facts into JSON/Markdown node records, including direct Ghidra call edges when exported.
- JADX + Apktool APK workflows and ILSpy managed .NET workflow.
- Optional REA CLI companion for Electron ASAR static analysis and targeted native-function investigation, with a generated agent handoff guide.
- Optional REA CLI handoff and direct native-function / JavaScript ASAR workflows, with a documented MCP setup path.
- Staged-copy analysis with input hashes checked before staging, after staging and after engine completion.
- Symbolic-link path rejection and bounded-memory subprocess log streaming.
- Structured manifest, per-engine status, duration, exit code and troubleshooting logs.
- Engine setup guide, report reference, FAQ, and architecture/engine/workflow SVG diagrams.
- Unit tests for PE/ELF/Mach-O metadata, malformed headers, staging, missing engines and workspace boundaries.

## Next milestones — not implemented yet

### Binary analysis depth
- PE RVA-to-file-offset mapping, imports, exports, resources, relocations and Authenticode metadata.
- ELF program-header/section-table traversal, dynamic symbols, relocations, notes and build IDs.
- Mach-O load-command parsing, fat-slice inspection, symbols, dylibs and code-signing metadata.
- Ghidra decompiler output, richer reference types, call-site validation and version-tested script integration.
- Robust radare2 structured command orchestration with schema-aware output validation.
- ILSpy decompilation output indexing and metadata correlation.

### Android and Apple
- AAB analysis through bundletool and APK-set generation where authorised.
- Android manifest/resource indexing and correlation between JADX and Apktool output.
- IPA extraction, embedded Mach-O correlation, plist and entitlement evidence.
- Swift/Objective-C metadata and symbol analysis.

### Evidence intelligence
- Cross-engine evidence graph linking files, functions, classes, strings, resources and dependencies.
- Searchable symbol/string index and cross-reference navigation.
- Reproducible project database, incremental analysis cache and report diffing.
- Cross-engine call-graph fusion, data-flow edges, evidence confidence scoring and finding-level citations to exact output locations.

### AI-assisted reconstruction
- Optional local-model interface with explicit user-controlled provider configuration.
- Evidence-grounded explanation agent that cites files, functions and tool output.
- Reconstruction planner with human approval gates and generated acceptance tests.
- No autonomous modification of target input or execution of unknown binaries.

### User experience
- Desktop GUI with project browser, evidence graph and report viewer.
- Exportable HTML/PDF reports.
- Plugin/adapter SDK and integration tests against pinned tool versions.

### Security and reliability
- Optional isolated worker/container integration for hostile samples.
- Resource limits, tool version checks and signed provenance metadata.
- Cross-platform CI including Windows and macOS.
- Integration tests against pinned Ghidra, JADX, Apktool, radare2 and ILSpy releases.

Roadmap items are plans, not current features. Each item must be implemented and tested before being advertised as supported.
