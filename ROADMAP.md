# REVERSE ANYTHING X — Roadmap

## Implemented in 4.3.0
- Canonical Python package: `reverse_anything_x`.
- Branded CLI commands: `reverse-anything` and `reverse-anything-x`.
- Consistent project naming across user guides, specialist skills, setup docs, report references, CI and package metadata.
- Tests for canonical package imports and CLI entry points.
- Removed duplicate legacy implementation and skill/asset files from the active tree.

## Implemented in 4.2.0
- Multi-engine local static-analysis orchestration for APK, native PE/ELF/Mach-O, and managed .NET artifacts.
- Dependency-free PE, ELF, thin Mach-O and universal Mach-O header inspection with JSON and Markdown reports.
- Ghidra headless import with a bundled post-script exporting function, symbol and string evidence as CSV when supported.
- radare2 analysis output retention and best-effort JSON extraction.
- JADX + Apktool APK workflow and ILSpy managed .NET workflow.
- Staged-copy analysis with SHA-256 checks before staging, after staging and after engine completion.
- Symbolic-link path rejection, bounded-memory subprocess logging, manifests and per-engine reports.

## Next milestones — not implemented yet
### Binary analysis depth
- PE RVA-to-file-offset mapping, imports, exports, resources, relocations and Authenticode metadata.
- ELF program headers, sections, dynamic symbols, relocations, notes and build IDs.
- Mach-O load commands, fat slices, symbols, dylibs and code-signing metadata.
- Ghidra decompiler output, references, call graphs and cross-reference export.
- Structured radare2 orchestration and ILSpy output indexing.

### Android and Apple
- AAB analysis through bundletool.
- Android manifest/resource indexing and JADX/Apktool correlation.
- IPA extraction, embedded Mach-O correlation, plist and entitlement evidence.
- Swift/Objective-C metadata and symbol analysis.

### Evidence intelligence and AI
- Cross-engine evidence graph, searchable symbol index and evidence provenance.
- Optional local-model interface and evidence-grounded explanation agent.
- Reconstruction planner with human approval gates and generated acceptance tests.

### User experience and security
- Desktop GUI, HTML/PDF reports, adapter SDK and pinned engine integration tests.
- Optional isolated worker/container integration, resource limits and signed provenance metadata.

Roadmap items are plans, not current features. Each item must be implemented and tested before being advertised as supported.
