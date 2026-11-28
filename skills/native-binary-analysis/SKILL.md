---
name: native-binary-analysis
description: Analyse authorised native PE, ELF and Mach-O files with REVERSE ANYTHING X, Ghidra and radare2.
---
# Native Binary Analysis

1. Inventory and hash the target; preserve INPUT.
2. Run `reverse-anything deep-analyze --file <relative-path> --approve` after reviewing and authorising the target.
3. Review `BINARY_METADATA.md` and `binary_metadata.json` for best-effort architecture, header and section metadata.
4. If installed, Ghidra headless imports the staged copy and the bundled post-script may export functions, symbols and defined strings as CSV.
5. If installed, radare2 runs static analysis and retains stdout/stderr; JSON extraction is best-effort.
6. Treat metadata as structural evidence, not full disassembly. Tie conclusions to offsets, symbols and native engine output.
7. Never execute unknown binaries on the host. Staging is not a sandbox.
