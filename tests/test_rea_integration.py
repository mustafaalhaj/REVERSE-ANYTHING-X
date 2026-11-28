import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reverse_anything_x.adapters import ToolResult, detect_target, run_deep_analysis


class REAIntegrationTests(unittest.TestCase):
    def workspace_with(self, root, filename, data):
        workspace = Path(root) / "WORKSPACE"
        input_dir = workspace / "INPUT"
        input_dir.mkdir(parents=True)
        target = input_dir / filename
        target.write_bytes(data)
        return workspace, target

    def fake_run(self, tool, executable, args, output_dir, timeout):
        return ToolResult(tool, "success", [executable, *args], str(output_dir), 0, 0.01)

    def test_detects_electron_asar_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "app.asar"
            target.write_bytes(b"asar sample")
            self.assertEqual(detect_target(target), "web-source")

    def test_asar_uses_optional_rea_cli_and_writes_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace, target = self.workspace_with(tmp, "app.asar", b"asar sample")
            with patch("reverse_anything_x.adapters.discover_tool", return_value="/fake/rea"), patch(
                "reverse_anything_x.adapters._run", side_effect=self.fake_run
            ) as runner:
                report = run_deep_analysis(target, workspace)
            self.assertIn("rea", report["selected_adapters"])
            self.assertTrue((Path(report["analysis_root"]) / "REA_HANDOFF.md").is_file())
            self.assertTrue(any(call.args[0] == "rea" for call in runner.call_args_list))

    def test_native_function_request_invokes_configured_rea_provider(self):
        with tempfile.TemporaryDirectory() as tmp:
            elf = bytearray(64)
            elf[:7] = b"\x7fELF\x02\x01\x01"
            elf[16:18] = (2).to_bytes(2, "little")
            elf[18:20] = (62).to_bytes(2, "little")
            elf[24:32] = (0x401000).to_bytes(8, "little")
            elf[32:40] = (64).to_bytes(8, "little")
            elf[54:56] = (56).to_bytes(2, "little")
            elf[56:58] = (2).to_bytes(2, "little")
            elf[58:60] = (64).to_bytes(2, "little")
            workspace, target = self.workspace_with(tmp, "sample.elf", bytes(elf))
            with patch("reverse_anything_x.adapters.discover_tool", side_effect=lambda name: f"/fake/{name}"), patch(
                "reverse_anything_x.adapters._run", side_effect=self.fake_run
            ) as runner, patch("reverse_anything_x.adapters._run_ghidra", side_effect=lambda executable, staged, root, safe_stem, timeout: ToolResult("ghidra", "success", [], str(root), 0, 0.01)), patch(
                "reverse_anything_x.adapters._run_radare2", side_effect=lambda executable, staged, root, timeout: ToolResult("radare2", "success", [], str(root), 0, 0.01)
            ):
                report = run_deep_analysis(target, workspace, rea_function="main", rea_provider="ghidra")
            self.assertIn("rea", report["selected_adapters"])
            rea_calls = [call for call in runner.call_args_list if call.args[0] == "rea"]
            self.assertEqual(len(rea_calls), 1)
            self.assertIn("main", rea_calls[0].args[2])
            self.assertIn("--provider", rea_calls[0].args[2])

    def test_rea_function_is_restricted_to_native_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace, target = self.workspace_with(tmp, "sample.apk", b"APK")
            with self.assertRaises(ValueError):
                run_deep_analysis(target, workspace, rea_function="main")


if __name__ == "__main__":
    unittest.main()
