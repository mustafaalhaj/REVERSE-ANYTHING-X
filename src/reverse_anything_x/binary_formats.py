from __future__ import annotations

import json
import struct
from pathlib import Path
from typing import Any


class FormatError(ValueError):
    """Raised when a binary header is truncated or structurally invalid."""


def _read(path: Path, limit: int = 64 * 1024 * 1024) -> bytes:
    size = path.stat().st_size
    if size > limit:
        # Metadata is read from the beginning only; large binaries are not loaded wholesale.
        with path.open("rb") as stream:
            return stream.read(limit)
    return path.read_bytes()


def _u16(data: bytes, offset: int, endian: str = "<") -> int:
    if offset < 0 or offset + 2 > len(data):
        raise FormatError("Truncated 16-bit field")
    return struct.unpack_from(endian + "H", data, offset)[0]


def _u32(data: bytes, offset: int, endian: str = "<") -> int:
    if offset < 0 or offset + 4 > len(data):
        raise FormatError("Truncated 32-bit field")
    return struct.unpack_from(endian + "I", data, offset)[0]


def _u64(data: bytes, offset: int, endian: str = "<") -> int:
    if offset < 0 or offset + 8 > len(data):
        raise FormatError("Truncated 64-bit field")
    return struct.unpack_from(endian + "Q", data, offset)[0]


def _ascii(raw: bytes) -> str:
    return raw.split(b"\0", 1)[0].decode("ascii", "replace")


def parse_pe(data: bytes) -> dict[str, Any]:
    if len(data) < 0x40 or data[:2] != b"MZ":
        raise FormatError("Missing DOS MZ header")
    pe = _u32(data, 0x3C)
    if pe + 24 > len(data) or data[pe:pe + 4] != b"PE\0\0":
        raise FormatError("Invalid or truncated PE signature/header")
    machine = _u16(data, pe + 4)
    sections = _u16(data, pe + 6)
    timestamp = _u32(data, pe + 8)
    optional_size = _u16(data, pe + 20)
    characteristics = _u16(data, pe + 22)
    opt = pe + 24
    magic = _u16(data, opt)
    if magic == 0x10B:
        bits, directory_offset = 32, 96
        image_base = _u32(data, opt + 28)
    elif magic == 0x20B:
        bits, directory_offset = 64, 112
        image_base = _u64(data, opt + 24)
    else:
        raise FormatError(f"Unknown PE optional-header magic 0x{magic:04x}")
    if optional_size < directory_offset or opt + optional_size > len(data):
        raise FormatError("Truncated PE optional header")
    section_offset = opt + optional_size
    section_rows = []
    for i in range(min(sections, 4096)):
        off = section_offset + i * 40
        if off + 40 > len(data):
            raise FormatError("Truncated PE section table")
        section_rows.append({
            "name": _ascii(data[off:off + 8]),
            "virtual_size": _u32(data, off + 8),
            "virtual_address": _u32(data, off + 12),
            "raw_size": _u32(data, off + 16),
            "raw_offset": _u32(data, off + 20),
            "characteristics": _u32(data, off + 36),
        })
    return {
        "format": "PE", "architecture": {0x14C: "x86", 0x8664: "x86_64", 0x1C0: "ARM", 0xAA64: "ARM64"}.get(machine, f"unknown-0x{machine:04x}"),
        "bits": bits, "timestamp_unix": timestamp, "image_base": image_base,
        "characteristics": characteristics, "section_count": sections, "sections": section_rows,
        "managed_cli_header_present": _pe_cli_directory_present(data, opt, magic, optional_size),
    }


def _pe_cli_directory_present(data: bytes, opt: int, magic: int, optional_size: int) -> bool:
    if magic == 0x10B:
        count_offset, directory_offset = 92, 96
    elif magic == 0x20B:
        count_offset, directory_offset = 108, 112
    else:
        return False
    if optional_size < directory_offset + 15 * 8 or opt + optional_size > len(data):
        return False
    try:
        count = _u32(data, opt + count_offset)
        entry = opt + directory_offset + 14 * 8
        return count > 14 and _u32(data, entry) != 0 and _u32(data, entry + 4) != 0
    except FormatError:
        return False

def parse_elf(data: bytes) -> dict[str, Any]:
    if len(data) < 16 or data[:4] != b"\x7fELF":
        raise FormatError("Missing ELF magic")
    elf_class, encoding = data[4], data[5]
    if elf_class not in (1, 2) or encoding not in (1, 2):
        raise FormatError("Unsupported ELF class or byte order")
    endian = "<" if encoding == 1 else ">"
    if len(data) < (52 if elf_class == 1 else 64):
        raise FormatError("Truncated ELF header")
    machine = _u16(data, 18, endian)
    if elf_class == 1:
        entry, phoff, shoff = _u32(data, 24, endian), _u32(data, 28, endian), _u32(data, 32, endian)
        phentsize, phnum, shentsize, shnum = (_u16(data, 42, endian), _u16(data, 44, endian),
                                               _u16(data, 46, endian), _u16(data, 48, endian))
    else:
        entry, phoff, shoff = _u64(data, 24, endian), _u64(data, 32, endian), _u64(data, 40, endian)
        phentsize, phnum, shentsize, shnum = (_u16(data, 54, endian), _u16(data, 56, endian),
                                               _u16(data, 58, endian), _u16(data, 60, endian))
    return {
        "format": "ELF", "class_bits": 32 if elf_class == 1 else 64,
        "endianness": "little" if encoding == 1 else "big",
        "type": _u16(data, 16, endian),
        "architecture": {3: "x86", 8: "MIPS", 20: "PowerPC", 21: "PowerPC64", 40: "ARM", 62: "x86_64", 183: "AArch64", 243: "RISC-V"}.get(machine, f"unknown-{machine}"),
        "entry_point": entry, "program_header_offset": phoff, "program_header_count": phnum,
        "program_header_entry_size": phentsize, "section_header_offset": shoff,
        "section_header_count": shnum, "section_header_entry_size": shentsize,
    }


_MACHO = {
    b"\xce\xfa\xed\xfe": ("<", 32), b"\xfe\xed\xfa\xce": (">", 32),
    b"\xcf\xfa\xed\xfe": ("<", 64), b"\xfe\xed\xfa\xcf": (">", 64),
}


def parse_macho(data: bytes) -> dict[str, Any]:
    if len(data) < 4:
        raise FormatError("Truncated Mach-O magic")
    magic = data[:4]
    if magic == b"\xca\xfe\xba\xbe" or magic == b"\xbe\xba\xfe\xca":
        endian = ">" if magic == b"\xca\xfe\xba\xbe" else "<"
        if len(data) < 8:
            raise FormatError("Truncated universal Mach-O header")
        count = _u32(data, 4, endian)
        if count > 128 or 8 + count * 20 > len(data):
            raise FormatError("Invalid/truncated universal Mach-O architecture table")
        arches = []
        for i in range(count):
            off = 8 + i * 20
            cpu = _u32(data, off, endian)
            arches.append({"cpu_type": cpu, "architecture": _macho_cpu(cpu),
                           "offset": _u32(data, off + 8, endian), "size": _u32(data, off + 12, endian)})
        return {"format": "Mach-O Universal", "architecture_count": count, "architectures": arches}
    if magic not in _MACHO:
        raise FormatError("Unknown Mach-O magic")
    endian, bits = _MACHO[magic]
    header_size = 28 if bits == 32 else 32
    if len(data) < header_size:
        raise FormatError("Truncated Mach-O header")
    cpu = _u32(data, 4, endian)
    filetype = _u32(data, 12, endian)
    ncmds = _u32(data, 16, endian)
    sizeofcmds = _u32(data, 20, endian)
    if ncmds > 100000 or header_size + sizeofcmds > len(data):
        raise FormatError("Invalid or truncated Mach-O load commands")
    return {"format": "Mach-O", "bits": bits, "endianness": "little" if endian == "<" else "big",
            "architecture": _macho_cpu(cpu), "file_type": filetype,
            "load_command_count": ncmds, "load_commands_bytes": sizeofcmds}


def _macho_cpu(cpu: int) -> str:
    return {7: "x86", 0x01000007: "x86_64", 12: "ARM", 0x0100000C: "ARM64"}.get(cpu, f"unknown-0x{cpu:08x}")


def inspect_binary(path: Path) -> dict[str, Any]:
    path = path.expanduser().resolve()
    data = _read(path)
    if data.startswith(b"MZ"):
        result = parse_pe(data)
    elif data.startswith(b"\x7fELF"):
        result = parse_elf(data)
    elif data[:4] in _MACHO or data[:4] in {b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca"}:
        result = parse_macho(data)
    else:
        raise FormatError("Unsupported or unrecognised binary format")
    result["file_name"] = path.name
    result["size_bytes"] = path.stat().st_size
    return result


def write_binary_report(path: Path, output: Path) -> dict[str, Any]:
    result = inspect_binary(path)
    output.mkdir(parents=True, exist_ok=True)
    (output / "binary_metadata.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    lines = ["# Binary Metadata Report", "", f"- File: `{result['file_name']}`",
             f"- Format: **{result['format']}**", f"- Size: {result['size_bytes']:,} bytes"]
    for key, value in result.items():
        if key not in {"file_name", "format", "size_bytes", "sections", "architectures"}:
            lines.append(f"- {key.replace('_', ' ').title()}: `{value}`")
    for group in ("sections", "architectures"):
        if group in result:
            lines += ["", f"## {group.title()}", ""]
            lines.extend(f"- `{item}`" for item in result[group])
    (output / "BINARY_METADATA.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result
