import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reverse_anything_x.adapters import ToolResult, run_deep_analysis


class DeepAnalysisPipelineTests(unittest.TestCase):
    def make_workspace(self, root, filename, data):
        workspace = Path(root) / "WORKSPACE"
        input_dir = workspace / "INPUT"
        input_dir.mkdir(parents=True)
        target = input_dir / filename
        target.write_bytes(data)
        return workspace, target

    def test_analysis_stages_copy_and_preserves_original_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            elf = bytearray(64)
            elf[:7] = b"\x7fELF\x02\x01\x01"
            elf[16:18] = (2).to_bytes(2, "little")
            elf[18:20] = (62).to_bytes(2, "little")
            elf[54:56] = (56).to_bytes(2, "little")
            workspace, target = self.make_workspace(tmp, "sample.elf", bytes(elf))
            original = target.read_bytes()
            def fake_run(tool, executable, args, output_dir, timeout):
                return ToolResult(tool, "success", [executable, *args], str(output_dir), 0, 0.01)
            with patch("reverse_anything_x.adapters.discover_tool", side_effect=lambda name: f"/fake/{name}"), patch(
                "reverse_anything_x.adapters._run", side_effect=fake_run
            ):
                report = run_deep_analysis(target, workspace, timeout=30)
            self.assertEqual(target.read_bytes(), original)
            staged = Path(report["staged_target"])
            self.assertTrue(staged.is_file())
            self.assertEqual(staged.read_bytes(), original)
            self.assertTrue(report["safety"]["tools_processed_staged_copy"])
            self.assertTrue(report["safety"]["input_unchanged"])
            self.assertFalse(report["safety"]["input_modified"])
            self.assertFalse(report["safety"]["cli_network_access"])
            self.assertEqual(report["safety"]["rea_provider_network_access"], "not-invoked")
            self.assertEqual([x["status"] for x in report["results"]], ["success", "success"])
            self.assertEqual(report["evidence_index"]["node_count"], 0)
            self.assertTrue((Path(report["analysis_root"]) / "evidence_index.json").is_file())
            self.assertTrue((Path(report["analysis_root"]) / "EVIDENCE_INDEX.md").is_file())
            self.assertTrue((Path(report["analysis_root"]) / "analysis_manifest.json").is_file())
            self.assertTrue((Path(report["analysis_root"]) / "DEEP_ANALYSIS_REPORT.md").is_file())

    def test_asar_uses_optional_rea_cli_and_writes_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace, target = self.make_workspace(tmp, "application.asar", b"ASAR")
            def fake_run(tool, executable, args, output_dir, timeout):
                return ToolResult(tool, "success", [executable, *args], str(output_dir), 0, 0.01)
            with patch("reverse_anything_x.adapters.discover_tool", return_value="/fake/rea"), patch(
                "reverse_anything_x.adapters._run", side_effect=fake_run
            ):
                report = run_deep_analysis(target, workspace, timeout=30)
            self.assertEqual(report["target_type"], "web-source")
            self.assertEqual(report["results"][0]["tool"], "rea")
            self.assertIn("analyze-javascript-application", report["results"][0]["command"])
            self.assertTrue((Path(report["analysis_root"]) / "REA_HANDOFF.md").is_file())
            self.assertEqual(report["safety"]["rea_provider_network_access"], "possible")

    def test_rea_function_option_is_rejected_for_non_native_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace, target = self.make_workspace(tmp, "sample.apk", b"APK")
            with patch("reverse_anything_x.adapters._run") as runner:
                with self.assertRaises(ValueError):
                    run_deep_analysis(target, workspace, rea_function="main")
                runner.assert_not_called()

    def test_missing_android_tools_are_reported_without_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace, target = self.make_workspace(tmp, "sample.apk", b"PK\x03\x04" + b"data")
            with patch("reverse_anything_x.adapters.discover_tool", return_value=None):
                report = run_deep_analysis(target, workspace)
            self.assertEqual(report["target_type"], "android")
            self.assertEqual([x["status"] for x in report["results"]], ["not-found", "not-found"])
            self.assertTrue(target.exists())

    def test_aab_is_detected_but_not_misreported_as_analysed(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace, target = self.make_workspace(tmp, "bundle.aab", b"PK\x03\x04")
            report = run_deep_analysis(target, workspace)
            self.assertEqual(report["target_type"], "android-bundle")
            self.assertEqual(report["results"][0]["status"], "not-implemented")

    def test_timeout_must_be_positive(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace, target = self.make_workspace(tmp, "sample.apk", b"not important")
            with self.assertRaises(ValueError):
                run_deep_analysis(target, workspace, timeout=0)

    def test_symbolic_link_target_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace, target = self.make_workspace(tmp, "sample.apk", b"APK")
            outside = Path(tmp) / "outside.apk"
            outside.write_bytes(b"APK")
            link = workspace / "INPUT" / "linked.apk"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("Symbolic links are unavailable on this runner")
            with self.assertRaises(ValueError):
                run_deep_analysis(link, workspace)

    def test_target_outside_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "WORKSPACE"
            (workspace / "INPUT").mkdir(parents=True)
            external = Path(tmp) / "outside.apk"
            external.write_bytes(b"APK")
            with self.assertRaises(ValueError):
                run_deep_analysis(external, workspace)


if __name__ == "__main__":
    unittest.main()
