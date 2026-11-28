# Source Recovery Evidence Tiers

| Tier | Label | What it means | What it does not mean |
|---|---|---|---|
| A | Original source | Actual source/project files, source-map sources, or authorised debug/source artifacts are present and verified | Decompiled pseudocode |
| B | Decompiled output | A decompiler translated bytecode or machine code into a readable representation | Exact original source, formatting, comments or build project |
| C | Inferred behaviour | Architecture or behaviour inferred from resources, metadata, logs, UI, schemas or observations | Confirmed hidden implementation |
| D | New reconstruction | New code written to reproduce documented behaviour | Recovered original source |

Every claim in a report should include evidence, tool/version, method, confidence, and limitations. Do not combine tiers or present Tier B/C/D as Tier A.

## Typical technical limits

- Optimisation, obfuscation, stripping, symbol removal and encryption can reduce recoverability.
- A client app usually does not include private server-side source code or remote database contents.
- Source maps and debug symbols may improve recovery if they are included and authorised.
- Decompiled code may compile only after manual correction and reconstruction of missing build metadata and dependencies.
