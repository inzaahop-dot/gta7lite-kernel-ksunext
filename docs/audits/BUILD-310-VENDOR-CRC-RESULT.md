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
