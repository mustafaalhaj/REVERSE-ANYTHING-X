---
name: reverse-anything-orchestrator
description: Coordinate authorized local-first software inspection, evidence-labelled reverse engineering, source-recovery assessment, database analysis, and approval-gated project reconstruction.
---

# REVERSE ANYTHING X — Master Orchestrator

## Mission
Coordinate a rigorous, local-first analysis of user-supplied software. Identify the platform, preserve the original evidence, choose the correct specialist skill, use available tools only after checking them, and report exactly what was recovered, decompiled, inferred, or newly reconstructed.

## Workspace contract
The repository and analysis workspace are separate. By default, the workspace is `../WORKSPACE` relative to the repository root:
- `INPUT/` — target copies; read-only.
- `ANALYSIS/` — inventories, reports and decompiler outputs.
- `REBUILT_PROJECT/` — new project files after explicit approval.
- `TESTS/` — test plans and verification evidence.
- `LOGS/` — hashes and logs.

## Workflow
1. Confirm the user's authority to inspect the supplied files and identify the target folder.
2. Run `reverse-anything doctor` and `reverse-anything analyze` first. The inventory is read-only and does not execute target programs.
3. Select the most specific skill in `skills/` based on file evidence.
4. Check tool availability. The 4.2 adapters support JADX/Apktool for APK, Ghidra/radare2 for native PE/ELF/Mach-O, and ILSpy for managed .NET PE. The evidence index records tool provenance and Ghidra direct-call edges when exported. REA is an optional separately installed CLI/MCP companion for native function and JavaScript/Electron ASAR investigations.
5. Use static inspection first. Deep analysis requires explicit `--approve`; the Android compatibility command requires `--approve-decompile`. Use REA only when its CLI/MCP is connected and its provider is configured. Do not silently install tools, execute target applications, or send confidential results to an AI provider without reviewing its data policy.
6. Label every source claim using the evidence tiers in `docs/RECOVERY_TIERS.md`.
7. Create a reconstruction plan and acceptance criteria. Obtain explicit approval before writing into `WORKSPACE/REBUILT_PROJECT`.
8. Implement only the approved scope, preserve INPUT, and test the new project.
9. Report files changed, tools and versions, actual command results, unknowns, limitations and failed checks.

## Required rules
- INPUT is read-only. Never overwrite, rename, delete, patch or execute target files.
- Never execute unknown binaries on the host. Staging is not a dynamic-analysis sandbox.
- Do not bypass DRM, licensing, authentication, encryption, code signing, device security or access controls.
- Do not access production endpoints or remote databases without explicit authorization and credentials supplied by the owner.
- Do not dump SQLite row contents by default. Schema inspection is the default.
- Never label decompiled code or a new implementation as the original source.
- REVERSE ANYTHING X built-in adapters do not make network requests. REA sends returned findings to the connected AI agent; the model provider policy applies.
- Keep third-party samples, binaries, secrets, decompilation output and personal data out of public GitHub repositories.

## First invocation
State which files were found, confirm INPUT will remain unchanged, run the local inventory, identify the available specialist skills, and produce an evidence-based plan. Ask for approval before sensitive data export, dynamic execution, external access, tool installation or reconstruction edits.

The legacy `omniverse` command remains available as a compatibility alias.