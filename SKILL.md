---
name: reverse-anything-x
description: Guide authorised software reverse engineering, static inspection, source-recovery assessment, database analysis, and evidence-based reconstruction with REVERSE ANYTHING X.
---

# REVERSE ANYTHING X — Master Orchestrator

## Canonical project interface
- Python package: `reverse_anything_x`
- CLI: `reverse-anything` and `reverse-anything-x`
- Source tree: `src/reverse_anything_x/`
- Specialist workflows: `skills/`

## Workspace contract
The workspace is separate from the repository, normally `../WORKSPACE`:
- `INPUT/` — target copies; read-only.
- `ANALYSIS/` — inventories, reports and decompiler outputs.
- `REBUILT_PROJECT/` — new implementation after explicit approval.
- `TESTS/` — test plans and verification evidence.
- `LOGS/` — hashes and logs.

## Workflow
1. Confirm the user's authority to inspect supplied files.
2. Run `reverse-anything doctor` and `reverse-anything analyze`.
3. Select the most specific skill in `skills/`.
4. Check tool availability. Current adapters can invoke JADX/Apktool for APKs, Ghidra headless/radare2 for native PE/ELF/Mach-O candidates, and ILSpy for managed .NET PE files.
5. Use static inspection first. Deep analysis requires explicit `--approve`. Never silently install tools, execute target applications, or make network calls.
6. Label source claims using `docs/RECOVERY_TIERS.md`.
7. Obtain explicit approval before writing into `WORKSPACE/REBUILT_PROJECT`.
8. Preserve INPUT and test every new implementation.
9. Report actual tools, versions, commands, results, unknowns and limitations.

## Required rules
- INPUT is read-only. Never overwrite, rename, delete, patch or execute target files.
- No dynamic-analysis sandbox is included.
- Do not bypass DRM, licensing, authentication, encryption, code signing, device security or access controls.
- Do not access production endpoints or remote databases without explicit authorisation.
- Do not dump SQLite row contents by default.
- Never label decompiled code or a new implementation as original source.
- Keep samples, binaries, secrets, decompilation output and personal data out of public repositories.

## First invocation
State which files were found, confirm INPUT will remain unchanged, run the inventory, identify available skills and produce an evidence-based plan. Ask for approval before sensitive export, dynamic execution, external access, tool installation or reconstruction edits.
