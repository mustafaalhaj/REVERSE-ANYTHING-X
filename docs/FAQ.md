# REVERSE ANYTHING X — FAQ

## Does REVERSE ANYTHING X replace Ghidra, JADX, radare2 or Apktool?

No. It coordinates selected locally installed specialist engines and organises their outputs. Those engines remain responsible for their own analysis.

## Does it recover the original source code?

Not in general. Source files included in the input may be original source (Tier A). Decompilers produce approximations (Tier B). Behavioural explanations are inferences (Tier C). A replacement project is newly written code (Tier D).

## Which artifact types are automated?

- Android APK: JADX and Apktool.
- Native PE, ELF and Mach-O: built-in header metadata, Ghidra headless and radare2.
- Managed .NET PE: ILSpy with optional Ghidra cross-inspection.
- SQLite: read-only schema inspection.

AAB, IPA, Java archive bytecode indexing, live website crawling and dynamic sandboxing are not implemented as automated pipelines.

## Does it execute the application?

No. The current workflow is static analysis. It does not launch the target application and does not provide a dynamic sandbox.

## Are files uploaded to a cloud service?

The Python CLI does not upload target files. It invokes tools installed on the local machine. Third-party tools may have their own behaviours and should be reviewed independently.

## Why is an engine marked NOT FOUND?

The adapter could not locate its command-line executable through PATH or its supported environment variable. Install it separately and restart the terminal after changing PATH.

## Why is an engine marked not-implemented?

The artifact family was identified, but an automated adapter for it is not part of this release. The roadmap records future work; it should not be mistaken for an existing feature.

## Is a successful run proof of complete analysis?

No. A successful process exit only means the tool returned exit code zero. Review logs, output completeness, warnings and limitations.

## Can I analyse software I do not own?

Only where you have permission or another valid legal basis. Do not bypass licensing, DRM, authentication, encryption or access controls.
