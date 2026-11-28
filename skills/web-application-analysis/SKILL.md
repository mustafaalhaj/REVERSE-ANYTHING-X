---
name: web-application-analysis
description: Analyse supplied web application source/build files and optionally trace JavaScript/Electron ASAR applications with REA.
---
# Web Application Analysis

1. Inspect only files supplied in INPUT unless external browsing is explicitly authorised.
2. Analyse HTML/CSS/JS/TS bundles, package manifests, lockfiles, source maps, assets, route definitions and public configuration.
3. Source maps may expose source files; minified bundle formatting is not original source recovery. A browser copy cannot reveal private server source or remote databases. Redact secrets.
4. Single JavaScript/TypeScript source files are inventoried by the current CLI. For a packaged Electron `.asar` file, the 4.2 pipeline can invoke the separately installed REA CLI after explicit approval.
5. REA can map modules, imports, IPC channels and source locations. Use the REA MCP server to trace one feature across renderer, preload and main-process boundaries, citing exact source locations.
6. Do not launch the application as part of static analysis. Runtime/browser observation requires a separate explicit plan and appropriate test environment.
7. REA is optional and its results are sent to the connected AI agent; review the model provider's data policy before analysing confidential material.
