# REVERSE ANYTHING X — Optional REA Integration

REA is an optional companion agent/CLI for investigations that benefit from an agent-guided pass over native functions or Electron/JavaScript application bundles. It is not bundled with REVERSE ANYTHING X and is not required for the normal analysis pipeline.

## 1. Responsibility boundaries

| Component | Responsibility |
|---|---|
| REVERSE ANYTHING X | Preserves input, stages a copy, runs selected static engines, records hashes/logs and builds the evidence index |
| Ghidra / radare2 | Produce native binary analysis, functions, symbols, strings and references |
| REA | Optional agent-guided investigation using the configured provider and selected native function or JavaScript application |
| Model provider | Processes prompts/context according to the provider and REA configuration |

REA does not replace Ghidra or radare2. It complements their evidence with a focused investigation. The evidence index remains the source map for engine-derived facts.

## 2. Prerequisites

1. Install REA separately by following the installation instructions for the REA release you choose.
2. Ensure the `rea` command is available in PATH.
3. Install Node.js/npm if required by the REA JavaScript/Electron workflow.
4. Configure the REA provider and MCP/CLI integration independently.
5. Review the provider's data policy before analysing private or proprietary source.

Verify:

```powershell
reverse-anything doctor
rea --help
node --version
npm --version
```

The `doctor` command only checks executable discovery. It does not validate provider credentials, MCP connectivity, compatibility or analysis quality.

## 3. Native function investigation

First run normal native analysis and review the Ghidra/radare2 outputs. Select a function name or address from the evidence; do not ask REA to guess a function without an evidence trail.

```powershell
reverse-anything deep-analyze --file sample.exe --approve --rea-function main --rea-provider ghidra
```

The CLI exposes these provider values: `ghidra`, `hopper`, and `ida`. The chosen provider must already be configured and usable by your REA installation.

The adapter invokes REA with the staged copy and records its result under `rea-function/`. The analysis directory also contains `REA_HANDOFF.md`, which records the selected artifact family, staged path, suggested investigation prompt and provider choice.

A function investigation should:
- Identify the function and its address.
- Inspect callers, callees, pseudocode, assembly and referenced constants where available.
- Cite exact addresses and tool-derived evidence.
- Separate direct observations from hypotheses.
- Avoid executing the target application.

## 4. Electron ASAR / JavaScript application analysis

The current adapter recognises `.asar` files and can invoke REA's JavaScript application analysis workflow:

```powershell
reverse-anything deep-analyze --file application.asar --approve
```

When REA is available, the adapter invokes its `analyze-javascript-application` workflow and retains the command logs under `rea/`. If REA is missing, the report records `not-found` and leaves an `REA_HANDOFF.md` file with manual next steps.

This is static analysis. It does not launch the Electron application or access live services.

## 5. MCP workflow

If you use REA through an MCP-compatible client instead of its CLI, use the generated `REA_HANDOFF.md` as a starting brief. Supply the staged copy path and a narrow question, then request exact source locations, addresses and tool evidence. The MCP connection and model provider are configured outside REVERSE ANYTHING X.

Do not assume the CLI adapter can inspect MCP server state. It only detects and invokes the local `rea` executable.

## 6. Output and limitations

- `REA_HANDOFF.md` — optional instructions and context for a companion investigation.
- `rea/` — logs/output from Electron ASAR analysis, when run.
- `rea-function/` — logs/output from a selected native-function investigation, when run.
- `analysis_manifest.json` — records REA as an adapter result when it is invoked.
- `DEEP_ANALYSIS_REPORT.md` — includes the actual adapter status.

REA is optional, separately installed and provider-dependent. Do not treat generated explanations as ground truth. Verify every conclusion against Ghidra, radare2, source files, exact addresses or other evidence. The model provider may receive code or prompts; never submit confidential samples without checking the provider's terms and your organisation's rules.
