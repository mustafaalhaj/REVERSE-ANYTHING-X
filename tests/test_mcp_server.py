from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

try:
    from reverse_anything_x import mcp_server
except ImportError:
    mcp_server = None


@unittest.skipIf(mcp_server is None, "optional MCP dependency is not installed")
class MCPServerTests(unittest.TestCase):
    def test_status_reports_engine_and_capability_contract(self):
        with patch.object(mcp_server, "discover_tool", return_value=None):
            status = mcp_server.rax_status()
        self.assertEqual(status["name"], "REVERSE ANYTHING X")
        self.assertIn("approval_gated_static_analysis", status["capabilities"])
        self.assertIn("ghidra", status["engines"])

    def test_init_and_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp) / "WORKSPACE"
            created = mcp_server.rax_init_workspace(str(workspace))
            self.assertTrue((workspace / "INPUT").is_dir())
            self.assertEqual(created["workspace"], str(workspace.resolve()))
            (workspace / "INPUT" / "sample.txt").write_text("hello", encoding="utf-8")
            summary = mcp_server.rax_inventory(str(workspace))
            self.assertEqual(summary["file_count"], 2)  # includes the workspace guidance note

    def test_deep_analysis_requires_explicit_approval(self):
        with self.assertRaisesRegex(ValueError, "approved=true"):
            mcp_server.rax_analyze_file("sample.exe", approved=False)

    def test_target_path_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            (workspace / "INPUT").mkdir()
            outside = workspace / "outside.exe"
            outside.write_bytes(b"MZ")
            with self.assertRaisesRegex(ValueError, "inside WORKSPACE/INPUT"):
                mcp_server._target_in_input(workspace, "../outside.exe")

    def test_report_reader_is_confined_to_analysis(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Path(temp)
            (workspace / "ANALYSIS").mkdir()
            (workspace / "ANALYSIS" / "report.md").write_text("# report", encoding="utf-8")
            result = mcp_server.rax_read_report("report.md", str(workspace))
            self.assertEqual(result["content"], "# report")
            with self.assertRaisesRegex(ValueError, "only be read"):
                mcp_server.rax_read_report("../outside.md", str(workspace))


if __name__ == "__main__":
    unittest.main()
