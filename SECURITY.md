# Security Policy

## Supported scope
REVERSE ANYTHING X is intended for local, authorised software analysis. It is not a malware sandbox and does not bypass technical protections.

## Safe defaults
- Original input is treated as read-only.
- Inventory never launches target files.
- SQLite schema inspection uses read-only mode and does not export row contents.
- APK decompilation is opt-in and static only.
- No remote upload is performed by the CLI.
- Rebuilt output is kept separate and requires user approval.

## Prohibited use
Do not use this project to bypass DRM, licensing, authentication, encryption, anti-cheat, code signing, device security, or access controls. Do not access private production systems or databases without authorisation. Do not publish third-party code, binaries, secrets, or personal data without rights.

## Reporting
Do not disclose secrets or exploit details in public issues. Until a private reporting channel is configured, avoid submitting sensitive security reports publicly.


## Third-party parser risk

The deep-analysis adapter stages a copy of the input before invoking installed third-party parsers. Staging protects the original file from intentional modification by the orchestrator; it is not a sandbox. Malformed samples may exploit vulnerabilities in Ghidra, radare2, JADX, Apktool, ILSpy, or their runtimes. Use a disposable, isolated analysis environment for suspicious files.


## Optional model-provider exposure

The core CLI does not make network requests, but optional third-party tools and the REA companion are outside that guarantee. REA may send code snippets or analysis context to its configured model provider. Review the provider policy and organisation rules before using confidential or customer samples.
