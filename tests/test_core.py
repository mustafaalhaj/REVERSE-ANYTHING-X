import sqlite3, tempfile, unittest, zipfile
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from reverse_anything_x.core import classify, init_workspace, analyze_workspace

class CoreTests(unittest.TestCase):
    def test_android_classification(self):
        self.assertEqual(classify(Path("sample.apk"), b"PK\x03\x04"), "Android package")
    def test_pe_signature_classification(self):
        self.assertEqual(classify(Path("odd.bin"), b"MZ\x00\x00"), "Windows PE candidate")
    def test_workspace_init(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = init_workspace(Path(tmp) / "WORKSPACE")
            for name in ("INPUT", "ANALYSIS", "REBUILT_PROJECT", "TESTS", "LOGS"):
                self.assertTrue((ws / name).is_dir())
    def test_inventory_and_sqlite_schema_do_not_dump_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = init_workspace(Path(tmp) / "WORKSPACE")
            db = ws / "INPUT" / "sample.sqlite"
            conn = sqlite3.connect(db)
            conn.execute("CREATE TABLE people (id INTEGER PRIMARY KEY, name TEXT)")
            conn.execute("INSERT INTO people(name) VALUES ('private-row-value')")
            conn.commit(); conn.close()
            report = analyze_workspace(ws)
            self.assertEqual(report["file_count"], 2)  # database + generated INPUT note
            md = next((ws / "ANALYSIS").glob("sqlite_*_schema.md")).read_text(encoding="utf-8")
            self.assertIn("people", md)
            self.assertNotIn("private-row-value", md)
    def test_zip_is_listed_not_extracted(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = init_workspace(Path(tmp) / "WORKSPACE")
            archive = ws / "INPUT" / "sample.apk"
            with zipfile.ZipFile(archive, "w") as z: z.writestr("AndroidManifest.xml", "placeholder")
            analyze_workspace(ws)
            self.assertTrue(list((ws / "ANALYSIS").glob("container_*.md")))
            self.assertTrue((ws / "INPUT" / "sample.apk").exists())
            self.assertFalse((ws / "INPUT" / "AndroidManifest.xml").exists())

if __name__ == "__main__": unittest.main()
