import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from reverse_anything_x.adapters import _command_for_batch, detect_target, is_managed_dotnet_pe


class AdapterDetectionTests(unittest.TestCase):
    def test_detects_elf_by_magic_without_extension(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "unknown.bin"
            target.write_bytes(b"\x7fELF" + b"\x00" * 64)
            self.assertEqual(detect_target(target), "native-elf")

    def test_detects_macho_by_magic(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "unknown.bin"
            target.write_bytes(b"\xfe\xed\xfa\xcf" + b"\x00" * 64)
            self.assertEqual(detect_target(target), "native-macho")

    def test_detects_android_by_extension(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "sample.apk"
            target.write_bytes(b"not-executed")
            self.assertEqual(detect_target(target), "android")

    def test_detects_aab_but_marks_it_as_android_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "sample.aab"
            target.write_bytes(b"not-executed")
            self.assertEqual(detect_target(target), "android-bundle")

    def test_windows_batch_wrapper_rejects_cmd_metacharacters(self):
        with patch("reverse_anything_x.adapters.os.name", "nt"):
            with self.assertRaises(ValueError):
                _command_for_batch("jadx.bat", ["sample&evil.apk"])
            command = _command_for_batch(r"C:\Program Files (x86)\tool.bat", ["sample.apk"])
            self.assertEqual(command[1:4], ["/d", "/v:off", "/c"])

    def test_rejects_non_pe_as_managed(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "sample.exe"
            target.write_bytes(b"not a PE file")
            self.assertFalse(is_managed_dotnet_pe(target))


if __name__ == "__main__":
    unittest.main()
