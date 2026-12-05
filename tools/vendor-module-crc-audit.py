#!/usr/bin/env python3
"""Static CRC/provider audit for ARM64 Linux kernel modules.

This tool compares module __versions imports against:
  1. the kernel/build Module.symvers file; and
  2. CRC symbols (__crc_<name>) in vendor provider modules, restricted to
     names listed in each provider's __ksymtab_strings section.

It is a static parser, not a module loader or proof of boot compatibility.
Requires Python 3 and GNU/LLVM readelf on PATH.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import subprocess
import sys
from collections import defaultdict
from pathlib import Path


def run_readelf(*args: str) -> str:
    p = subprocess.run(
        ["readelf", *args], check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    return p.stdout


def parse_symvers(path: Path) -> dict[str, int]:
    result: dict[str, int] = {}
    for line in path.read_text(errors="replace").splitlines():
        fields = line.split()
        if len(fields) >= 2:
            try:
                result[fields[1]] = int(fields[0], 16) & 0xFFFFFFFF
            except ValueError:
                continue
    return result


def section_location(path: Path, section_name: str) -> tuple[int, int] | None:
    text = run_readelf("-SW", str(path))
    for line in text.splitlines():
        # readelf -SW: [ 3] __versions PROGBITS addr offset size ...
        m = re.search(
            r"\[\s*\d+\]\s+" + re.escape(section_name) +
            r"\s+\S+\s+\S+\s+([0-9a-fA-F]+)\s+([0-9a-fA-F]+)",
            line
        )
        if m:
            return int(m.group(1), 16), int(m.group(2), 16)
    return None


def parse_imports(path: Path) -> list[dict]:
    loc = section_location(path, "__versions")
    if loc is None:
        return []
    offset, size = loc
    raw = path.read_bytes()[offset:offset + size]
    if len(raw) != size or size % 64:
        raise ValueError(f"{path.name}: malformed __versions section ({size} bytes)")
    imports = []
    for pos in range(0, size, 64):
        crc = struct.unpack_from("<Q", raw, pos)[0] & 0xFFFFFFFF
        name = raw[pos + 8:pos + 64].split(b"\0", 1)[0].decode(
            "utf-8", "replace"
        )
        if name:
            imports.append({"symbol": name, "crc": crc})
    return imports


def parse_provider(path: Path) -> dict[str, int]:
    # Only names in __ksymtab_strings are considered externally exported.
    strings = run_readelf("-p", "__ksymtab_strings", str(path))
    exported_names = set()
    for line in strings.splitlines():
        m = re.match(r"\s*\[\s*[0-9a-fA-F]+\]\s+(.+?)\s*$", line)
        if m:
            exported_names.add(m.group(1))

    symbols = run_readelf("-Ws", str(path))
    crc_values: dict[str, int] = {}
    for line in symbols.splitlines():
        fields = line.split()
        # Num Value Size Type Bind Vis Ndx Name
        if len(fields) < 8 or not fields[0].rstrip(":").isdigit():
            continue
        name = fields[-1]
        if not name.startswith("__crc_"):
            continue
        try:
            crc_values[name[len("__crc_"):]] = int(fields[1], 16) & 0xFFFFFFFF
        except ValueError:
            continue
    return {name: crc for name, crc in crc_values.items() if name in exported_names}


def audit(kernel_symvers: Path, modules_dir: Path) -> dict:
    kernel = parse_symvers(kernel_symvers)
    module_paths = sorted(modules_dir.glob("*.ko"))
    if not module_paths:
        raise ValueError(f"No .ko files found directly inside {modules_dir}")

    providers: dict[str, list[dict]] = defaultdict(list)
    for path in module_paths:
        for symbol, crc in parse_provider(path).items():
            providers[symbol].append({"module": path.name, "crc": crc})

    module_results = []
    totals = defaultdict(int)
    for path in module_paths:
        imports = parse_imports(path)
        counts = defaultdict(int)
        details = []
        for item in imports:
            symbol, crc = item["symbol"], item["crc"]
            if symbol in kernel:
                if kernel[symbol] == crc:
                    status = "KERNEL_MATCH"
                else:
                    status = "KERNEL_CRC_MISMATCH"
            else:
                candidates = providers.get(symbol, [])
                if not candidates:
                    status = "UNRESOLVED"
                elif len(candidates) > 1:
                    matches = [p for p in candidates if p["crc"] == crc]
                    status = "VENDOR_MATCH" if len(matches) == 1 else "AMBIGUOUS_PROVIDER"
                    if not matches and all(p["crc"] != crc for p in candidates):
                        status = "VENDOR_CRC_MISMATCH"
                elif candidates[0]["crc"] == crc:
                    status = "VENDOR_MATCH"
                else:
                    status = "VENDOR_CRC_MISMATCH"
                details.append({
                    "symbol": symbol, "import_crc": f"{crc:08x}",
                    "providers": [
                        {"module": p["module"], "crc": f'{p["crc"]:08x}'}
                        for p in candidates
                    ],
                    "status": status,
                })
            counts[status] += 1
            totals[status] += 1
        module_results.append({
            "module": path.name,
            "imports": len(imports),
            "counts": dict(sorted(counts.items())),
            "non_kernel_details": details,
        })

    return {
        "kernel_symvers": str(kernel_symvers),
        "modules_dir": str(modules_dir),
        "provider_modules": [p.name for p in module_paths],
        "totals": dict(sorted(totals.items())),
        "modules": module_results,
        "limitations": [
            "Static ELF parsing only; no module was loaded.",
            "Provider detection requires both __ksymtab_strings names and __crc_<symbol> entries.",
            "Vendor module load order, symbol namespaces, licensing, vermagic, and runtime behavior require separate checks.",
            "This tool does not validate Samsung boot-chain acceptance or boot-image signatures."
        ]
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--symvers", required=True, type=Path,
                    help="Build #310 Module.symvers")
    ap.add_argument("--modules", required=True, type=Path,
                    help="Directory containing original vendor .ko files")
    ap.add_argument("--json", type=Path, default=Path("vendor-module-crc-audit.json"),
                    help="JSON report output path")
    args = ap.parse_args()

    result = audit(args.symvers, args.modules)
    args.json.write_text(json.dumps(result, indent=2) + "\n")
    print("Vendor module CRC/provider audit")
    for key, value in result["totals"].items():
        print(f"{key}: {value}")
    print(f"JSON: {args.json}")
    bad = sum(result["totals"].get(k, 0) for k in (
        "KERNEL_CRC_MISMATCH", "VENDOR_CRC_MISMATCH",
        "UNRESOLVED", "AMBIGUOUS_PROVIDER"
    ))
    if result["totals"].get("UNRESOLVED", 0):
        return 2
    if result["totals"].get("KERNEL_CRC_MISMATCH", 0) or result["totals"].get("VENDOR_CRC_MISMATCH", 0):
        return 3
    if result["totals"].get("AMBIGUOUS_PROVIDER", 0):
        return 4
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
