#!/usr/bin/env python3
"""Regression tests for structural-only Samsung PIT parsing."""
import importlib.util
import hashlib
import json
import io
import struct
import tarfile
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "tools" / "samsung-pit-audit.py"
SPEC = importlib.util.spec_from_file_location("samsung_pit_audit", MODULE_PATH)
pit = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = pit
SPEC.loader.exec_module(pit)


def entry(name, raw_value, count, *, identifier=1, flash_name=None):
    name_b = name.encode("ascii")[:31].ljust(32, b"\0")
    filename = (flash_name or (name + ".img")).encode("ascii")[:31].ljust(32, b"\0")
    return (
        struct.pack("<9I", 0, 2, identifier, 5, 1, raw_value, count, 0, 0)
        + name_b + filename + b"\0" * 32
    )


def sample(*entries, trailing=b""):
    return (
        struct.pack("<II", pit.PIT_MAGIC, len(entries))
        + b"\0" * 20
        + b"".join(entries)
        + trailing
    )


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

    def test_distinct_raw_values_and_entry_order_are_preserved(self):
        parsed = pit.parse_pit(sample(
            entry("BOOT", 131072, 65536, identifier=5),
            entry("VBMETA", 196608, 1024, identifier=14),
        ))
        self.assertEqual([x.partition_name for x in parsed.entries], ["BOOT", "VBMETA"])
        self.assertEqual([x.identifier for x in parsed.entries], [5, 14])
        self.assertEqual([x.block_size_or_start for x in parsed.entries], [131072, 196608])
        self.assertEqual([x.block_count for x in parsed.entries], [65536, 1024])

    def test_fixed_width_names_are_decoded(self):
        parsed = pit.parse_pit(sample(entry("VBMETA_SYSTEM", 123, 456)))
        self.assertEqual(parsed.entries[0].partition_name, "VBMETA_SYSTEM")
        self.assertEqual(parsed.entries[0].flash_filename, "VBMETA_SYSTEM.img")

    def test_trailing_bytes_are_reported_but_not_parsed_as_entries(self):
        parsed = pit.parse_pit(sample(entry("BOOT", 1, 2), trailing=b"opaque-tail"))
        self.assertEqual(parsed.entry_count, 1)
        self.assertEqual(parsed.trailing_bytes, len(b"opaque-tail"))
        self.assertEqual(len(parsed.entries), 1)

    def test_invalid_magic_and_truncation(self):
        with self.assertRaisesRegex(ValueError, "Invalid PIT magic"):
            pit.parse_pit(b"BAD!" + b"\0" * 40)
        with self.assertRaisesRegex(ValueError, "Truncated PIT"):
            pit.parse_pit(struct.pack("<II", pit.PIT_MAGIC, 1) + b"\0" * 20)

    def test_zero_and_implausible_entry_counts_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "Implausible PIT entry count"):
            pit.parse_pit(struct.pack("<II", pit.PIT_MAGIC, 0) + b"\0" * 20)
        with self.assertRaisesRegex(ValueError, "Implausible PIT entry count"):
            pit.parse_pit(struct.pack("<II", pit.PIT_MAGIC, 4097) + b"\0" * 20)

    def test_report_keeps_raw_values_and_explicit_caveats(self):
        parsed = pit.parse_pit(sample(
            entry("BOOT", 1167568, 65536, identifier=5),
            entry("VBMETA", 256000, 128, identifier=14),
        ))
        report = pit.build_report(parsed, "verified-sample.pit")
        self.assertEqual(report["entry_count"], 2)
        self.assertEqual(report["boot_and_vbmeta_entries"]["BOOT"]["block_size_or_offset_raw"], 1167568)
        self.assertEqual(report["boot_and_vbmeta_entries"]["VBMETA"]["block_count_raw"], 128)
        self.assertTrue(any("PIT describes the partition map" in note for note in report["notes"]))

    def _tar_md5(self, payload):
        checked_payload = payload + b"\0"
        footer = hashlib.md5(checked_payload).hexdigest().encode("ascii")
        return checked_payload + footer + b"  synthetic.tar\n"

    def test_tar_md5_footer_is_verified_and_removed(self):
        payload = b"synthetic tar payload" + bytes([0]) * 50;
        wrapped = self._tar_md5(payload)
        self.assertEqual(pit._verify_and_strip_tar_md5(wrapped), payload + b"\0")

    def test_tar_md5_rejects_missing_footer(self):
        with self.assertRaisesRegex(RuntimeError, "valid MD5 checksum"):
            pit._verify_and_strip_tar_md5(b"not a tar.md5 file" + b"\0" * 32)

    def test_tar_md5_rejects_malformed_footer(self):
        payload = b"payload" + bytes([0]) * 80;
        with self.assertRaisesRegex(RuntimeError, "32-character hexadecimal"):
            pit._verify_and_strip_tar_md5(payload + b"\n" + b"z" * 32)

    def test_tar_md5_rejects_checksum_mismatch(self):
        payload = b"payload" + bytes([0]) * 80;
        wrong = b"0" * 32
        with self.assertRaisesRegex(RuntimeError, "checksum mismatch"):
            pit._verify_and_strip_tar_md5(payload + b"\0" + wrong + b"  synthetic.tar\n")

    def test_download_archive_extracts_only_the_csc_pit_member(self):
        self.assertIn("GTA7LITE_EUR_OPEN.PIT", pit.PIT_NAMES)
        pit_bytes = sample(entry("BOOT", 1167568, 65536, identifier=5))
        tar_buffer = io.BytesIO()
        with tarfile.open(fileobj=tar_buffer, mode="w") as archive:
            info = tarfile.TarInfo("GTA7LITE_EUR_OPEN.pit")
            info.size = len(pit_bytes)
            archive.addfile(info, io.BytesIO(pit_bytes))
        csc_tar = tar_buffer.getvalue()
        listing = "\n".join([
            "Path = Download.7z",
            "Path = BL_T225.tar.md5",
            "Path = CSC_OXM_T225.tar.md5",
            "Path = HOME_CSC_OXM_T225.tar.md5",
            "Path = nested/GTA7LITE_EUR_OPEN.pit",
        ])
        responses = [
            SimpleNamespace(stdout=listing),
            SimpleNamespace(stdout=self._tar_md5(csc_tar)),
        ]
        with patch.object(pit, "_run_7z", side_effect=responses) as run_7z:
            extracted, source = pit.extract_pit_from_download_7z(Path("Download.7z"))
        self.assertEqual(extracted, pit_bytes)
        self.assertIn("CSC_OXM_T225.tar.md5:GTA7LITE_EUR_OPEN.pit", source)
        self.assertEqual(run_7z.call_count, 2)
        self.assertIn("CSC_OXM_T225.tar.md5", run_7z.call_args_list[1].args[0])
        self.assertNotIn("HOME_CSC", run_7z.call_args_list[1].args[0])

    def test_download_archive_rejects_missing_or_ambiguous_csc(self):
        listings = [
            "Path = Download.7z\nPath = BL_T225.tar.md5",
            "Path = Download.7z\nPath = CSC_A.tar.md5\nPath = CSC_B.tar.md5",
        ]
        for listing in listings:
            with self.subTest(listing=listing):
                with patch.object(pit, "_run_7z", return_value=SimpleNamespace(stdout=listing)):
                    with self.assertRaisesRegex(RuntimeError, "Expected one CSC"):
                        pit.extract_pit_from_download_7z(Path("Download.7z"))

    def test_download_archive_rejects_missing_pit_member(self):
        tar_buffer = io.BytesIO()
        with tarfile.open(fileobj=tar_buffer, mode="w"):
            pass
        responses = [
            SimpleNamespace(stdout="Path = Download.7z\nPath = CSC_OXM_T225.tar.md5"),
            SimpleNamespace(stdout=self._tar_md5(tar_buffer.getvalue())),
        ]
        with patch.object(pit, "_run_7z", side_effect=responses):
            with self.assertRaisesRegex(RuntimeError, "Expected one GTA7LITE PIT"):
                pit.extract_pit_from_download_7z(Path("Download.7z"))

    def test_download_archive_rejects_multiple_root_pit_candidates(self):
        listing = "\n".join([
            "Path = Download.7z",
            "Path = GTA7LITE_EUR_OPEN.pit",
            "Path = GTA7LITE_CHN_OPEN.PIT",
        ])
        with patch.object(pit, "_run_7z", return_value=SimpleNamespace(stdout=listing)) as run_7z:
            with self.assertRaisesRegex(RuntimeError, "at most one root-level"):
                pit.extract_pit_from_download_7z(Path("Download.7z"))
        run_7z.assert_called_once()

    def test_download_archive_rejects_duplicate_pit_members_in_csc(self):
        pit_bytes = sample(entry("BOOT", 1, 2))
        tar_buffer = io.BytesIO()
        with tarfile.open(fileobj=tar_buffer, mode="w") as archive:
            for name in ("GTA7LITE_EUR_OPEN.pit", "folder/GTA7LITE_CHN_OPEN.PIT"):
                info = tarfile.TarInfo(name)
                info.size = len(pit_bytes)
                archive.addfile(info, io.BytesIO(pit_bytes))
        responses = [
            SimpleNamespace(stdout="Path = Download.7z\nPath = CSC_OXM_T225.tar.md5"),
            SimpleNamespace(stdout=self._tar_md5(tar_buffer.getvalue())),
        ]
        with patch.object(pit, "_run_7z", side_effect=responses):
            with self.assertRaisesRegex(RuntimeError, "Expected one GTA7LITE PIT in CSC TAR.MD5; found 2"):
                pit.extract_pit_from_download_7z(Path("Download.7z"))

    def test_download_archive_rejects_malformed_csc_tar(self):
        responses = [
            SimpleNamespace(stdout="Path = Download.7z\nPath = CSC_OXM_T225.tar.md5"),
            SimpleNamespace(stdout=self._tar_md5(b"not a tar archive" + bytes([0]) * 1024)),
        ]
        with patch.object(pit, "_run_7z", side_effect=responses):
            with self.assertRaisesRegex(RuntimeError, "Could not parse CSC TAR.MD5"):
                pit.extract_pit_from_download_7z(Path("Download.7z"))

    def test_download_archive_ignores_non_regular_pit_member(self):
        tar_buffer = io.BytesIO()
        with tarfile.open(fileobj=tar_buffer, mode="w") as archive:
            info = tarfile.TarInfo("GTA7LITE_EUR_OPEN.pit")
            info.type = tarfile.SYMTYPE
            info.linkname = "elsewhere"
            archive.addfile(info)
        responses = [
            SimpleNamespace(stdout="Path = Download.7z\nPath = CSC_OXM_T225.tar.md5"),
            SimpleNamespace(stdout=self._tar_md5(tar_buffer.getvalue())),
        ]
        with patch.object(pit, "_run_7z", side_effect=responses):
            with self.assertRaisesRegex(RuntimeError, "Expected one GTA7LITE PIT in CSC TAR.MD5; found 0"):
                pit.extract_pit_from_download_7z(Path("Download.7z"))


    def test_cli_self_test_returns_success(self):
        output = io.StringIO()
        with patch.object(sys, "argv", ["samsung-pit-audit.py", "--self-test"]), patch.object(sys, "stdout", output):
            self.assertEqual(pit.main(), 0)
        self.assertIn("PASS:", output.getvalue())

    def test_cli_json_emits_raw_structure(self):
        raw = sample(entry("BOOT", 1167568, 65536, identifier=5))
        output = io.StringIO()
        with patch.object(sys, "argv", ["samsung-pit-audit.py", "sample.pit", "--json"]), patch.object(
            pit, "load_pit", return_value=(raw, "sample.pit")
        ), patch.object(sys, "stdout", output):
            self.assertEqual(pit.main(), 0)
        report = json.loads(output.getvalue())
        self.assertEqual(report["status"], "STRUCTURE_PARSED_RAW")
        self.assertEqual(report["all_entries"][0]["block_size_or_start"], 1167568)
        self.assertEqual(report["capacity_calculation"], "NOT_PROVIDED")

    def test_cli_invalid_pit_returns_error_code_two(self):
        output = io.StringIO()
        with patch.object(sys, "argv", ["samsung-pit-audit.py", "bad.pit"]), patch.object(
            pit, "load_pit", return_value=(b"BAD", "bad.pit")
        ), patch.object(sys, "stderr", output):
            self.assertEqual(pit.main(), 2)
        self.assertIn("FAIL:", output.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
