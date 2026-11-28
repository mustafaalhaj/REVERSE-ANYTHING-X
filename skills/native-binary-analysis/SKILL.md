---
name: native-binary-analysis
description: Plan static inspection of native executable formats and libraries for authorised targets.
---
# Native Binary Analysis
Record format, architecture, sections, imports/exports, symbols, strings, dependencies and embedded resources. Use Ghidra or radare2 only if installed and explicitly approved. Do not execute or debug unknown targets on the host. Decompiled pseudocode is approximate and should be tied to file offsets and evidence. The current CLI inventories native binary candidates but does not invoke a native decompiler.
