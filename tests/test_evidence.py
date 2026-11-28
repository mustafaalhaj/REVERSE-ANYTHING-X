import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from omniverse.evidence import build_evidence_index


class EvidenceIndexTests(unittest.TestCase):
    def test_merges_ghidra_csv_and_radare2_json_with_provenance(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ghidra = root / "ghidra-evidence"
            radare = root / "radare2"
            ghidra.mkdir()
            radare.mkdir()
            (ghidra / "functions.csv").write_text(
                'name,address,body_bytes,is_thunk,is_external\nmain,0x401000,32,false,false\n',
                encoding="utf-8",
            )
            (ghidra / "symbols.csv").write_text(
                'name,address,type,source\nentry,0x401000,Function,ANALYSIS\n',
                encoding="utf-8",
            )
            (ghidra / "strings.csv").write_text(
                'address,value\n0x402000,hello world\n',
                encoding="utf-8",
            )
            (radare / "radare2_evidence.json").write_text(json.dumps([
                {"bin": {"arch": "x86", "bits": 64, "os": "linux"}},
                [{"name": "sym.main", "offset": 0x401000, "size": 32}],
            ]), encoding="utf-8")

            result = build_evidence_index(root)
            self.assertEqual(result["node_count"], 5)
            self.assertEqual(result["edge_count"], 0)
            self.assertTrue(any(x["source_engine"] == "ghidra" and x["type"] == "string" for x in result["nodes"]))
            self.assertTrue(any(x["source_engine"] == "radare2" and x["type"] == "function" for x in result["nodes"]))
            self.assertTrue((root / "evidence_index.json").is_file())
            self.assertTrue((root / "EVIDENCE_INDEX.md").is_file())

    def test_empty_analysis_still_writes_explained_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = build_evidence_index(Path(tmp))
            self.assertEqual(result["node_count"], 0)
            self.assertIn("No cross-reference edges", result["limitations"][1])


if __name__ == "__main__":
    unittest.main()
