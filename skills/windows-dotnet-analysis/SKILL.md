---
name: windows-dotnet-analysis
description: Analyse authorised Windows PE files and managed .NET assemblies with static inspection tools.
---
# Windows and .NET Analysis
Identify PE architecture, imports, resources, symbols and whether an assembly is managed .NET. If installed and authorised, use ILSpy/ilspycmd for managed assemblies or Ghidra for native binaries. Never execute unknown EXE/DLL files on the host or bypass licensing. Decompiled C# and native pseudocode are not guaranteed original source. This release has inventory and tool discovery; automated ILSpy/Ghidra adapters are future work.
