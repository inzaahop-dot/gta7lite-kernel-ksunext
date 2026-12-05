# SM-T225 Build #310 — vendor module CRC audit result

**Date:** 2026-12-05  
**Target:** Samsung SM-T225 / gta7lite / T225XXSBEYE4  
**Tool:** `tools/vendor-module-crc-audit.py`  
**Input modules:** ten original stock vendor modules extracted from the target AP image  
**Kernel symbol database:** Build #310 `Module.symvers`

## Console result

The user ran the committed audit script against the extracted stock module directory and supplied this output:

```text
Vendor module CRC/provider audit
KERNEL_MATCH: 909
VENDOR_MATCH: 74
JSON: /data/data/com.termux/files/home/t225-vendor-module-crc-audit.json
```

## Interpretation

| Classification | Count | Meaning |
|---|---:|---|
| KERNEL_MATCH | 909 | Imported symbol CRC matched Build #310 `Module.symvers` |
| VENDOR_MATCH | 74 | Imported symbol CRC matched a candidate provider CRC found in the supplied vendor-module set |

No mismatch, unresolved, or ambiguous-provider classification appeared in the reported console summary.

This closes the earlier **candidate provider CRC mapping** for all 74 imports absent from kernel `Module.symvers`, according to the script's current static method.

## Important parser limitation

The current script intersects names in `__ksymtab_strings` with `__crc_<symbol>` metadata. It does **not yet fully decode each `__ksymtab` entry and its architecture-specific relocation** to prove that every candidate is a live export record. Therefore, the 74 results are strong static CRC/provider evidence, but they are not final proof of kernel module loader resolution.

The generated JSON file remains on the user's Termux device at:

`$HOME/t225-vendor-module-crc-audit.json`

It was not uploaded to this repository in this commit; the repository records the console summary only.

## Updated status

- Kernel symbol CRC comparison: **PASS — 909 matches, 0 mismatches reported**
- Vendor provider CRC candidate comparison: **PASS — 74 matches reported**
- Exact `__ksymtab` relocation/export-record verification: **PENDING**
- Full runtime module loading: **NOT TESTED**
- Device boot test: **NOT TESTED**
- Samsung boot-chain acceptance: **NOT ESTABLISHED**
- Installation approval: **HOLD — DO NOT FLASH**

## Next engineering task

Extend the parser to decode `__ksymtab` records and relocations, then re-run the audit with explicit per-import provider evidence. After that, verify module load order and the full runtime module inventory. This audit result does not authorize installing or flashing Build #310.

## Follow-up: exact export-record and full import audit

The user subsequently ran two independent Termux checks against the ten extracted stock modules and the Build #310 ZIP.

### Exact export-record/CRC pairing

A corrected parser paired the relocation to each __ksymtab_strings entry with its corresponding __kcrctab record by table slot. It returned:

```text
wmt_drv.ko:
Exports: 110 CRCs: 110
MATCH: 110
ERRORS: 0

wmt_chrdev_wifi.ko:
Exports: 18 CRCs: 18
MATCH: 18
ERRORS: 0

FINAL: PASS
```

This resolved the earlier false failure caused by the first script treating the relocation symbol .text as the export name for fw_log_wifi_write_log_to_file. The actual export name is obtained from the string-table relocation; the CRC record matches that name.

### Full ten-module import audit

The follow-up audit used the original ten stock vendor modules, their __versions sections, the Build #310 Module.symvers, and the export/CRC records parsed from the stock modules. User-provided console output:

```text
Kernel Module.symvers entries: 12601
Kernel CRC matches: 909
Kernel CRC mismatches: 0
Imports absent from Module.symvers: 74
Matched by vendor module exports: 74
Vendor CRC mismatches: 0
Unresolved imports: 0
Duplicate provider cases: 0
Export-table errors: 0
RESULT: PASS
```

Five stock modules emitted a readelf warning that __ksymtab_strings was absent and were parsed as having zero exports; the remaining parsed providers included 110 exports from wmt_drv.ko, 18 from wmt_chrdev_wifi.ko, and the other discovered exports from the relevant stock modules. The 74 imports absent from kernel Module.symvers all matched a provider export CRC with no duplicate provider reported.

### Interpretation and boundaries

- Static imported-symbol CRC audit: PASS — 983/983 imports accounted for (909 kernel + 74 stock-vendor providers).
- Provider export/CRC pairing: PASS for the parsed vendor export tables; the two principal provider modules independently passed 110/110 and 18/18.
- CRC mismatches: 0; unresolved imports: 0; duplicate providers: 0.
- The full audit script was run locally from Termux; this report records the user-supplied output. The local script itself has not yet been committed as a reproducible repository tool.
- This remains a static audit. It does not prove that modules load successfully at runtime, that module initialization/order and device-tree bindings work, that Wi-Fi/Bluetooth/GPS function on hardware, or that Samsung's boot chain accepts a resulting image.

## Updated status after follow-up

- Kernel Module.symvers CRC comparison: PASS — 909 matches, 0 mismatches
- Vendor provider export/CRC comparison: PASS — 74 matches, 0 mismatches
- Unresolved imports: 0
- Duplicate providers: 0
- Runtime module loading and hardware behavior: NOT TESTED
- Boot image integration/signing and boot-chain acceptance: NOT ESTABLISHED
- Installation approval: HOLD — DO NOT FLASH

