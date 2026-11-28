---
name: reverse-anything-x
description: Guide authorised software reverse engineering, static inspection, source-recovery assessment, evidence indexing, and evidence-based reconstruction with REVERSE ANYTHING X.
---

# REVERSE ANYTHING X — Master Orchestrator

## Canonical project interface
- Python package: `reverse_anything_x`
- MCP server: `reverse-anything-mcp` (optional dependency group: `.[mcp]`)\n- MCP tools: `rax_status`, `rax_init_workspace`, `rax_inventory`, `rax_analyze_file`, `rax_read_report`\n- CLI: `reverse-anything` and `reverse-anything-x`
- Source tree: `src/reverse_anything_x/`
- Specialist workflows: `skills/`

## Workspace contract
The workspace is separate from the repository, normally `../WORKSPACE`:
- `INPUT/` — target copies; read-only.
- `ANALYSIS/` — inventories, reports, decompiler outputs and evidence index.
- `REBUILT_PROJECT/` — new implementation after explicit approval.
- `TESTS/` — test plans and verification evidence.
- `LOGS/` — hashes and logs.

## Workflow
1. Confirm the user's authority to inspect supplied files.
2. Prefer the MCP tools when connected: call `rax_status`, then `rax_inventory`. Otherwise run `reverse-anything doctor` and `reverse-anything analyze`.
3. Select the most specific skill in `skills/`.
4. Check tool availability. Current adapters can invoke JADX/Apktool for APKs, Ghidra headless/radare2 for native PE/ELF/Mach-O, ILSpy for managed .NET PE files, and optional REA for Electron ASAR/native-function handoff.
5. Use static inspection first. Through MCP, `rax_analyze_file` requires `approved=true`; through CLI, deep analysis requires explicit `--approve`. Do not silently install tools, execute target applications, or make network calls.
6. Review `EVIDENCE_INDEX.md` and `evidence_index.json`; trace each finding to its source engine and file.
7. Label source claims using `docs/RECOVERY_TIERS.md`.
8. Obtain explicit approval before writing into `WORKSPACE/REBUILT_PROJECT`.
9. Preserve INPUT and test every new implementation.
10. Report actual tools, versions, commands, results, unknowns and limitations.

## Required rules
- INPUT is read-only. Never overwrite, rename, delete, patch or execute target files.\n- MCP analysis must not be invoked until the user explicitly confirms authorisation; set `approved=true` only after that confirmation.\n- MCP report reads are confined to `WORKSPACE/ANALYSIS`; do not attempt path traversal or symbolic-link access.
- No dynamic-analysis sandbox is included.
- Do not bypass DRM, licensing, authentication, encryption, code signing, device security or access controls.
- Do not access production endpoints or remote databases without explicit authorisation.
- Do not dump SQLite row contents by default.
- Never label decompiled code or a new implementation as original source.
- REA is an optional separately installed companion; review its model-provider/data policy before using it with private samples.
- Keep samples, binaries, secrets, decompilation output and personal data out of public repositories.

## MCP agent contract\nUse the MCP server as the callable interface, not as evidence that an external engine is installed. Check `rax_status` first. Use `rax_inventory` before selecting a target. Ask for explicit authorisation before calling `rax_analyze_file` with `approved=true`. Read generated reports with `rax_read_report`, and cite exact report paths and evidence. The server defaults to stdio; remote Streamable HTTP deployments require an authenticated HTTPS proxy and must not be exposed publicly without access control.\n\n## First invocation
State which files were found, confirm INPUT will remain unchanged, run the inventory, identify available skills and produce an evidence-based plan. Ask for approval before sensitive export, dynamic execution, external access, tool installation or reconstruction edits.
