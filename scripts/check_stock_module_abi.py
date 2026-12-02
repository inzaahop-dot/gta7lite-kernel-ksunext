#!/usr/bin/env python3
"""Compare exported-symbol CRCs in stock ARM64 .ko files with Module.symvers.

This intentionally checks the real __versions section, not just vermagic or
struct module type layouts. Requires GNU objcopy and Python 3.
"""
from __future__ import annotations

import argparse
import pathlib
import re
import subprocess
import sys
import tempfile
import shutil

ENTRY_SIZE = 64  # ARM64: unsigned long crc (8) + char name[56]


def read_symvers(path: pathlib.Path) -> dict[str, int]:
    symbols: dict[str, int] = {}
    for lineno, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
        fields = line.split()
        if len(fields) < 2:
            continue
        crc, name = fields[0], fields[1]
        if not re.fullmatch(r"0x[0-9a-fA-F]+", crc):
            continue
        symbols[name] = int(crc, 16)
    if not symbols:
        raise ValueError(f"No symbol CRC entries parsed from {path}")
    return symbols


def read_module_versions(module: pathlib.Path, objcopy: str) -> dict[str, int]:
    with tempfile.TemporaryDirectory(prefix="ko-versions-") as tmp:
        section = pathlib.Path(tmp) / "versions.bin"
        proc = subprocess.run(
            [objcopy, "--dump-section", f"__versions={section}", str(module)],
            text=True, capture_output=True,
        )
        if proc.returncode != 0 or not section.exists():
            raise ValueError(f"{module}: cannot extract __versions ({proc.stderr.strip()})")
        data = section.read_bytes()
    if len(data) % ENTRY_SIZE:
        raise ValueError(
            f"{module}: __versions size {len(data)} is not divisible by ARM64 entry size {ENTRY_SIZE}"
        )
    result: dict[str, int] = {}
    for off in range(0, len(data), ENTRY_SIZE):
        crc = int.from_bytes(data[off:off + 8], "little")
        raw_name = data[off + 8:off + ENTRY_SIZE].split(b"\0", 1)[0]
        if not raw_name:
            continue
        name = raw_name.decode("ascii", errors="replace")
        result[name] = crc
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symvers", required=True, type=pathlib.Path)
    ap.add_argument("--modules", required=True, type=pathlib.Path,
                    help="directory containing stock .ko files (searched recursively)")
    ap.add_argument("--report", type=pathlib.Path, default=pathlib.Path("stock-module-abi-report.txt"))
    ap.add_argument("--objcopy", default=shutil.which("aarch64-linux-gnu-objcopy") or shutil.which("objcopy"),
                    help="ARM64-capable GNU objcopy executable")
    ap.add_argument("--allow-missing", action="store_true",
                    help="report missing symbols without failing; CRC mismatches still fail")
    args = ap.parse_args()

    if not args.objcopy:
        ap.error("No GNU objcopy found; pass --objcopy with an ARM64-capable executable")
    symvers = read_symvers(args.symvers)
    modules = sorted(args.modules.rglob("*.ko"))
    if not modules:
        ap.error(f"No .ko files found under {args.modules}")

    lines = [
        "Stock module ABI comparison",
        f"Module.symvers: {args.symvers}",
        f"Module directory: {args.modules}",
        f"Symbols in Module.symvers: {len(symvers)}",
        f"Modules checked: {len(modules)}",
        "",
    ]
    total = matched = mismatched = missing = 0
    failed = False
    for module in modules:
        versions = read_module_versions(module, args.objcopy)
        mm = []
        absent = []
        for name, crc in versions.items():
            total += 1
            if name not in symvers:
                missing += 1
                absent.append(name)
            elif symvers[name] != crc:
                mismatched += 1
                mm.append((name, crc, symvers[name]))
            else:
                matched += 1
        lines.append(f"[{module}]")
        lines.append(f"  versioned symbols: {len(versions)}")
        lines.append(f"  matched: {len(versions) - len(mm) - len(absent)}")
        lines.append(f"  CRC mismatches: {len(mm)}")
        lines.append(f"  missing from Module.symvers: {len(absent)}")
        for name, got, expected in mm:
            lines.append(f"  CRC_MISMATCH {name}: module=0x{got:016x} symvers=0x{expected:016x}")
        for name in absent:
            lines.append(f"  MISSING {name}")
        lines.append("")
        if mm or (absent and not args.allow_missing):
            failed = True

    lines.extend([
        "TOTAL",
        f"versioned symbol records: {total}",
        f"CRC matches: {matched}",
        f"CRC mismatches: {mismatched}",
        f"symbols missing from Module.symvers: {missing}",
        f"RESULT: {'FAIL' if failed else 'PASS'}",
    ])
    report = "\n".join(lines) + "\n"
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(report)
    print(report, end="")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
