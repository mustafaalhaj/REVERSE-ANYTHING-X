# Security and Responsible Use

REVERSE ANYTHING X is designed for local, authorised software inspection. It is not a malware execution environment or an access-control bypass tool.

## Safe defaults

- INPUT is read-only.
- Inventory does not launch target files.
- ZIP-compatible archives are listed, not recursively extracted by inventory.
- SQLite is opened in read-only mode; row contents are not exported.
- APK decompilation is a separate opt-in command and does not run the APK.
- No external network upload is performed by the CLI.
- Rebuilt output is kept separate and requires user approval.

## Prohibited workflows

- Bypassing DRM, licensing, authentication, encryption, anti-cheat, device security or code-signing restrictions.
- Accessing private or production systems without authorisation.
- Extracting credentials, tokens, private keys or personal data unrelated to the approved analysis.
- Executing unknown applications on a primary workstation.
- Publishing third-party source, binaries, databases or assets without rights.

## Reporting a vulnerability

Do not publish secrets or exploitable details in public issues. Contact the repository maintainer privately through the security reporting channel configured on the GitHub repository. Until such a channel is configured, do not submit sensitive reports publicly.


## Staged analysis is not a sandbox

The deep-analysis adapter computes a SHA-256 hash and copies the input to an analysis-specific directory. It asks installed third-party tools to process that staged copy. This protects the original from intentional modification by the orchestrator, but it does not isolate parser processes from the operating system. Vulnerabilities in third-party parsers may still be exploitable by malformed input. Use a disposable VM or otherwise isolated machine for suspicious samples, and do not treat the approval flag as a safety guarantee.


## Optional REA and model providers

The core REVERSE ANYTHING X CLI does not upload target files. Optional REA integration may send selected code or analysis context to the model provider configured in REA. This traffic is outside the core CLI's network controls. Review provider data policies before analysing private or proprietary samples.
