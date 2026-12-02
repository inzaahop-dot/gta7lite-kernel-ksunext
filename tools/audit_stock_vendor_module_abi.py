#!/usr/bin/env python3
"""Audit stock ARM64 .ko __versions against kernel and supplied vendor-module exports.

Targeted at the SM-T225 BEYE4 Linux 4.19 module ABI. Requires readelf and
llvm-objcopy (or objcopy). Read-only: never loads or modifies kernel modules.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
import subprocess
import tempfile
from pathlib import Path


def run(args: list[str]) -> str:
    p = subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE)
    return p.stdout


def read_versions(module: Path, objcopy: str, temp: Path) -> list[tuple[str, int]]:
    section = temp / (module.name + ".versions")
    run([objcopy, "--dump-section", f"__versions={section}", str(module)])
    data = section.read_bytes()
    # 64-bit ARM Linux 4.19: unsigned long CRC (8 bytes) + 56-byte name.
    if len(data) % 64:
        raise ValueError(f"{module.name}: __versions size {len(data)} is not a multiple of 64")
    rows = []
    for off in range(0, len(data), 64):
        crc = struct.unpack_from("<Q", data, off)[0] & 0xffffffff
        name = data[off + 8:off + 64].split(b"\0", 1)[0].decode("ascii", "strict")
        if name:
            rows.append((name, crc))
    return rows


def read_vendor_exports(module: Path, readelf: str) -> dict[str, int]:
    output = run([readelf, "-rW", str(module)])
    in_kcrctab = False
    exports: dict[str, int] = {}
    for line in output.splitlines():
        if line.startswith("Relocation section "):
            in_kcrctab = "rela___kcrctab" in line
            continue
        if not in_kcrctab:
            continue
        match = re.search(r"([0-9a-fA-F]{16})\s+__crc_(\S+)\s+\+\s+0$", line)
        if match:
            name = match.group(2)
            crc = int(match.group(1), 16) & 0xffffffff
            if name in exports and exports[name] != crc:
                raise ValueError(f"{module.name}: conflicting CRCs for exported symbol {name}")
            exports[name] = crc
    return exports


def read_modinfo(module: Path, readelf: str) -> list[str]:
    output = run([readelf, "-p", ".modinfo", str(module)])
    return [m.group(1) for line in output.splitlines()
            if (m := re.search(r"\]\s*(.+)$", line))]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modules-dir", required=True, type=Path)
    parser.add_argument("--module-symvers", required=True, type=Path)
    parser.add_argument("--modules-load", type=Path)
    parser.add_argument("--expected-release", default="4.19.191-28847731-abT225XXSBEYE4")
    parser.add_argument("--expected-module-layout-crc", default="0xa6405d15")
    parser.add_argument("--readelf", default="readelf")
    parser.add_argument("--objcopy", default="llvm-objcopy")
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    symvers: dict[str, int] = {}
    for line in args.module_symvers.read_text().splitlines():
        fields = line.split()
        if len(fields) >= 2:
            symvers[fields[1]] = int(fields[0], 16)

    modules = sorted(args.modules_dir.glob("*.ko"))
    if args.modules_load and args.modules_load.exists():
        requested = [x.strip().removesuffix(".ko") + ".ko"
                     for x in args.modules_load.read_text().splitlines()
                     if x.strip() and not x.strip().startswith("#")]
        missing_files = sorted(set(requested) - {m.name for m in modules})
    else:
        requested = [m.name for m in modules]
        missing_files = []

    with tempfile.TemporaryDirectory(prefix="t225-abi-") as tmp:
        temp = Path(tmp)
        imports: dict[str, list[tuple[str, int]]] = {}
        exports: dict[str, int] = {}
        module_info: dict[str, dict[str, object]] = {}
        for module in modules:
            rows = read_versions(module, args.objcopy, temp)
            imports[module.name] = rows
            for name, crc in read_vendor_exports(module, args.readelf).items():
                if name in exports and exports[name] != crc:
                    raise ValueError(f"conflicting vendor export CRC for {name}")
                exports[name] = crc
            info = read_modinfo(module, args.readelf)
            vermagic = next((x.split("=", 1)[1] for x in info if x.startswith("vermagic=")), "")
            module_info[module.name] = {
                "vermagic": vermagic,
                "release_match": vermagic.startswith(args.expected_release + " "),
                "import_count": len(rows),
                "module_layout_crc": next((f"0x{crc:08x}" for n, crc in rows if n == "module_layout"), None),
            }

    kernel_imports = vendor_imports = kernel_mismatches = vendor_mismatches = 0
    unresolved = []
    mismatch_details = []
    for module, rows in imports.items():
        for name, crc in rows:
            if name in symvers:
                kernel_imports += 1
                if symvers[name] != crc:
                    kernel_mismatches += 1
                    mismatch_details.append({
                        "module": module, "symbol": name,
                        "module_crc": f"0x{crc:08x}",
                        "kernel_crc": f"0x{symvers[name]:08x}",
                        "provider": "kernel",
                    })
            elif name in exports:
                vendor_imports += 1
                if exports[name] != crc:
                    vendor_mismatches += 1
                    mismatch_details.append({
                        "module": module, "symbol": name,
                        "module_crc": f"0x{crc:08x}",
                        "provider_crc": f"0x{exports[name]:08x}",
                        "provider": "vendor-module",
                    })
            else:
                unresolved.append({"module": module, "symbol": name, "crc": f"0x{crc:08x}"})

    release_mismatches = [m for m, info in module_info.items() if not info["release_match"]]
    expected_layout = int(args.expected_module_layout_crc, 16)
    module_layout_mismatches = [
        {"module": m, "actual": info["module_layout_crc"], "expected": f"0x{expected_layout:08x}"}
        for m, info in module_info.items()
        if info["module_layout_crc"] != f"0x{expected_layout:08x}"
    ]
    report = {
        "target": "SM-T225 LTE / T225XXSBEYE4 / Linux 4.19.191",
        "modules_found": len(modules),
        "modules_load_entries": len(requested),
        "modules_load_missing_files": missing_files,
        "module_details": module_info,
        "kernel_symvers_entries": len(symvers),
        "vendor_exported_symbols": len(exports),
        "total_module_symbol_imports": sum(len(x) for x in imports.values()),
        "kernel_symbol_imports": kernel_imports,
        "kernel_crc_mismatches": kernel_mismatches,
        "vendor_symbol_imports": vendor_imports,
        "vendor_crc_mismatches": vendor_mismatches,
        "unresolved_imports": unresolved,
        "mismatch_details": mismatch_details,
        "release_mismatches": release_mismatches,
        "module_layout_mismatches": module_layout_mismatches,
        "result": "PASS" if not (missing_files or kernel_mismatches or vendor_mismatches
                                  or unresolved or release_mismatches or module_layout_mismatches) else "FAIL",
        "scope": "Checks supplied modules only; does not prove runtime module loading or cover modules absent from the supplied set.",
    }
    rendered = json.dumps(report, indent=2) + "\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered)
    print(rendered, end="")
    return 0 if report["result"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
