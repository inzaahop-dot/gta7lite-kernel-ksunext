#!/usr/bin/env python3
"""Read-only boot-v2 capacity arithmetic for the pinned T225 BEYE4 baseline.

This script calculates offsets only. It does not assemble, sign, write, or flash
a boot image. The 32-MiB stock boot.img file length is treated as a lower-bound
reference for a partition that accepts the stock firmware payload, not as a
freshly parsed PIT entry.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class BootLayout:
    page_size: int
    kernel_gz_bytes: int
    ramdisk_bytes: int
    base_dtb_table_bytes: int
    stock_boot_img_bytes: int
    avb_boot_descriptor_coverage_bytes: int


@dataclass(frozen=True)
class AuditResult:
    kernel_offset: int
    kernel_end: int
    ramdisk_offset: int
    ramdisk_end: int
    base_dtb_offset: int
    base_dtb_end: int
    candidate_data_end_aligned: int
    descriptor_coverage_gap_bytes: int
    margin_vs_stock_boot_img_bytes: int
    fits_within_stock_boot_img_length: bool


DEFAULT_LAYOUT = BootLayout(
    page_size=2048,
    kernel_gz_bytes=15_869_505,
    ramdisk_bytes=1_480_439,
    base_dtb_table_bytes=407_377,
    stock_boot_img_bytes=33_554_432,
    avb_boot_descriptor_coverage_bytes=17_734_160,
)


def align_up(value: int, alignment: int) -> int:
    if alignment <= 0:
        raise ValueError("alignment must be positive")
    return ((value + alignment - 1) // alignment) * alignment


def calculate(layout: BootLayout) -> AuditResult:
    values = asdict(layout)
    if any(value <= 0 for value in values.values()):
        raise ValueError("all layout values must be positive")

    kernel_offset = layout.page_size
    kernel_end = kernel_offset + layout.kernel_gz_bytes
    ramdisk_offset = align_up(kernel_end, layout.page_size)
    ramdisk_end = ramdisk_offset + layout.ramdisk_bytes
    base_dtb_offset = align_up(ramdisk_end, layout.page_size)
    base_dtb_end = base_dtb_offset + layout.base_dtb_table_bytes
    candidate_data_end_aligned = align_up(base_dtb_end, layout.page_size)

    descriptor_gap = (
        candidate_data_end_aligned - layout.avb_boot_descriptor_coverage_bytes
    )
    stock_margin = (
        layout.stock_boot_img_bytes - candidate_data_end_aligned
    )

    return AuditResult(
        kernel_offset=kernel_offset,
        kernel_end=kernel_end,
        ramdisk_offset=ramdisk_offset,
        ramdisk_end=ramdisk_end,
        base_dtb_offset=base_dtb_offset,
        base_dtb_end=base_dtb_end,
        candidate_data_end_aligned=candidate_data_end_aligned,
        descriptor_coverage_gap_bytes=descriptor_gap,
        margin_vs_stock_boot_img_bytes=stock_margin,
        fits_within_stock_boot_img_length=stock_margin >= 0,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--json", action="store_true", help="print machine-readable JSON"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="assert the pinned BEYE4 arithmetic recorded in the audit report",
    )
    args = parser.parse_args()

    try:
        result = calculate(DEFAULT_LAYOUT)
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 2

    expected = {
        "ramdisk_offset": 15_872_000,
        "base_dtb_offset": 17_352_704,
        "candidate_data_end_aligned": 17_760_256,
        "descriptor_coverage_gap_bytes": 26_096,
        "margin_vs_stock_boot_img_bytes": 15_794_176,
    }

    if args.check:
        actual = asdict(result)
        mismatches = {
            key: {"expected": value, "actual": actual.get(key)}
            for key, value in expected.items()
            if actual.get(key) != value
        }
        if mismatches:
            print(json.dumps({"status": "FAIL", "mismatches": mismatches}, indent=2))
            return 1
        if not result.fits_within_stock_boot_img_length:
            print("FAIL: candidate data exceeds stock boot.img length")
            return 1

    report = {
        "status": "PASS" if args.check else "CALCULATED",
        "scope": "boot-v2 layout arithmetic only; no image assembly or AVB verification",
        "layout": asdict(DEFAULT_LAYOUT),
        "result": asdict(result),
        "interpretation": {
            "descriptor_gap_is_hash_coverage_only": True,
            "stock_boot_img_length_is_exact_pit_capacity": False,
            "candidate_fits_stock_boot_img_length": result.fits_within_stock_boot_img_length,
        },
    }

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(f"page_size_bytes={DEFAULT_LAYOUT.page_size}")
        print(f"kernel_offset_bytes={result.kernel_offset}")
        print(f"kernel_end_bytes={result.kernel_end}")
        print(f"ramdisk_offset_bytes={result.ramdisk_offset}")
        print(f"ramdisk_end_bytes={result.ramdisk_end}")
        print(f"base_dtb_offset_bytes={result.base_dtb_offset}")
        print(f"base_dtb_end_bytes={result.base_dtb_end}")
        print(f"candidate_data_end_aligned_bytes={result.candidate_data_end_aligned}")
        print(f"descriptor_coverage_gap_bytes={result.descriptor_coverage_gap_bytes}")
        print(f"margin_vs_stock_boot_img_bytes={result.margin_vs_stock_boot_img_bytes}")
        print("PASS: candidate data fits within stock boot.img file length"
              if result.fits_within_stock_boot_img_length
              else "FAIL: candidate data exceeds stock boot.img file length")
        print("NOTE: AVB hash mismatch is not evaluated or repaired.")
        print("NOTE: exact physical PIT partition size is not established by this calculation.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
