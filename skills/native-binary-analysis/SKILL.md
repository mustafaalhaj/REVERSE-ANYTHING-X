---
name: native-binary-analysis
description: Analyse authorised native PE, ELF and Mach-O files with REVERSE ANYTHING X, Ghidra and radare2.
---
# Native Binary Analysis

1. Inventory and hash the target; preserve INPUT.
2. Run `reverse-anything deep-analyze --file <relative-path> --approve` after reviewing and authorising the target.
3. Review `BINARY_METADATA.md` and `binary_metadata.json` for best-effort architecture, header and section metadata.
4. If installed, Ghidra headless imports the staged copy. The bundled post-script may export functions, symbols, defined strings and direct-call edges as CSV.
5. If installed, radare2 runs static analysis and retains stdout/stderr; JSON extraction is best-effort.
6. Review `EVIDENCE_INDEX.md` and `evidence_index.json` for provenance-labelled facts. This is not a complete call graph or data-flow model.
7. REA is optional: after selecting a known function/address from engine evidence, it can perform a targeted investigation if installed and configured.
8. Treat metadata as structural evidence, not full disassembly. Never execute unknown binaries on the host. Staging is not a sandbox.
