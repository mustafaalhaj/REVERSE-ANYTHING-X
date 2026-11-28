from __future__ import annotations
import csv, hashlib, json, os, shutil, sqlite3, zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

WORKSPACE_NAME = "WORKSPACE"
SOURCE_EXTS = {".py", ".java", ".kt", ".cs", ".vb", ".fs", ".swift", ".m", ".mm", ".c", ".h", ".cpp", ".hpp", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".css", ".php", ".go", ".rs", ".rb", ".dart"}

def default_workspace() -> Path:
    return Path.cwd().resolve().parent / WORKSPACE_NAME

def init_workspace(path: Path) -> Path:
    path = path.expanduser().resolve()
    for name in ("INPUT", "ANALYSIS", "REBUILT_PROJECT", "TESTS", "LOGS"):
        (path / name).mkdir(parents=True, exist_ok=True)
    note = path / "INPUT" / "README_DROP_FILES_HERE.txt"
    if not note.exists():
        note.write_text("Place copies of software you own or are authorised to inspect here. INPUT is read-only.\n", encoding="utf-8")
    return path

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def classify(path: Path, head: bytes = b"") -> str:
    ext = path.suffix.lower()
    if head.startswith(b"SQLite format 3\x00") or ext in {".sqlite", ".sqlite3", ".db"}: return "SQLite/database candidate"
    if ext in {".apk", ".aab"}: return "Android package"
    if ext == ".ipa": return "iOS package"
    if ext in {".exe", ".dll", ".sys", ".ocx"} or head.startswith(b"MZ"): return "Windows PE candidate"
    if ext in {".app", ".framework", ".dylib"}: return "Apple application/library candidate"
    if ext in {".jar", ".war", ".ear"}: return "Java archive"
    if ext in SOURCE_EXTS or ext in {".map", ".json", ".xml", ".plist", ".gradle", ".toml"}: return "Source/configuration/resource file"
    if ext in {".zip", ".7z", ".rar", ".tar", ".gz", ".tgz"} or head.startswith(b"PK\x03\x04"): return "Archive/container"
    if head.startswith(b"\x7fELF"): return "ELF native binary candidate"
    if head[:4] in {b"\xfe\xed\xfa\xce", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xcf", b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe"}: return "Mach-O/Fat Mach-O native binary candidate"
    return "Other"

def sqlite_schema(path: Path) -> tuple[str, int]:
    uri = path.resolve().as_uri() + "?mode=ro"
    con = sqlite3.connect(uri, uri=True, timeout=5)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA query_only = ON")
        objects = con.execute("SELECT type, name, tbl_name, sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY type, name").fetchall()
        lines = [f"# SQLite schema report — {path.name}", "", "Read-only inspection. Row contents were not exported.", ""]
        for obj in objects:
            lines += [f"## {obj['type']}: `{obj['name']}`", "", "```sql", obj['sql'] or "-- Definition unavailable", "```", ""]
            if obj["type"] == "table":
                safe = obj["name"].replace('"', '""')
                cols = con.execute(f'PRAGMA table_info("{safe}")').fetchall()
                lines.append("Columns:")
                for col in cols:
                    lines.append(f"- `{col['name']}` — {col['type'] or 'unspecified'}; not-null={bool(col['notnull'])}; primary-key={bool(col['pk'])}")
                fks = con.execute(f'PRAGMA foreign_key_list("{safe}")').fetchall()
                for fk in fks: lines.append(f"- Foreign key: {fk['from']} → {fk['table']}.{fk['to']}")
                lines.append("")
        return "\n".join(lines), len(objects)
    finally: con.close()

def zip_listing(path: Path, max_files: int = 200) -> tuple[int, list[str]]:
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        return len(infos), [i.filename for i in infos[:max_files] if not i.is_dir()]

def _files_readonly(root: Path):
    for current, dirs, names in os.walk(root, followlinks=False):
        here = Path(current)
        dirs[:] = [d for d in dirs if not (here / d).is_symlink()]
        for name in sorted(names):
            p = here / name
            if p.is_file() and not p.is_symlink(): yield p

def analyze_workspace(workspace: Path) -> dict[str, Any]:
    workspace = workspace.expanduser().resolve()
    inp, analysis, logs = workspace / "INPUT", workspace / "ANALYSIS", workspace / "LOGS"
    for folder in (inp, analysis, workspace / "REBUILT_PROJECT", workspace / "TESTS", logs): folder.mkdir(parents=True, exist_ok=True)
    records, classes, db_reports, containers, errors = [], {}, [], [], []
    for path in _files_readonly(inp):
        rel = path.relative_to(inp).as_posix()
        try:
            st = path.stat()
            with path.open("rb") as f: head = f.read(32)
            kind = classify(path, head)
            note = ""
            if kind == "SQLite/database candidate" and head.startswith(b"SQLite format 3\x00"):
                try:
                    report, count = sqlite_schema(path)
                    name = f"sqlite_{len(db_reports)+1:03d}_{path.stem}_schema.md"
                    (analysis / name).write_text(report, encoding="utf-8")
                    db_reports.append(name); note = f"Schema objects: {count}; row data not exported"
                except Exception as exc: note = f"SQLite inspection failed: {type(exc).__name__}: {exc}"
            elif zipfile.is_zipfile(path):
                try:
                    count, names = zip_listing(path)
                    name = f"container_{len(containers)+1:03d}_{path.stem}.md"
                    body = [f"# Container listing — {path.name}", "", f"Entries: {count}", "", *[f"- `{n}`" for n in names]]
                    if count > len(names): body += ["", f"Only the first {len(names)} files are shown (limit {len(names)})."]
                    (analysis / name).write_text("\n".join(body), encoding="utf-8")
                    containers.append(name); note = f"ZIP-compatible container; see {name}"
                except Exception as exc: note = f"Archive listing failed: {type(exc).__name__}: {exc}"
            records.append({"relative_path": rel, "size_bytes": st.st_size, "extension": path.suffix.lower(),
                            "classification": kind, "sha256": sha256_file(path),
                            "modified_utc": datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(), "notes": note})
            classes[kind] = classes.get(kind, 0) + 1
        except Exception as exc:
            errors.append(f"{rel}: {type(exc).__name__}: {exc}")
            records.append({"relative_path": rel, "size_bytes": "", "extension": path.suffix.lower(),
                            "classification": "Inspection error", "sha256": "", "modified_utc": "", "notes": str(exc)})
    fields = ["relative_path", "size_bytes", "extension", "classification", "sha256", "modified_utc", "notes"]
    with (analysis / "01_INPUT_INVENTORY.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(records)
    with (logs / "input_hashes.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=["relative_path", "sha256", "size_bytes"]); w.writeheader()
        for r in records: w.writerow({k:r.get(k, "") for k in ("relative_path", "sha256", "size_bytes")})
    total = sum(int(r["size_bytes"]) for r in records if str(r.get("size_bytes", "")).isdigit())
    summary = {"workspace": str(workspace), "file_count": len(records), "total_bytes": total, "classes": classes,
               "database_reports": db_reports, "container_reports": containers, "errors": errors,
               "scope": "Static inventory only. Target executables were not launched."}
    (analysis / "inventory_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    exec_lines = ["# Executive Summary", "", f"- Files inspected: **{len(records)}**", f"- Total size: **{total:,} bytes**", "", "## File classes", ""]
    exec_lines += [f"- {k}: {v}" for k,v in sorted(classes.items())] or ["- No files found in INPUT."]
    exec_lines += ["", "## Safety", "", "- INPUT was treated as read-only.", "- No target executable was launched.", "- Inventory alone does not establish source-code recovery."]
    (analysis / "00_EXECUTIVE_SUMMARY.md").write_text("\n".join(exec_lines), encoding="utf-8")
    fmt = ["# Format and Platform Report", "", *[f"- `{r['relative_path']}` — {r['classification']} ({r['size_bytes']} bytes)" for r in records]]
    if not records: fmt.append("- No input files found.")
    fmt += ["", "File identification is heuristic. Confirm formats with platform-specific tools before deeper analysis."]
    (analysis / "02_FORMAT_AND_PLATFORM_REPORT.md").write_text("\n".join(fmt), encoding="utf-8")
    src_count = sum(1 for r in records if Path(r["relative_path"]).suffix.lower() in SOURCE_EXTS)
    rec = ["# Source Recovery Assessment", "", f"Source-like files found by extension: **{src_count}**.", "", "- Tier A — original source files directly supplied or verified.", "- Tier B — decompiled representations produced by a decompiler.", "- Tier C — behaviour/structure inferred from evidence.", "- Tier D — newly written reconstruction.", "", "The inventory does not decompile files or prove that source has been recovered."]
    (analysis / "03_SOURCE_RECOVERY_REPORT.md").write_text("\n".join(rec), encoding="utf-8")
    if db_reports: (analysis / "04_DATABASE_SCHEMA_REPORT.md").write_text("# SQLite Schema Reports\n\n" + "\n".join(f"- `{x}`" for x in db_reports) + "\n", encoding="utf-8")
    (logs / "analysis_run.json").write_text(json.dumps({"created_utc":datetime.now(timezone.utc).isoformat(), **summary}, indent=2), encoding="utf-8")
    return summary
