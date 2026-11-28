# REA Integration Guide

REVERSE ANYTHING X can work alongside **REA (Reverse Engineer Anything)**, an independent local-first CLI and MCP server for coding agents. REA contributes guided investigations, native pseudocode/assembly, callers/callees, references, JavaScript/Electron module tracing and evidence-backed explanations. REVERSE ANYTHING X retains its own inventory, hashes, specialist adapters, binary metadata and evidence reports.

This is an optional companion integration. REA is not bundled, copied or silently installed by this project.

<p align="center">
  <img src="assets/rea-integration.svg" alt="REVERSE ANYTHING X and REA complementary analysis layers" width="100%">
</p>

## 1. Prepare Node.js

REA's current setup guide requires a supported Node.js release (22.23.4+, 24.22.1+ or 26.12.1+) and npm. Check the current requirements in the official [REA setup guide](https://rea.tools/get-started/).

```powershell
node --version
npm --version
```

## 2. Install and connect REA

For a global CLI installation:

```powershell
npm install --global rea-agents
```

Or connect a supported coding agent through REA's setup flow:

```powershell
npx rea-agents@latest setup
```

Review the proposed configuration changes and approve them yourself. Setup registers REA's local MCP server and installs the matching investigation skill. Restart the coding agent when setup finishes. If Windows PowerShell blocks the npm package-runner script, use `npx.cmd rea-agents@latest setup` (and `npm.cmd` for npm commands).

REA supports multiple MCP-capable clients. See the official [REA FAQ](https://rea.tools/faq/) for the current client list, update and troubleshooting steps.

## 3. Check availability from REVERSE ANYTHING X

```powershell
reverse-anything doctor
```

The doctor command checks whether `rea`, `node` and `npm` are discoverable. This is only an executable-presence check; it does not validate REA's provider configuration or MCP health.

## 4. Native binary workflow

First copy an authorised native executable or library into `WORKSPACE/INPUT`, then run the normal inventory and analysis:

```powershell
reverse-anything analyze
reverse-anything deep-analyze --file sample.exe --approve
```

The output includes `REA_HANDOFF.md`, which provides the staged target path and a focused investigation prompt.

If you already know a function name or address and have configured a REA native provider, you can invoke REA's function workflow directly:

```powershell
reverse-anything deep-analyze --file sample.exe --approve --rea-function main --rea-provider ghidra
```

Supported provider choices exposed by this adapter are `ghidra`, `hopper` and `ida`. The provider must already be configured and supported by your host/target combination. REA's native analysis guide explains the current provider requirements and the function workflow: [Native Binary Analysis](https://rea.tools/guides/native/).

The optional REA CLI run uses the staged copy produced by REVERSE ANYTHING X. Its JSON output and logs are stored under the analysis folder.

## 5. JavaScript / Electron ASAR workflow

For an `.asar` file, the pipeline automatically selects REA if its CLI is installed:

```powershell
reverse-anything deep-analyze --file app.asar --approve
```

This invokes REA's static application analysis workflow against the staged ASAR file. REA also supports extracted application directories when run directly:

```powershell
rea analyze-javascript-application "C:\Apps\Example\resources\app.asar" --json
```

REA can map modules, imports, IPC channels and source locations. See the official [JavaScript and Electron guide](https://rea.tools/guides/javascript/).

## 6. MCP agent workflow

Once REA is connected to your coding agent, ask a focused question rather than requesting a blind full clone. Example:

> Use REA to inspect the staged executable in REA_HANDOFF.md. Start with a binary overview, find relevant strings and functions, trace callers/callees, inspect pseudocode and assembly, then explain one feature with exact addresses and evidence. Do not execute the target. Separate observations, inferences and newly reconstructed code.

For JavaScript/Electron:

> Use REA to trace one feature in the staged ASAR from UI event through renderer, preload, IPC and main-process handler. Cite exact source locations and explain unresolved links.

## 7. Data handling and safety

- REA analyses targets locally, but its results are sent to the connected AI agent; the model provider's data policy applies to those results. Review that policy before using private or confidential samples.
- REA's native provider may start or communicate with a local analysis application such as Ghidra, Hopper or IDA. Follow the provider's own security and licence requirements.
- REVERSE ANYTHING X's staged copy is not a security sandbox. Both tools parse untrusted data; use a disposable isolated machine for suspicious samples.
- Do not execute target applications unless you have a separate, controlled runtime-analysis plan and authorisation.
- REA is an independent project. Check its official releases and documentation rather than assuming every REA feature is available in every installed version.

## Official REA resources

- [REA project](https://github.com/morluto/rea)
- [Setup guide](https://rea.tools/get-started/)
- [Native binary guide](https://rea.tools/guides/native/)
- [JavaScript / Electron guide](https://rea.tools/guides/javascript/)
- [FAQ and troubleshooting](https://rea.tools/faq/)
