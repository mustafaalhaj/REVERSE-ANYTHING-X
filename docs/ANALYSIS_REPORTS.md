# Understanding Analysis Reports

REVERSE ANYTHING X produces evidence records. A report should help another engineer reproduce what happened and understand what remains unknown.

## 1. Inventory reports

Run:

```bash
reverse-anything analyze
```

| File | Meaning |
|---|---|
| `00_EXECUTIVE_SUMMARY.md` | File count, total size, classification totals and safety notes |
| `01_INPUT_INVENTORY.csv` | Per-file path, size, extension, classification, SHA-256 and notes |
| `02_FORMAT_AND_PLATFORM_REPORT.md` | Human-readable format/platform candidates |
| `inventory_summary.json` | Machine-readable inventory totals |
| `sqlite_*_schema.md` | SQLite schema objects and columns; no row values |
| `container_*.md` | ZIP-compatible archive entry names; no extraction |
| `../LOGS/input_hashes.csv` | Input file hashes and sizes |

Classification is heuristic. An extension or signature is a lead, not proof that a file is valid or safe.

## 2. Deep-analysis output

Run an approved adapter:

```bash
reverse-anything deep-analyze --file relative/path/to/sample.apk --approve
```

The output is stored at:

```text
WORKSPACE/
└── ANALYSIS/
    └── deep/
        └── sample.apk_<sha256-prefix>/
            ├── input/                  # staged copy passed to engines
            ├── BINARY_METADATA.md      # native PE/ELF/Mach-O header summary, when applicable
            ├── binary_metadata.json    # machine-readable native metadata, when applicable
            ├── jadx/                   # when JADX is available
            ├── apktool/                # when Apktool is available
            ├── ghidra-project/         # when Ghidra is available
            ├── ghidra-evidence/        # optional functions/symbols/strings/call-edge CSVs
            ├── EVIDENCE_INDEX.md      # normalized tool-derived facts
            ├── evidence_index.json
            ├── REA_HANDOFF.md         # optional REA CLI / MCP agent instructions
            ├── radare2/                # when radare2 is available
            ├── ilspy/                  # when ILSpy is available
            ├── analysis_manifest.json
            └── DEEP_ANALYSIS_REPORT.md
```

Only the folders for the selected artifact family are created. Missing engines are recorded as `not-found`; recognised but unsupported artifact families are marked `not-implemented`. A process exit code of zero means the tool completed, not that it recovered every item.

## 3. Manifest fields

- `target`: original input path.
- `staged_target`: analysis copy supplied to the engine.
- `target_type`: heuristic target family.
- `sha256`: fingerprint of the original file at analysis start.
- `selected_adapters`: adapter names selected for this family.
- `binary_metadata`: best-effort PE/ELF/Mach-O header summary; this is not full disassembly.
- `results`: tool, status, command, output directory, return code, duration and detail.
- `safety`: target execution, CLI network access, third-party network control, optional REA provider exposure, original modification and staged-copy use.

The built-in binary report is a header summary, not full disassembly. Ghidra's post-script attempts to export functions, symbols and defined strings when compatible with the installed Ghidra version. radare2 JSON extraction is best-effort; raw stdout and stderr logs are always retained. The evidence index merges available CSV/JSON facts and records their source engine. It links direct-call edges exported by Ghidra when both endpoint functions are present. It does not yet infer data-flow edges or merge call graphs across engines.

<p align="center">
  <img src="assets/evidence-graph.svg" alt="Unified evidence graph with Ghidra direct-call edges and radare2 facts" width="100%">
</p>

## 4. Recovery evidence levels

<p align="center">
  <img src="assets/recovery-tiers.svg" alt="Four levels of source recovery evidence" width="100%">
</p>

| Tier | Label | Meaning |
|---|---|---|
| A | Original source | Source files directly supplied or independently verified |
| B | Decompiled representation | Tool-generated approximation from compiled artifacts |
| C | Inferred behaviour | An explanation supported by observed code, metadata or controlled evidence |
| D | Reconstructed implementation | Newly written replacement code |

Do not label Tier B, C or D as original source. Optimisation, obfuscation, missing symbols, compiler transformations and absent server-side components can make exact recovery impossible.

## 5. Sharing a report

Before sharing reports:
1. Review file paths and usernames.
2. Remove secrets, tokens, private URLs and customer information.
3. Check that the sample and output can legally be shared.
4. Include tool names and versions, the input hash, the exact command, failures and limitations.
5. Keep original samples and decompiler output out of public Git history unless you have explicit rights and a clear reason to publish them.
