#!/usr/bin/env python3
"""Read-only Samsung PIT parser for a raw .pit or a Download.7z firmware bundle.

For a Download.7z input, 7z is used only to read the archive and extract the
GTA7LITE_EUR_OPEN.pit member from its CSC TAR.MD5 file. No archive is modified.
The program never communicates with a device or writes a partition.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import struct
import subprocess
import sys
import tarfile
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import BinaryIO

PIT_MAGIC = 0x12349876
PIT_HEADER_SIZE = 28
PIT_ENTRY_SIZE = 132
PIT_NAMES = {"GTA7LITE_EUR_OPEN.PIT", "GTA7LITE_CHN_OPEN.PIT"}


@dataclass(frozen=True)
class PitEntry:
    binary_type: int
    device_type: int
    identifier: int
    attributes: int
    update_attributes: int
    block_size_or_start: int
    block_count: int
    file_offset: int
    file_size: int
    partition_name: str
    flash_filename: str
    fota_filename: str


@dataclass(frozen=True)
class ParsedPit:
    entry_count: int
    layout: str
    entries: tuple[PitEntry, ...]
    trailing_bytes: int


def _decode_fixed_string(raw: bytes) -> str:
    return raw.split(b"\x00", 1)[0].decode("ascii", errors="replace").strip()


def parse_pit(data: bytes) -> ParsedPit:
    """Parse PIT structure only; do not infer offsets, units, or capacities."""
    if len(data) < PIT_HEADER_SIZE:
        raise ValueError(f"PIT is too short: {len(data)} bytes")
    magic, count = struct.unpack_from("<II", data, 0)
    if magic != PIT_MAGIC:
        raise ValueError(f"Invalid PIT magic 0x{magic:08x}; expected 0x{PIT_MAGIC:08x}")
    if count <= 0 or count > 4096:
        raise ValueError(f"Implausible PIT entry count: {count}")
    expected_end = PIT_HEADER_SIZE + count * PIT_ENTRY_SIZE
    if len(data) < expected_end:
        raise ValueError(f"Truncated PIT: header declares {count} entries ({expected_end} bytes required), file has {len(data)} bytes")
    entries: list[PitEntry] = []
    for index in range(count):
        off = PIT_HEADER_SIZE + index * PIT_ENTRY_SIZE
        values = struct.unpack_from("<9I", data, off)
        entries.append(PitEntry(
            binary_type=values[0], device_type=values[1], identifier=values[2],
            attributes=values[3], update_attributes=values[4],
            block_size_or_start=values[5], block_count=values[6],
            file_offset=values[7], file_size=values[8],
            partition_name=_decode_fixed_string(data[off + 36:off + 68]),
            flash_filename=_decode_fixed_string(data[off + 68:off + 100]),
            fota_filename=_decode_fixed_string(data[off + 100:off + 132]),
        ))
    return ParsedPit(count, "raw", tuple(entries), len(data) - expected_end)


def _run_7z(args: list[str], *, capture_bytes: bool = False):
    exe = shutil.which("7z") or shutil.which("7zz")
    if not exe:
        raise RuntimeError(
            "7z/7zz is required to inspect Download.7z; "
            "pass the extracted .pit file directly instead"
        )
    return subprocess.run(
        [exe, *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=not capture_bytes,
    )


def _verify_and_strip_tar_md5(data: bytes) -> bytes:
    """Verify Samsung's appended MD5 footer and return the TAR payload."""
    if len(data) < 34:
        raise RuntimeError("CSC TAR.MD5 is too small to contain an MD5 footer")

    tail = data[-512:]
    last_null = tail.rfind(b"\x00")
    if last_null < 0:
        raise RuntimeError("Could not find TAR/MD5 footer separator")

    footer_bytes = tail[last_null + 1:]
    try:
        footer_text = footer_bytes.decode("ascii")
    except UnicodeDecodeError as exc:
        raise RuntimeError("CSC TAR.MD5 footer is not ASCII") from exc

    footer_line = footer_text.splitlines()[-1] if footer_text.splitlines() else ""
    if len(footer_line) < 32:
        raise RuntimeError("Could not find a valid MD5 checksum at end of CSC TAR.MD5")
    expected_hex = footer_line[:32]
    if not re.fullmatch(r"[0-9a-fA-F]{32}", expected_hex):
        raise RuntimeError("CSC TAR.MD5 footer is not a 32-character hexadecimal digest")

    # Samsung's footer is preceded by one line-feed; the checksum covers
    # the complete TAR payload, including its terminating zero blocks.
    payload_size = len(data) - len(footer_line) - 1
    if payload_size <= 0 or payload_size > len(data):
        raise RuntimeError("Invalid CSC TAR.MD5 payload/footer boundary")
    payload = data[:payload_size]
    actual_hex = hashlib.md5(payload).hexdigest()
    if actual_hex.lower() != expected_hex.lower():
        raise RuntimeError(
            f"CSC TAR.MD5 checksum mismatch: expected {expected_hex.lower()}, "
            f"calculated {actual_hex}"
        )
    return payload


def extract_pit_from_download_7z(path: Path) -> tuple[bytes, str]:
    listing = _run_7z(["l", "-slt", str(path)])
    member_paths = []
    for line in listing.stdout.splitlines():
        if line.startswith("Path = "):
            member_paths.append(line[len("Path = ") :].strip())

    # If PIT was separately stored at the 7z root, extract it directly.
    direct_pit = [p for p in member_paths if Path(p).parent == Path(".") and Path(p).name.upper() in PIT_NAMES]
    if len(direct_pit) > 1:
        raise RuntimeError(
            "Expected at most one root-level GTA7LITE PIT in Download.7z; found: "
            + ", ".join(direct_pit)
        )
    if direct_pit:
        extracted = _run_7z(["e", "-so", str(path), direct_pit[0]], capture_bytes=True)
        return extracted.stdout, direct_pit[0]

    csc_archives = [
        p for p in member_paths
        if Path(p).name.upper().startswith("CSC")
        and not Path(p).name.upper().startswith("HOME_CSC")
        and Path(p).name.lower().endswith((".tar.md5", ".tar"))
    ]
    if len(csc_archives) != 1:
        raise RuntimeError(
            "Expected one CSC TAR.MD5 member in Download.7z; found: "
            + (", ".join(csc_archives) if csc_archives else "none")
        )

    csc_bytes = _run_7z(
        ["e", "-so", str(path), csc_archives[0]], capture_bytes=True
    ).stdout
    csc_tar = _verify_and_strip_tar_md5(csc_bytes)
    try:
        with tarfile.open(fileobj=io.BytesIO(csc_tar), mode="r:*") as archive:
            pit_members = [
                m for m in archive.getmembers()
                if Path(m.name).name.upper() in PIT_NAMES and m.isfile()
            ]
            if len(pit_members) != 1:
                raise RuntimeError(
                    "Expected one GTA7LITE PIT in CSC TAR.MD5; found "
                    + str(len(pit_members))
                )
            source = archive.extractfile(pit_members[0])
            if source is None:
                raise RuntimeError("Could not read PIT member from CSC archive")
            return source.read(), f"{csc_archives[0]}:{pit_members[0].name}"
    except tarfile.TarError as exc:
        raise RuntimeError(f"Could not parse CSC TAR.MD5 container: {exc}") from exc


def load_pit(path: Path) -> tuple[bytes, str]:
    if path.suffix.lower() == ".7z":
        return extract_pit_from_download_7z(path)
    return path.read_bytes(), str(path)


def build_report(pit: ParsedPit, source: str) -> dict:
    entries = []
    for entry in pit.entries:
        item = asdict(entry)
        item["block_size_or_offset_raw"] = entry.block_size_or_start
        item["block_count_raw"] = entry.block_count
        entries.append(item)
    names = {e.partition_name.upper(): e for e in pit.entries}
    focus = {}
    for name in ("BOOT", "BOOT_A", "BOOT_B", "VBMETA", "VBMETA_A", "VBMETA_B"):
        entry = names.get(name)
        if entry:
            focus[name] = {
                "identifier": entry.identifier,
                "block_size_or_offset_raw": entry.block_size_or_start,
                "block_count_raw": entry.block_count,
            }
    return {
        "status": "STRUCTURE_PARSED_RAW",
        "source": source, "magic": f"0x{PIT_MAGIC:08x}", "entry_count": pit.entry_count,
        "capacity_calculation": "NOT_PROVIDED",
        "trailing_bytes_after_entries": pit.trailing_bytes,
        "boot_and_vbmeta_entries": focus, "all_entries": entries,
        "notes": [
            "Read-only structural parse; no device communication or writes.",
            "Raw mode reports block_size_or_start and block_count exactly as encoded and does not calculate capacity.",
            "No capacity is calculated: block_size_or_start may encode a start/offset field, not a byte unit.",
            "Do not multiply raw PIT fields or infer physical partition sizes without an independently validated device-specific layout.",
            "PIT describes the partition map, not AVB signature validity or bootloader acceptance.",
        ],
    }


def _make_synthetic_entry(name: str, *, block_size_or_start: int, block_count: int) -> bytes:
    name_bytes = name.encode("ascii")[:31].ljust(32, b"\x00")
    filename = (name + ".img").encode("ascii")[:31].ljust(32, b"\x00")
    fota = b"\x00" * 32
    return struct.pack(
        "<9I", 0, 2, 1, 5, 1, block_size_or_start, block_count, 0, 0
    ) + name_bytes + filename + fota


def self_test() -> None:
    header = struct.pack("<II", PIT_MAGIC, 2) + b"\x00" * 20
    data = header + _make_synthetic_entry("BOOT", block_size_or_start=512, block_count=65536) + _make_synthetic_entry("VBMETA", block_size_or_start=131072, block_count=1024)
    parsed = parse_pit(data)
    assert parsed.layout == "raw"
    assert parsed.entries[0].block_size_or_start == 512
    assert parsed.entries[0].block_count == 65536
    report = build_report(parsed, "synthetic.pit")
    assert report["status"] == "STRUCTURE_PARSED_RAW"
    assert report["capacity_calculation"] == "NOT_PROVIDED"
    assert "capacity_bytes" not in report["all_entries"][0]
    for invalid in (b"BAD!" + b"\x00" * 40, struct.pack("<II", PIT_MAGIC, 1) + b"\x00" * 20):
        try:
            parse_pit(invalid)
        except ValueError:
            continue
        raise AssertionError("invalid or truncated PIT was accepted")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="raw .pit or Download.7z file")
    parser.add_argument("--json", action="store_true", help="emit JSON")
    parser.add_argument("--csv", action="store_true", help="emit partition rows as CSV")
    parser.add_argument("--self-test", action="store_true", help="run built-in synthetic tests")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        print("PASS: raw PIT structure, field preservation, no capacity inference, invalid/truncated rejection")
        if not args.input:
            return 0
    if not args.input:
        parser.error("input is required unless --self-test is used")

    try:
        raw, source = load_pit(Path(args.input))
        pit = parse_pit(raw)
        report = build_report(pit, source)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    elif args.csv:
        writer = csv.DictWriter(
            sys.stdout,
            fieldnames=(
                "partition_name", "identifier", "binary_type", "device_type",
                "block_size_or_start", "block_count", "flash_filename",
            ),
        )
        writer.writeheader()
        for row in report["all_entries"]:
            writer.writerow({key: row.get(key) for key in writer.fieldnames})
    else:
        print(f"Source: {source}")
        print(f"PIT entries: {pit.entry_count}")
        print("Interpretation: raw structure only; capacity is not calculated")
        print("Name             ID       Raw Block/Offset  Raw Count")
        for row in report["all_entries"]:
            print(
                f"{row['partition_name'][:16]:16} "
                f"{row['identifier']:>5} "
                f"{row['block_size_or_start']:>16} "
                f"{row['block_count']:>12}"
            )
        print("\nBOOT/VBMETA summary:")
        print(json.dumps(report["boot_and_vbmeta_entries"], indent=2))
        print("\nRead-only parse only. This does not validate AVB or bootloader acceptance.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
