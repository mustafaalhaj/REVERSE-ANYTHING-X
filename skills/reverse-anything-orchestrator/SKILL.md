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
- SQLite: read-only schema inspection.
- Other platforms: specialist guidance and inventory only unless an automated adapter is explicitly documented.

## Workflow
1. Confirm authorisation and preserve INPUT.
2. Run `reverse-anything doctor` and `reverse-anything analyze`.
3. Select the matching specialist skill.
4. Review the target and obtain explicit approval before `deep-analyze --approve`.
5. Inspect manifests, logs, reports and engine output.
6. Label original source, decompiled representation, inference and reconstruction separately.
7. Obtain approval before writing into REBUILT_PROJECT.
8. Report actual results and unsupported areas honestly.
