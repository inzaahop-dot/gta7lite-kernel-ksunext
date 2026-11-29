#!/usr/bin/env python3
"""Read-only Android boot v2 layout audit. Never writes or patches an image.

This tool checks whether a replacement gzip kernel and DTB fit in the
original boot image's existing payload area while preserving its ramdisk and
other boot components. It does NOT validate Samsung bootloader policy, AVB
signatures, rollback indexes, or whether an image can boot.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def align(value: int, page: int) -> int:
    return (value + page - 1) // page * page


def u32(data: bytes, offset: int) -> int:
    if offset + 4 > len(data):
        raise ValueError(f"header field at offset {offset} is truncated")
    return struct.unpack_from("<I", data, offset)[0]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stock-boot", required=True, type=Path)
    parser.add_argument("--kernel-gz", required=True, type=Path)
    parser.add_argument("--dtb", required=True, type=Path)
    parser.add_argument("--vbmeta", type=Path)
    args = parser.parse_args()

    stock = args.stock_boot.read_bytes()
    kernel = args.kernel_gz.read_bytes()
    dtb = args.dtb.read_bytes()
    vbmeta = args.vbmeta.read_bytes() if args.vbmeta else None

    if len(stock) < 1660 or stock[:8] != b"ANDROID!":
        raise ValueError("stock input is not a recognizable Android boot image")
    version = u32(stock, 40)
    page = u32(stock, 36)
    if version != 2:
        raise ValueError(f"expected Android boot header v2, got v{version}")
    if page < 512 or page & (page - 1):
        raise ValueError(f"invalid boot page size: {page}")

    # A Linux Image.gz input must be gzip-compressed, and the boot DTB must
    # be a complete base FDT rather than a DTBO overlay copied into its slot.
    kernel_is_gzip = kernel.startswith(b"\\x1f\\x8b")
    fdt_magic = b"\\xd0\\x0d\\xfe\\xed"
    fdt_offset = 0 if dtb.startswith(fdt_magic) else (64 if dtb[64:68] == fdt_magic else None)
    fdt_header_valid = False
    fdt_total_size = None
    if fdt_offset is not None and fdt_offset + 8 <= len(dtb):
        fdt_total_size = struct.unpack_from(">I", dtb, fdt_offset + 4)[0]
        fdt_header_valid = 40 <= fdt_total_size <= len(dtb) - fdt_offset
    overlay_markers = (b"__overlay__", b"fragment@")
    dtb_looks_like_overlay = any(marker in dtb for marker in overlay_markers)

    stock_kernel_size = u32(stock, 8)
    ramdisk_size = u32(stock, 16)
    second_size = u32(stock, 24)
    recovery_size = u32(stock, 1632)
    recovery_offset_field = struct.unpack_from("<Q", stock, 1636)[0]
    stock_dtb_size = u32(stock, 1648)
    header_size = u32(stock, 1644)

    stock_kernel_off = page
    stock_ramdisk_off = align(stock_kernel_off + stock_kernel_size, page)
    second_off = align(stock_ramdisk_off + ramdisk_size, page)
    recovery_off = align(second_off + second_size, page)
    stock_dtb_off = align(recovery_off + recovery_size, page)
    stock_payload_end = stock_dtb_off + stock_dtb_size

    # The AVB footer, if present, is a 64-byte structure beginning with AVBf.
    footer_off = stock.rfind(b"AVBf")
    if footer_off < 0:
        footer_off = None
    embedded_vbmeta_off = stock.find(b"AVB0", stock_payload_end)
    if embedded_vbmeta_off < 0 or (footer_off is not None and embedded_vbmeta_off >= footer_off):
        embedded_vbmeta_off = None

    new_kernel_off = page
    new_ramdisk_off = align(new_kernel_off + len(kernel), page)
    new_second_off = align(new_ramdisk_off + ramdisk_size, page)
    new_recovery_off = align(new_second_off + second_size, page)
    new_dtb_off = align(new_recovery_off + recovery_size, page)
    new_payload_end = new_dtb_off + len(dtb)
    protected_metadata_offsets = [x for x in (embedded_vbmeta_off, footer_off) if x is not None]
    payload_limit = min(protected_metadata_offsets) if protected_metadata_offsets else len(stock)

    # Hash the original ramdisk bytes without changing or extracting them.
    ramdisk = stock[stock_ramdisk_off:stock_ramdisk_off + ramdisk_size]
    if len(ramdisk) != ramdisk_size:
        raise ValueError("stock ramdisk extends beyond the supplied boot image")

    checks = {
        "android_magic": True,
        "header_version_v2": version == 2,
        "header_size_plausible": 1648 <= header_size <= page,
        "stock_components_within_image": stock_payload_end <= len(stock),
        "stock_recovery_offset_consistent": recovery_size == 0 or recovery_offset_field == recovery_off,
        "replacement_payload_fits_before_avb_footer": new_payload_end <= payload_limit,
        "ramdisk_available_unchanged_in_source": len(ramdisk) == ramdisk_size,
        "replacement_kernel_nonempty": len(kernel) > 0,
        "replacement_kernel_is_gzip": kernel_is_gzip,
        "replacement_dtb_nonempty": len(dtb) > 0,
        "replacement_dtb_has_valid_fdt_header": fdt_header_valid,
        "replacement_dtb_is_not_obvious_dtbo_overlay": not dtb_looks_like_overlay,
    }
    result = {
        "status": "STRUCTURE_ONLY_NOT_FLASHABLE" if all(checks.values()) else "REJECT_LAYOUT",
        "checks": checks,
        "stock": {
            "size": len(stock), "sha256": sha256(stock),
            "header_version": version, "header_size": header_size, "page_size": page,
            "kernel": {"offset": stock_kernel_off, "size": stock_kernel_size},
            "ramdisk": {"offset": stock_ramdisk_off, "size": ramdisk_size, "sha256": sha256(ramdisk)},
            "second_size": second_size, "recovery_dtbo_size": recovery_size,
            "recovery_dtbo_offset_field": recovery_offset_field,
            "dtb": {"offset": stock_dtb_off, "size": stock_dtb_size},
            "payload_end": stock_payload_end,
            "embedded_vbmeta_offset": embedded_vbmeta_off,
            "avb_footer_offset": footer_off,
        },
        "replacement_layout": {
            "kernel": {"offset": new_kernel_off, "size": len(kernel), "sha256": sha256(kernel)},
            "ramdisk": {"offset": new_ramdisk_off, "size": ramdisk_size, "sha256": sha256(ramdisk)},
            "second": {"offset": new_second_off, "size": second_size},
            "recovery_dtbo": {"offset": new_recovery_off, "size": recovery_size},
            "dtb": {"offset": new_dtb_off, "size": len(dtb), "sha256": sha256(dtb),
                    "fdt_offset": fdt_offset, "fdt_total_size": fdt_total_size,
                    "looks_like_dtbo_overlay": dtb_looks_like_overlay},
            "payload_end": new_payload_end,
            "payload_limit": payload_limit,
            "remaining_bytes": payload_limit - new_payload_end,
        },
        "vbmeta": {"provided": vbmeta is not None, "sha256": sha256(vbmeta) if vbmeta is not None else None},
        "avb_warning": (
            "The replacement kernel changes the boot payload. Any stock AVB hash descriptor "
            "or signature must be treated as stale unless independently verified for this "
            "exact replacement. This script does not parse or validate AVB."
        ),
        "limitations": [
            "No image is created, modified, signed, or flashed.",
            "A passing layout check does not establish Samsung bootloader acceptance.",
            "No AVB signature, descriptor, rollback-index, partition-chain, or runtime check is performed.",
            "Do not treat this report as approval to flash.",
        ],
    }
    print(json.dumps(result, indent=2))
    return 0 if all(checks.values()) else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        print(f"audit error: {exc}", file=sys.stderr)
        raise SystemExit(2)
