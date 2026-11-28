---
name: reverse-anything-x
description: Guide authorised software reverse engineering, static inspection, source-recovery assessment, database analysis, and evidence-based project reconstruction with REVERSE ANYTHING X.
---

# REVERSE ANYTHING X — Master Orchestrator

## Mission
Coordinate local-first analysis of user-supplied software. Identify the platform, preserve the original evidence, select a supported local engine, and report exactly what was recovered, decompiled, inferred, or newly reconstructed.

## Canonical project interface
- Python package: `reverse_anything_x`
- CLI: `reverse-anything` (also `reverse-anything-x`)
- Version: read from `reverse_anything_x.__version__`
- Repository source tree: `src/reverse_anything_x/`
- Specialist workflows: `skills/`

## Workspace contract
The repository and analysis workspace are separate. By default, the workspace is `../WORKSPACE` relative to the repository root:
- `INPUT/` — target copies; read-only.
- `ANALYSIS/` — inventories, reports and decompiler outputs.
- `REBUILT_PROJECT/` — new project files after explicit approval.
- `TESTS/` — test plans and verification evidence.
- `LOGS/` — hashes and logs.

## Workflow
1. Confirm the user's authority to inspect the supplied files and identify the target folder.
2. Run `reverse-anything doctor` and `reverse-anything analyze` first.
3. Select the most specific skill in `skills/` based on file evidence.
4. Check tool availability. The current adapters can invoke JADX/Apktool for APKs, Ghidra headless/radare2 for native PE/ELF/Mach-O candidates, and ILSpy for managed .NET PE files. Never assume a tool is installed.
5. Use static inspection first. Deep analysis requires explicit `--approve`. Do not install tools, execute target applications, or make network calls without explicit approval.
6. Label every source claim using `docs/RECOVERY_TIERS.md`.
7. Obtain explicit approval before writing into `WORKSPACE/REBUILT_PROJECT`.
8. Implement only the approved scope, preserve INPUT, and test the new project.
9. Report files changed, tools and versions, actual command results, unknowns, limitations and failed checks.

## Required rules
- INPUT is read-only. Never overwrite, rename, delete, patch or execute target files.
- Never execute unknown binaries on the host. This release has no dynamic-analysis sandbox.
- Do not bypass DRM, licensing, authentication, encryption, code signing, device security or access controls.
- Do not access production endpoints or remote databases without explicit authorisation and credentials supplied by the owner.
- Do not dump SQLite row contents by default.
- Never label decompiled code or a new implementation as original source.
- Keep third-party samples, binaries, secrets, decompilation output and personal data out of public GitHub repositories.

## First invocation
State which files were found, confirm INPUT will remain unchanged, run the local inventory, identify available specialist skills, and produce an evidence-based plan. Ask for approval before sensitive data export, dynamic execution, external access, tool installation or reconstruction edits.
