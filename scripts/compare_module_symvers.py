#!/usr/bin/env python3
"""Compare exported symbol CRCs from stock-config and KernelSU Module.symvers."""
from __future__ import annotations
import argparse
import pathlib
import re
import sys

CRC = re.compile(r"0x[0-9a-fA-F]+")
def load(path: pathlib.Path):
    rows = {}
    duplicates = {}
    for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
        fields = line.split()
        if not fields:
            continue
        if len(fields) < 4 or not CRC.fullmatch(fields[0]):
            raise ValueError(f"{path}:{number}: malformed Module.symvers row: {line!r}")
        crc, name, provider, export_type = fields[:4]
        value = int(crc, 16)
        if name in rows and rows[name][0] != value:
            duplicates.setdefault(name, [rows[name]]).append((value, provider, export_type))
        else:
            rows[name] = (value, provider, export_type)
    if not rows:
        raise ValueError(f"No exported symbols found in {path}")
    return rows, duplicates

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stock", required=True, type=pathlib.Path)
    ap.add_argument("--kernelsu", required=True, type=pathlib.Path)
    ap.add_argument("--report", required=True, type=pathlib.Path)
    args = ap.parse_args()
    stock, stock_dupes = load(args.stock)
    ksu, ksu_dupes = load(args.kernelsu)
    missing = sorted(set(stock) - set(ksu))
    extra = sorted(set(ksu) - set(stock))
    changed = [(name, stock[name], ksu[name]) for name in sorted(set(stock) & set(ksu))
               if stock[name][0] != ksu[name][0]]
    lines = [
        "Stock-config vs KernelSU Module.symvers CRC compatibility",
        f"Stock exported symbols: {len(stock)}",
        f"KernelSU exported symbols: {len(ksu)}",
        f"Stock duplicate conflicting names: {len(stock_dupes)}",
        f"KernelSU duplicate conflicting names: {len(ksu_dupes)}",
        f"Stock symbols absent from KernelSU: {len(missing)}",
        f"Shared symbols with CRC mismatch: {len(changed)}",
        f"KernelSU-only symbols: {len(extra)}",
        "",
    ]
    for name in missing:
        lines.append(f"MISSING_FROM_KERNELSU {name} stock={stock[name]}")
    for name, old, new in changed:
        lines.append(f"CRC_MISMATCH {name}: stock=0x{old[0]:x} ({old[1]}) KernelSU=0x{new[0]:x} ({new[1]})")
    for name, values in sorted(stock_dupes.items()):
        lines.append(f"STOCK_DUPLICATE_CONFLICT {name}: {values}")
    for name, values in sorted(ksu_dupes.items()):
        lines.append(f"KERNELSU_DUPLICATE_CONFLICT {name}: {values}")
    lines.append("RESULT: " + ("FAIL" if missing or changed or stock_dupes or ksu_dupes else "PASS"))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if missing or changed or stock_dupes or ksu_dupes else 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
