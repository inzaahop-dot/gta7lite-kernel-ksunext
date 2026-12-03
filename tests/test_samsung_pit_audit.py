#!/usr/bin/env python3
"""Regression tests for structural-only Samsung PIT parsing."""
import importlib.util
import struct
import sys
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "samsung-pit-audit.py"
SPEC = importlib.util.spec_from_file_location("samsung_pit_audit", MODULE_PATH)
pit = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pit
SPEC.loader.exec_module(pit)


def entry(name, raw_value, count):
    name_b = name.encode("ascii").ljust(32, b"\\0")
    filename = (name + ".img").encode("ascii").ljust(32, b"\\0")
    return struct.pack("<9I", 0, 2, 1, 5, 1, raw_value, count, 0, 0) + name_b + filename + b"\\0" * 32


def sample(*entries):
    return struct.pack("<II", pit.PIT_MAGIC, len(entries)) + b"\\0" * 20 + b"".join(entries)


class PitParserTests(unittest.TestCase):
    def test_default_preserves_raw_fields(self):
        parsed = pit.parse_pit(sample(entry("BOOT", 512, 65536)))
        self.assertEqual(parsed.layout, "raw")
        self.assertEqual(parsed.entries[0].block_size_or_start, 512)
        self.assertEqual(parsed.entries[0].block_count, 65536)

    def test_no_capacity_is_inferred(self):
        parsed = pit.parse_pit(sample(entry("BOOT", 512, 65536)))
        report = pit.build_report(parsed, "synthetic.pit")
        self.assertEqual(report["status"], "STRUCTURE_PARSED_RAW")
        self.assertEqual(report["capacity_calculation"], "NOT_PROVIDED")
        self.assertNotIn("capacity_bytes", report["all_entries"][0])

    def test_distinct_raw_values_are_preserved(self):
        parsed = pit.parse_pit(sample(entry("BOOT", 131072, 65536), entry("VBMETA", 196608, 1024)))
        self.assertEqual([x.block_size_or_start for x in parsed.entries], [131072, 196608])
        self.assertEqual([x.block_count for x in parsed.entries], [65536, 1024])
        self.assertEqual(parsed.layout, "raw")

    def test_invalid_magic_and_truncation(self):
        with self.assertRaises(ValueError):
            pit.parse_pit(b"BAD!" + b"\\0" * 40)
        with self.assertRaises(ValueError):
            pit.parse_pit(struct.pack("<II", pit.PIT_MAGIC, 1) + b"\\0" * 20)


if __name__ == "__main__":
    unittest.main(verbosity=2)
