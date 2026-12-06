# C15 — Build #346 exact module inventory audit

Date: 2026-12-06
Target: Samsung SM-T225 LTE / gta7lite / T225XXSBEYE4
Branch: `work/t225-beye4-lld-validation`
Workflow run: [Build #346](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47662096402)
Run ID: `47662096402`
Commit: `48650d173d359d6db8087c12e189bde95e51bd90`
Artifact ID: `15993974464`
Artifact: `t225-beye4-kernelsu-compile-only`
Artifact size: `47,125,215` bytes
Artifact SHA-256: `a92d6b7cfb1eddc8644309b9ce01c41f3179f3504ddbf2cc2dcedb2dd0e11a49`

## Executive result

**BUILD #346 MODULE INVENTORY: VERIFIED. STOCK VENDOR REPLACEMENT: NOT APPROVED.**

The Build #346 artifact ZIP was downloaded and checked locally. ZIP integrity test passed. It contains 215 entries and exactly nine `.ko` files. All nine carry the exact target kernel release in their embedded `vermagic` metadata.

The exact module set matches the previously documented Build #310 list. Its intersection with the separately audited ten-module stock vendor set is still only `trace_mmstat.ko`. This is now verified against the actual Build #346 artifact rather than inferred from the older build.

## Exact Build #346 module inventory

| Module path in artifact | Embedded vermagic |
|---|---|
| `modules/drivers/mmc/host/sdhci-pltfm.ko` | `4.19.191-28847731-abT225XXSBEYE4 SMP preempt mod_unload modversions aarch64` |
| `modules/drivers/mmc/host/sdhci.ko` | Same exact target string |
| `modules/drivers/usb/gadget/udc/dummy_hcd.ko` | Same exact target string |
| `modules/drivers/power/supply/mt6359_battery.ko` | Same exact target string |
| `modules/drivers/tty/serial/8250/8250_of.ko` | Same exact target string |
| `modules/kernel/trace/trace_mmstat.ko` | Same exact target string |
| `modules/net/ipv4/tcp_htcp.ko` | Same exact target string |
| `modules/net/ipv4/tcp_westwood.ko` | Same exact target string |
| `modules/sound/soc/codecs/mt6359-accdet.ko` | Same exact target string |

## Comparison with audited stock vendor set

Stock vendor modules:

- `trace_mmstat.ko`
- `bt_drv_connac1x.ko`
- `wmt_drv.ko`
- `connfem.ko`
- `fmradio_drv_mt6631.ko`
- `gps_drv.ko`
- `wmt_chrdev_wifi.ko`
- `wlan_drv_gen4m.ko`
- `fpsgo.ko`
- `met.ko`

Exact set comparison:

- Build #346 generated modules: 9
- Audited stock vendor modules: 10
- Intersection: 1 — `trace_mmstat.ko`
- Build-only modules: 8 — `8250_of.ko`, `dummy_hcd.ko`, `mt6359-accdet.ko`, `mt6359_battery.ko`, `sdhci-pltfm.ko`, `sdhci.ko`, `tcp_htcp.ko`, `tcp_westwood.ko`
- Stock-only modules: 9 — `bt_drv_connac1x.ko`, `connfem.ko`, `fmradio_drv_mt6631.ko`, `fpsgo.ko`, `gps_drv.ko`, `met.ko`, `wlan_drv_gen4m.ko`, `wmt_chrdev_wifi.ko`, `wmt_drv.ko`

This proves the generated module directory is not a replacement for the stock vendor module set. It does not prove that the build-only modules are inherently incompatible; it means this artifact provides no basis to install them as vendor replacements or add them to the stock load sequence.

## Packaging metadata and duplicate exports

The artifact contains `Module.symvers` and `Module.symvers-stock-baseline`. The SHA-256 of `Module.symvers` is:

`c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`

No `modules.dep` or `modules.load` file is present in the artifact. Therefore no Build #346 module dependency/load order is established by this artifact.

The artifact's duplicate-export warning file contains:

- `tpd_get_boot_mode` exported by `mt6359_battery` and previously by `vmlinux`
- `accdet_read_audio_res` exported by `mt6359-accdet` and previously by `vmlinux`
- `accdet_late_init` exported by `mt6359-accdet` and previously by `vmlinux`

These warnings were also recorded in the stock-control build evidence. They are retained as review items. The two MT6359 modules are not members of the audited stock vendor set.

## What this audit proves

- The downloaded ZIP passes its integrity test.
- The artifact SHA-256 matches the GitHub Actions artifact digest.
- The artifact contains exactly nine `.ko` files.
- All nine embedded `vermagic` values match the exact target release and ARM64 configuration string.
- The exact generated-vs-stock module set intersection is one file: `trace_mmstat.ko`.
- No `modules.dep` or `modules.load` file is included.
- The three duplicate-export warnings are present in the artifact.

## What this audit does not prove

- Runtime module loading on the tablet.
- Dependency resolution or correct load order on the tablet.
- That any of the eight build-only modules should be copied to `/vendor/lib/modules`.
- That the nine generated modules replace the stock vendor modules.
- Kernel bootability, Samsung bootloader acceptance, AVB acceptance, or recovery safety.
- KernelSU runtime initialization or hardware functionality.

## Updated decision

| Gate | Result |
|---|---|
| Build #346 ZIP integrity and digest | PASS |
| Exact nine-module inventory | PASS |
| Exact target vermagic for all nine | PASS |
| Build #346 vs stock vendor set | MISMATCH — one common module |
| Module dependency/load metadata in artifact | ABSENT |
| Duplicate-export warnings | PRESENT; review required |
| Runtime module load test | NOT TESTED |
| Vendor module replacement/installation | NOT APPROVED |

**Final status: BUILD #346 MODULE INVENTORY IS NOW VERIFIED; IT IS NOT A STOCK VENDOR MODULE BUNDLE. KEEP THE ARTIFACT COMPILE-ONLY. OVERALL PROJECT REMAINS HOLD.**
