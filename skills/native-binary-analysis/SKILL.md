---
name: native-binary-analysis
description: Analyse authorised native PE, ELF and Mach-O binaries with built-in metadata, Ghidra, radare2 and optional REA.
---
# Native Binary Analysis

1. Preserve and hash the original input. Use only a staged copy for external analysis.
2. Run `reverse-anything analyze` and review the detected format, architecture and SHA-256.
3. The built-in parser provides PE section/image-base metadata, ELF header metadata, and thin/universal Mach-O architecture headers. It is not a full disassembler.
4. After explicit approval, run `reverse-anything deep-analyze --file <relative-path> --approve`. If installed, Ghidra headless imports the sample and the bundled post-script attempts to export functions, symbols, strings and direct-call edges. radare2 output is also retained.
5. Review `BINARY_METADATA.md`, `DEEP_ANALYSIS_REPORT.md`, `analysis_manifest.json`, `EVIDENCE_INDEX.md`, Ghidra CSV exports and raw engine logs.
6. If REA is connected through MCP, use it for deeper function investigations: follow callers/callees, references, pseudocode, assembly and constants. If the REA CLI is installed and you know a function name/address, use `--rea-function <name-or-address> --rea-provider ghidra`.
7. Keep direct-call edges labelled as Ghidra-derived. They may omit indirect/external calls and are not a complete call graph.
8. Tie claims to exact addresses and tool outputs. Decompiled pseudocode is approximate; never call it original source.
9. Do not execute or debug unknown targets on the host. Staging is not a sandbox; use an isolated machine for suspicious samples.
