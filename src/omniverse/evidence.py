from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any

MAX_RECORDS = 200_000
MAX_JSON_BYTES = 64 * 1024 * 1024


def _node(kind: str, name: str, address: str, source: str, source_file: str, details: dict[str, Any] | None = None) -> dict[str, Any]:
    identity = "|".join((kind, source, address, name)).encode("utf-8", "replace")
    return {
        "id": hashlib.sha256(identity).hexdigest()[:20],
        "type": kind,
        "name": name or "(unnamed)",
        "address": address or None,
        "source_engine": source,
        "source_file": source_file,
        "confidence": "tool-derived",
        "details": details or {},
    }


def _read_csv(path: Path, kind: str, source: str) -> list[dict[str, Any]]:
    nodes = []
    if not path.is_file() or path.stat().st_size > MAX_JSON_BYTES:
        return nodes
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        for index, row in enumerate(csv.DictReader(stream)):
            if index >= MAX_RECORDS:
                break
            if kind == "function":
                name, address = row.get("name", ""), row.get("address", "")
                details = {key: row.get(key) for key in ("body_bytes", "is_thunk", "is_external")}
            elif kind == "symbol":
                name, address = row.get("name", ""), row.get("address", "")
                details = {key: row.get(key) for key in ("type", "source")}
            else:
                name, address = row.get("value", ""), row.get("address", "")
                details = {}
            nodes.append(_node(kind, name, address, source, path.name, details))
    return nodes


def _read_radare(path: Path) -> list[dict[str, Any]]:
    if not path.is_file() or path.stat().st_size > MAX_JSON_BYTES:
        return []
    try:
        values = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        return []
    if not isinstance(values, list):
        values = [values]
    nodes = []
    for value in values:
        if isinstance(value, dict):
            # radare2 ij output provides binary metadata; aflj output provides function records.
            bin_info = value.get("bin")
            if isinstance(bin_info, dict):
                name = str(bin_info.get("file") or bin_info.get("arch") or "binary")
                nodes.append(_node("binary-info", name, "", "radare2", path.name, {
                    key: bin_info.get(key) for key in ("arch", "bits", "baddr", "endian", "machine", "os")
                    if key in bin_info
                }))
        elif isinstance(value, list):
            for item in value[:MAX_RECORDS - len(nodes)]:
                if isinstance(item, dict):
                    name = str(item.get("name") or item.get("demname") or "")
                    offset = item.get("offset", item.get("addr", ""))
                    address = hex(offset) if isinstance(offset, int) else str(offset)
                    details = {key: item.get(key) for key in ("size", "nbbs", "nargs", "type") if key in item}
                    nodes.append(_node("function", name, address, "radare2", path.name, details))
        if len(nodes) >= MAX_RECORDS:
            break
    return nodes[:MAX_RECORDS]


def build_evidence_index(analysis_root: Path) -> dict[str, Any]:
    """Merge exported engine facts into a provenance-labelled, deduplicated evidence index."""
    analysis_root = analysis_root.expanduser().resolve()
    export_dir = analysis_root / "ghidra-evidence"
    nodes = []
    nodes.extend(_read_csv(export_dir / "functions.csv", "function", "ghidra"))
    nodes.extend(_read_csv(export_dir / "symbols.csv", "symbol", "ghidra"))
    nodes.extend(_read_csv(export_dir / "strings.csv", "string", "ghidra"))
    nodes.extend(_read_radare(analysis_root / "radare2" / "radare2_evidence.json"))

    unique: dict[str, dict[str, Any]] = {}
    for item in nodes:
        unique.setdefault(item["id"], item)
    ordered = sorted(unique.values(), key=lambda item: (item["type"], item["source_engine"], item["address"] or "", item["name"]))
    summary: dict[str, int] = {}
    for item in ordered:
        key = f"{item['source_engine']}:{item['type']}"
        summary[key] = summary.get(key, 0) + 1
    result = {
        "schema_version": 1,
        "analysis_root": str(analysis_root),
        "node_count": len(ordered),
        "edge_count": 0,
        "summary": summary,
        "nodes": ordered,
        "edges": [],
        "limitations": [
            "Evidence records are tool-derived and require analyst validation.",
            "No cross-reference edges are inferred in this release.",
            "A missing record may mean the selected engine did not export it.",
        ],
    }
    (analysis_root / "evidence_index.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = ["# Unified Evidence Index", "", f"- Evidence nodes: **{len(ordered)}**", "- Cross-reference edges: **0 (not yet implemented)**", "", "## Evidence by engine and type", ""]
    lines.extend(f"- {key}: {count}" for key, count in sorted(summary.items()))
    if not summary:
        lines.append("- No structured engine exports were found. Review engine logs and installed tool availability.")
    lines += ["", "## Interpretation", "",
              "- Each node records its source engine and is labelled tool-derived.",
              "- This index currently normalises exported facts; it does not yet link call graphs or cross-references.",
              "- Validate findings in the original Ghidra/radare2 outputs before relying on them."]
    (analysis_root / "EVIDENCE_INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result
