# C10 — ABI completion: full `.ko` inventory from the target AP

Date: 2026-12-13
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4, MT6765, Linux 4.19.191, ARM64
Scope: read-only ABI inventory of every `.ko` found in the AP logical partitions; no module was loaded, no device boot occurred.

## Method

- The AP `super.img.lz4` was decoded (`lz4 -d` → `simg2img`) and the five LP partitions were extracted read-only with `lpunpack` into `parts/`.
- Every partition image was walked with `debugfs ls -p` recursion to enumerate all `.ko` files; `.ko` files were dumped with `debugfs dump` into a scratch directory.
- ELF identity (class/machine/type) was read with `file` / `readelf -h`.
- `__versions` and `.modinfo` (vermagic) were extracted with `objcopy --dump-section` on temporary copies (objcopy must not be pointed at the original files).
- Symbol CRCs were compared with the CI `Module.symvers` (12,601 entries) and the CI stock-baseline `Module.symvers` (byte-identical).

## Full `.ko` inventory

All `.ko` files found in the five AP partitions (system, vendor, odm, product, system_ext):

| Module | Partition path | Size | SHA-256 | ELF | vermagic | __versions | matched | CRC mismatch | absent | module_layout |
|---|---|---|---|---|---|---|---|---|---|---|
| `bt_drv_connac1x.ko` | vendor `/lib/modules` | 88,840 | `3f92c049798ab6145a5001bbe5b8cad0fdde4b1df8b3f7299d56b7191f747bac` | ELF64 AArch64 REL | `4.19.191-28847731-abT225XXSBEYE4 SMP preempt mod_unload modversions aarch64` | 105 | 86 | 0 | 19 | 0xa6405d15 |
| `connfem.ko` | vendor `/lib/modules` | 66,088 | `e15b89bf4857b756068ccf9b6bde64eff24d3622bb6d26276f6596a9327312b2` | ELF64 AArch64 REL | same | 51 | 51 | 0 | 0 | 0xa6405d15 |
| `fmradio_drv_mt6631.ko` | vendor `/lib/modules` | 403,896 | `7038ed4950c934eaf3828bedc0ea5b19209d4afa2e1d4e2c29ad0fedda687d13` | ELF64 AArch64 REL | same | 97 | 89 | 0 | 8 | 0xa6405d15 |
| `fpsgo.ko` | vendor `/lib/modules` | 7,432 | `6a93ac7feb56063c3cef8a27297ee7199242d1223cee83045d1e78f0c4fb540c` | ELF64 AArch64 REL | same | 3 | 3 | 0 | 0 | 0xa6405d15 |
| `gps_drv.ko` | vendor `/lib/modules` | 69,240 | `6136f432595b0708ba9d483212fa3021a8d6f9933431c05cf26c154e1b18dccb` | ELF64 AArch64 REL | same | 74 | 54 | 0 | 20 | 0xa6405d15 |
| `met.ko` | vendor `/lib/modules` | 4,664 | `e70a403d07257fe6301154d220fedcfd2503f27ce16fc37d93b5f2988462f796` | ELF64 AArch64 REL | same | 3 | 3 | 0 | 0 | 0xa6405d15 |
| `trace_mmstat.ko` | vendor `/lib/modules` | 30,688 | `d44186c32e4977fd75d0949264c35c57e9125069c1ba24a65f088fcac2a51f02` | ELF64 AArch64 REL | same | 53 | 53 | 0 | 0 | 0xa6405d15 |
| `wlan_drv_gen4m.ko` | vendor `/lib/modules` | 5,847,408 | `c4b1357eeea31386fb367981ce7f6440e8bb533d5c8ecf8dedee52cfaca627f7` | ELF64 AArch64 REL | same | 309 | 289 | 0 | 20 | 0xa6405d15 |
| `wmt_chrdev_wifi.ko` | vendor `/lib/modules` | 77,520 | `50397f375b50cb34da665580ffdb83be3e4f5f7c4baab9fd78763105e5dc50ed` | ELF64 AArch64 REL | same | 44 | 37 | 0 | 7 | 0xa6405d15 |
| `wmt_drv.ko` | vendor `/lib/modules` | 1,611,408 | `6bf69b5cc18de8071f923171df6a7e18f6d6390bb4a09095ab9cfb67d8d0a4b4` | ELF64 AArch64 REL | same | 244 | 244 | 0 | 0 | 0xa6405d15 |

Totals: **10 modules**, **983 `__versions` entries**, **909 CRC matches**, **0 CRC mismatches**, **74 absent entries**.

## Grouping

- **matching**: all 10 modules (ELF AArch64, target vermagic present, `__versions` present, all present entries match CI `Module.symvers`, all `module_layout=0xa6405d15`).
- **mismatching**: none (0 CRC mismatches across all 983 entries).
- **no `__versions`**: none (every module has a well-formed `__versions` section; total size divisible by 64).
- **no vermagic**: none.
- **malformed**: none.
- **unsupported** (non-AArch64 ELF): none.

## Absent entries are not mismatches

The 74 absent `__versions` entries (42 unique symbol names, e.g. `connsys_log_*` from `wmt_drv.ko`, `mtk_wcn_wmt_*` from `wmt_drv.ko`, `wifi_reset_*` from `wmt_chrdev_wifi.ko`, `register_*`/`get_low_latency_mode`/`get_wifi_standalone_log_mode` from `wmt_chrdev_wifi.ko`) are exported by *other* modules in the same set, not by `vmlinux`. Each absent symbol was confirmed to appear in the `__ksymtab_strings` of a provider module in the inventory. They are therefore module-to-module dependencies, not ABI mismatches.

## Limitations

- Only the vendor partition contained `.ko` files; system, odm, product and system_ext contain no `.ko` files (0 found by recursive `debugfs ls -p` walk).
- Static CRC agreement does not prove runtime module loading.

## Result

**PASS (full ABI completion, static).**

C9 had checked only 4 modules (661 `__versions` entries); C10 checks all 10 AP vendor modules (983 entries) with the same 0 CRC mismatches and identical `module_layout=0xa6405d15`.
