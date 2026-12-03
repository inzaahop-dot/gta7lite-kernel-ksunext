#!/usr/bin/env python3
"""Regression tests for the Samsung PIT parser's conservative raw mode."""
import struct
import unittest
from pathlib import Path
import importlib.util
import sys

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "samsung-pit-audit.py"
SPEC = importlib.util.spec_from_file_location("samsung_pit_audit", MODULE_PATH)
pit = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pit
SPEC.loader.exec_module(pit)


def entry(name, raw_value, count):
    name_b = name.encode("ascii").ljust(32, b"\0")
    filename = (name + ".img").encode("ascii").ljust(32, b"\0")
    return struct.pack("<9I", 0, 2, 1, 5, 1, raw_value, count, 0, 0) + name_b + filename + b"\0" * 32


def sample(*entries):
    return struct.pack("<II", pit.PIT_MAGIC, len(entries)) + b"\0" * 20 + b"".join(entries)


class PitParserTests(unittest.TestCase):
    def test_default_is_raw_and_preserves_values(self):
        parsed = pit.parse_pit(sample(entry("BOOT", 512, 65536)))
        self.assertEqual(parsed.layout, "raw")
        self.assertEqual(parsed.entries[0].block_size_or_start, 512)
        self.assertEqual(parsed.entries[0].block_count, 65536)
        with self.assertRaises(ValueError):
            pit.entry_size_bytes(parsed, parsed.entries[0], 512)

    def test_explicit_v1_capacity(self):
        data = sample(entry("BOOT", 512, 65536), entry("VBMETA", 512, 1024))
        parsed = pit.parse_pit(data, layout="v1")
        self.assertEqual(pit.entry_size_bytes(parsed, parsed.entries[0], 512), 33554432)

    def test_explicit_v2_capacity(self):
        data = sample(entry("BOOT", 131072, 65536), entry("VBMETA", 196608, 1024))
        parsed = pit.parse_pit(data, layout="v2", v2_block_bytes=512)
        self.assertEqual(pit.entry_size_bytes(parsed, parsed.entries[0], 512), 33554432)

    def test_auto_detection_is_rejected(self):
        with self.assertRaises(ValueError):
            pit.parse_pit(sample(entry("BOOT", 512, 65536)), layout="auto")

    def test_report_marks_raw_capacity_unavailable(self):
        parsed = pit.parse_pit(sample(entry("BOOT", 512, 65536)))
        report = pit.build_report(parsed, "synthetic.pit", 512)
        self.assertEqual(report["status"], "STRUCTURE_PARSED_RAW")
        self.assertIsNone(report["all_entries"][0]["capacity_bytes"])

    def test_invalid_magic_and_truncation(self):
        with self.assertRaises(ValueError):
            pit.parse_pit(b"BAD!" + b"\0" * 40)
        with self.assertRaises(ValueError):
            pit.parse_pit(struct.pack("<II", pit.PIT_MAGIC, 1) + b"\0" * 20)

if __name__ == "__main__":
    unittest.main(verbosity=2)
