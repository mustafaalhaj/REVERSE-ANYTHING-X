---
name: windows-dotnet-analysis
description: Analyse authorised Windows PE and managed .NET assemblies with REVERSE ANYTHING X, ILSpy and Ghidra.
---
# Windows and .NET Analysis

1. Inventory and hash the target; never execute the EXE or DLL.
2. Run `reverse-anything deep-analyze --file <relative-path> --approve` after reviewing and authorising the target.
3. The toolkit checks the PE CLI data directory to identify likely managed .NET assemblies.
4. For managed PE files, the adapter invokes local `ilspycmd` when available; Ghidra is an optional cross-inspection engine.
5. For native PE files, review built-in PE header and section metadata, then Ghidra/radare2 outputs if installed.
6. Decompiled C# and native pseudocode are derived representations, not original source.
7. Optional REA native-function investigation is available with `--rea-function` after selecting a function/address from evidence.
8. Do not bypass licensing, signing, authentication or access controls.
