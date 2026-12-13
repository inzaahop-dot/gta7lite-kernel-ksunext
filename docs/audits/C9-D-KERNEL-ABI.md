# C9-D — kernel ABI parity against Samsung's own vendor modules

Date: 2026-12-13
Target release: `4.19.191-28847731-abT225XXSBEYE4`
Scope: static ELF/symbol-CRC comparison; no module was loaded, no device boot.

## Build-side ABI

| Artifact | Value |
|---|---|
| CI `Module.symvers` (KernelSU build) | 699,151 bytes, 12,601 rows, SHA-256 `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b` |
| CI `Module.symvers-stock-baseline` (KSU off) | byte-identical, same SHA-256 |
| `module_layout` CRC | `0xa6405d15` |
| Shared symbols with CRC mismatch | 0 |
| Stock symbols absent from KSU build | 0 |
| KSU-only exported symbols | 0 |

The CI audit files `stock-baseline-symvers-audit.txt` and
`stock-vs-kernelsu-symbol-crc-audit.txt` record these results. The KernelSU build and its
stock-config control therefore export an identical symbol/CRC table.

## Device-side ABI — modules from the AP vendor partition

Vendor modules were extracted read-only from the AP's `vendor` ext4 image
(`parts/vendor.img`, extracted by `lpunpack` from the verified `super.raw`; the module files
are not part of the kernel build):

| Module | Size | SHA-256 | vermagic | `__versions` entries | `module_layout` | CRC mismatches |
|---|---:|---|---|---:|---|---:|
| `bt_drv_connac1x.ko` | 88,840 | `3f92c049798ab6145a5001bbe5b8cad0fdde4b1df8b3f7299d56b7191f747bac` | `4.19.191-28847731-abT225XXSBEYE4 SMP preempt mod_unload modversions aarch64` | 105 | `0xa6405d15` | 0 |
| `met.ko` | 4,664 | `e70a403d07257fe6301154d220fedcfd2503f27ce16fc37d93b5f2988462f796` | same | 3 | `0xa6405d15` | 0 |
| `wlan_drv_gen4m.ko` | 5,847,408 | `c4b1357eeea31386fb367981ce7f6440e8bb533d5c8ecf8dedee52cfaca627f7` | same | 309 | `0xa6405d15` | 0 |
| `wmt_drv.ko` | 1,611,408 | `6bf69b5cc18de8071f923171df6a7e18f6d6390bb4a09095ab9cfb67d8d0a4b4` | same | 244 | `0xa6405d15` | 0 |

Total version entries checked: 661. CRC mismatches against the CI `Module.symvers`: **0**.
Every module's `__versions` entry for `module_layout` is `0xa6405d15`, matching the build.

Some entries are absent from `Module.symvers` because they are exported by other vendor
modules rather than `vmlinux` (for example `mtk_wcn_wmt_*`, `connsys_log_*`,
`wifi_reset_*`): 19 in `bt_drv_connac1x.ko`, 20 in `wlan_drv_gen4m.ko`, none in `met.ko`
and `wmt_drv.ko`. These are module-to-module dependencies, not ABI mismatches.

The modules loaded by stock are listed in `/lib/modules/modules.load`:
`trace_mmstat.ko`, `bt_drv_connac1x.ko`, `wmt_drv.ko`, `connfem.ko`,
`fmradio_drv_mt6631.ko`, `gps_drv.ko`, `wmt_chrdev_wifi.ko`, `wlan_drv_gen4m.ko`,
`fpsgo.ko`, `met.ko`.

The nine modules archived by the CI build are AArch64 with matching vermagic
(`module-preflight-summary.txt`, all PASS).

## Interpretation

Samsung's vendor modules were compiled against Samsung's signed stock kernel. Their symbol
version CRCs match the CI stock-config control build and the CI KernelSU build exactly.
Because the KernelSU build's `Module.symvers` is byte-identical to the control build, this
is direct static evidence that loading stock vendor modules against the KernelSU kernel is
ABI-compatible — far stronger than comparing two self-built kernels.

This does not prove runtime load, because no module was inserted and no target device boot
occurred.

## Result

**PASS (static ABI parity, including Samsung vendor modules); runtime load NOT TESTED.**
