# REVERSE ANYTHING X — FAQ

## Does REVERSE ANYTHING X replace Ghidra, JADX, radare2 or Apktool?

No. It coordinates selected locally installed specialist engines and organises their outputs. Those engines remain responsible for their own analysis.

## Does it recover the original source code?

Not in general. Source files included in the input may be original source (Tier A). Decompilers produce approximations (Tier B). Behavioural explanations are inferences (Tier C). A replacement project is newly written code (Tier D).

## Which artifact types are automated?

- Android APK: JADX and Apktool.
- Native PE, ELF and Mach-O: built-in header metadata, Ghidra headless and radare2.
- Managed .NET PE: ILSpy with optional Ghidra cross-inspection.
- Electron ASAR: optional REA CLI workflow when installed and configured.
- SQLite: read-only schema inspection.

AAB/IPA automation, Java archive bytecode indexing, live website crawling and dynamic sandboxing are not implemented as automated pipelines.

## What does the unified evidence index do?

It normalises selected Ghidra CSV and radare2 JSON facts into nodes with source-engine provenance, and includes direct-call edges when exported by the Ghidra script. It is not a complete call graph or data-flow engine.

## Is REA required?

No. REA is an optional separately installed companion for targeted native-function investigation and Electron ASAR analysis. Standard inventory, Ghidra, radare2, JADX, Apktool and ILSpy workflows do not require REA.

## Does REA upload my code?

REA's data handling depends on the REA configuration and selected model provider. Review the provider's policy before using private or proprietary samples. REVERSE ANYTHING X does not silently configure a remote model provider.

## Does the toolkit execute the application?

No. The current workflow is static analysis. It does not launch the target application and does not provide a dynamic sandbox.

## Are files uploaded by the Python CLI?

The Python CLI does not upload target files. It invokes tools installed on the local machine. Third-party tools and optional model providers may have their own behaviours and should be reviewed independently.

## Why is an engine marked NOT FOUND?

The adapter could not locate its command-line executable through PATH or its supported environment variable. Install it separately and restart the terminal after changing PATH.

## Why is an engine marked not-implemented?

The artifact family was identified, but an automated adapter for it is not part of this release. The roadmap records future work; it should not be mistaken for an existing feature.

## Is a successful run proof of complete analysis?

No. A successful process exit only means the tool returned exit code zero. Review logs, output completeness, warnings and limitations.

## Can I analyse software I do not own?

Only where you have permission or another valid legal basis. Do not bypass licensing, DRM, authentication, encryption or access controls.
