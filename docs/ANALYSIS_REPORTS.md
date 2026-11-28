# REVERSE ANYTHING X — Analysis Report Reference

The CLI creates evidence records to make each analysis reproducible. A report records what the tool attempted; it does not guarantee complete recovery.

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
            ├── input/                    # staged copy passed to engines
            ├── jadx/                     # when JADX is available
            ├── apktool/                  # when Apktool is available
            ├── BINARY_METADATA.md        # native header summary when applicable
            ├── binary_metadata.json      # native metadata as JSON
            ├── ghidra-project/            # when Ghidra is available
            ├── ghidra-evidence/           # optional functions/symbols/strings CSVs
            ├── radare2/                   # logs and best-effort JSON evidence
            ├── ilspy/                     # when ILSpy is available
            ├── analysis_manifest.json
            └── DEEP_ANALYSIS_REPORT.md
```

Only folders for the selected artifact family are created. Missing engines are recorded as `not-found`; recognised but unsupported families are marked `not-implemented`.

## 3. Manifest fields

- `target`: original input path.
- `staged_target`: analysis copy supplied to engines.
- `target_type`: heuristic target family.
- `sha256`: fingerprint of the original file at analysis start.
- `selected_adapters`: adapter names selected for this family.
- `binary_metadata`: best-effort PE/ELF/Mach-O header summary; not full disassembly.
- `results`: tool, status, command, output directory, return code, duration and detail.
- `safety`: assertions about target execution, network access, original modification and staged-copy use.

Review each engine's logs and generated project. A zero exit code means the process completed; it does not prove that every function or resource was recovered.

## 4. Recovery evidence levels

![Source recovery evidence tiers](assets/recovery-tiers.svg)

| Tier | Label | Meaning |
|---|---|---|
| A | Original source | Source files directly supplied or independently verified |
| B | Decompiled representation | Tool-generated approximation from compiled artifacts |
| C | Inferred behaviour | Explanation supported by observed code, metadata or controlled evidence |
| D | Reconstructed implementation | Newly written replacement code |

Do not label Tier B, C or D as original source. Optimisation, obfuscation, missing symbols, compiler transformations and absent server-side components can make exact recovery impossible.

## 5. Sharing a report

Before sharing reports, review paths and usernames, remove secrets and customer information, confirm legal rights, include tool names/versions and the input hash, and keep private samples and decompiler output out of public Git history.
