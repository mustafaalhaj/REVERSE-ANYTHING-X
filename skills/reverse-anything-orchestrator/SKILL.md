---
name: reverse-anything-orchestrator
description: Coordinate authorised local-first analysis using REVERSE ANYTHING X and its specialist skills.
---
# REVERSE ANYTHING X — Specialist Orchestrator

Read the root `SKILL.md` first. Use the canonical package `reverse_anything_x` and CLI commands `reverse-anything` / `reverse-anything-x`.

## Supported adapters
- Android APK: JADX and Apktool.
- Native PE / ELF / Mach-O: built-in metadata parser, Ghidra headless and radare2.
- Managed .NET PE: ILSpy and optional Ghidra.
- Electron ASAR: optional REA CLI workflow.
- SQLite: read-only schema inspection.
- Unified evidence index: provenance-labelled Ghidra CSV and radare2 JSON facts, including exported Ghidra direct-call edges.

## Workflow
1. Confirm authorisation and preserve INPUT.
2. Run `reverse-anything doctor` and `reverse-anything analyze`.
3. Select the matching specialist skill.
4. Review the target and obtain explicit approval before `deep-analyze --approve`.
5. Inspect manifests, logs, native engine output and the evidence index.
6. Use optional REA only for a focused investigation with a configured provider; review its data policy.
7. Label original source, decompiled representation, inference and reconstruction separately.
8. Obtain approval before writing into REBUILT_PROJECT.
9. Report actual results and unsupported areas honestly.
