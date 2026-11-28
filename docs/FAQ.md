# FAQ

## Does REVERSE ANYTHING X replace Ghidra, JADX or Apktool?

No. It orchestrates selected local command-line tools and organises their outputs. Those specialist engines remain responsible for their own analysis.

## Does it recover the original source code?

Not in general. Source files included in the input can be preserved as original source (Tier A). Decompilers produce approximations (Tier B). Behavioural explanations are inferences (Tier C). A replacement project is newly written code (Tier D).

## Does it support every Android or Apple package?

No. The automated decompilation adapter currently supports APK. AAB and IPA are detected but have no dedicated automated adapter in this release.

## Does it execute the application?

No. The current workflow is static analysis. It does not launch the target application and does not provide a dynamic sandbox.

## Are files uploaded to a cloud service?

The Python CLI does not upload target files. It invokes tools installed on the local machine. Users should still review each external tool's behaviour and keep private samples and reports secure.

## Why is an engine marked NOT FOUND?

The adapter could not locate its command-line executable through PATH or its supported environment variable. Install it separately and restart the terminal after changing PATH.

## Why is an engine marked not-implemented?

The artifact family was identified, but an automated adapter for it is not part of this release. The roadmap records future work; it should not be mistaken for an existing feature.

## Does the unified evidence index build a complete call graph?

It exports direct call references from Ghidra when available and links them between indexed function nodes. It is not a complete call graph: unresolved/external calls, indirect calls, data-flow relationships and cross-engine edge fusion may be missing. Each record must be validated in the original engine output.

## What does native binary metadata include?

The built-in parser reports selected PE, ELF and Mach-O header fields and section/architecture summaries. It is not a full disassembler and does not yet provide complete imports, exports, relocations or load-command analysis.

## Is a successful run proof of a complete analysis?

No. A successful process exit only means the tool returned exit code zero. Review logs, output completeness, warnings and limitations.

## Can I analyse software I do not own?

Only where you have permission or another valid legal basis. Do not bypass licensing, DRM, authentication, encryption or access controls.


## Is REA required?

No. REA is an optional separately installed companion for targeted native-function investigation and Electron ASAR analysis. Standard Ghidra, radare2, JADX, Apktool, ILSpy and inventory workflows do not require it.

## Does REA send code to a model provider?

It may, depending on the REA configuration and selected provider. Review the provider's data policy before using private or proprietary samples. The core REVERSE ANYTHING X CLI does not configure or control that provider.
