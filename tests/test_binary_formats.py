import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from reverse_anything_x.adapters import is_managed_dotnet_pe
from reverse_anything_x.binary_formats import FormatError, inspect_binary, parse_elf, parse_macho, parse_pe, write_binary_report


def make_pe():
    data = bytearray(0x200)
    data[:2] = b"MZ"
    data[0x3C:0x40] = (0x80).to_bytes(4, "little")
    data[0x80:0x84] = b"PE\0\0"
    coff = 0x84
    data[coff:coff + 2] = (0x8664).to_bytes(2, "little")
    data[coff + 2:coff + 4] = (1).to_bytes(2, "little")
    data[coff + 16:coff + 18] = (0xF0).to_bytes(2, "little")
    opt = coff + 20
    data[opt:opt + 2] = (0x20B).to_bytes(2, "little")
    data[opt + 24:opt + 32] = (0x140000000).to_bytes(8, "little")
    section = opt + 0xF0
    data[section:section + 8] = b".text\0\0\0"
    data[section + 8:section + 12] = (0x100).to_bytes(4, "little")
    data[section + 12:section + 16] = (0x1000).to_bytes(4, "little")
    data[section + 16:section + 20] = (0x200).to_bytes(4, "little")
    return bytes(data)


def make_elf():
    data = bytearray(64)
    data[:4] = b"\x7fELF"
    data[4:7] = bytes([2, 1, 1])
    data[16:18] = (2).to_bytes(2, "little")
    data[18:20] = (62).to_bytes(2, "little")
    data[24:32] = (0x401000).to_bytes(8, "little")
    data[32:40] = (64).to_bytes(8, "little")
    data[54:56] = (56).to_bytes(2, "little")
    data[56:58] = (2).to_bytes(2, "little")
    data[58:60] = (64).to_bytes(2, "little")
    return bytes(data)


def make_macho():
    data = bytearray(32)
    data[:4] = b"\xcf\xfa\xed\xfe"
    data[4:8] = (0x01000007).to_bytes(4, "little")
    data[12:16] = (2).to_bytes(4, "little")
    data[16:20] = (0).to_bytes(4, "little")
    data[20:24] = (0).to_bytes(4, "little")
    return bytes(data)


class BinaryFormatTests(unittest.TestCase):
    def test_pe_sections_arch_and_image_base(self):
        result = parse_pe(make_pe())
        self.assertEqual(result["format"], "PE")
        self.assertEqual(result["architecture"], "x86_64")
        self.assertEqual(result["bits"], 64)
        self.assertEqual(result["image_base"], 0x140000000)
        self.assertEqual(result["sections"][0]["name"], ".text")

    def test_managed_pe_cli_directory_detection(self):
        data = bytearray(make_pe())
        optional = 0x80 + 24
        data[optional + 108:optional + 112] = (16).to_bytes(4, "little")
        cli = optional + 112 + 14 * 8
        data[cli:cli + 4] = (0x2000).to_bytes(4, "little")
        data[cli + 4:cli + 8] = (72).to_bytes(4, "little")
        self.assertTrue(parse_pe(bytes(data))["managed_cli_header_present"])
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "managed.dll"
            target.write_bytes(data)
            self.assertTrue(is_managed_dotnet_pe(target))

    def test_elf_header(self):
        result = parse_elf(make_elf())
        self.assertEqual(result["architecture"], "x86_64")
        self.assertEqual(result["class_bits"], 64)
        self.assertEqual(result["entry_point"], 0x401000)

    def test_macho_header(self):
        result = parse_macho(make_macho())
        self.assertEqual(result["architecture"], "x86_64")
        self.assertEqual(result["bits"], 64)

    def test_universal_macho(self):
        data = bytearray(28)
        data[:4] = b"\xca\xfe\xba\xbe"
        data[4:8] = (1).to_bytes(4, "big")
        data[8:12] = (0x0100000C).to_bytes(4, "big")
        data[16:20] = (0x1000).to_bytes(4, "big")
        data[20:24] = (0x2000).to_bytes(4, "big")
        result = parse_macho(bytes(data))
        self.assertEqual(result["architectures"][0]["architecture"], "ARM64")

    def test_rejects_truncated_headers(self):
        for parser, sample in ((parse_pe, b"MZ"), (parse_elf, b"\x7fELF"), (parse_macho, b"\xfe\xed\xfa\xcf")):
            with self.subTest(parser=parser.__name__), self.assertRaises(FormatError):
                parser(sample)

    def test_writes_json_and_markdown_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "binary.bin"
            target.write_bytes(make_elf())
            result = write_binary_report(target, root / "out")
            self.assertEqual(result["format"], "ELF")
            self.assertTrue((root / "out" / "binary_metadata.json").is_file())
            self.assertTrue((root / "out" / "BINARY_METADATA.md").is_file())

    def test_inspection_rejects_unknown_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "unknown.bin"
            target.write_bytes(b"not a binary")
            with self.assertRaises(FormatError):
                inspect_binary(target)


if __name__ == "__main__":
    unittest.main()
