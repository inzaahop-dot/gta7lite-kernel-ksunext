# Build #310 generated module inventory and packaging boundary

Date: 2026-12-05  
Target: SM-T225 LTE / T225XXSBEYE4  
Source artifact: [GitHub Actions run #310](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47496650669)

## Purpose

Distinguish kernel-build `.ko` outputs from the tablet's stock vendor module set. A successful MODPOST and matching `vermagic` do not mean every generated module belongs in `/vendor/lib/modules` or is safe to load.

## Build #310 generated modules

The compile-only artifact contains these nine ARM64 modules:

- `sdhci-pltfm.ko`
- `sdhci.ko`
- `mt6359_battery.ko`
- `8250_of.ko`
- `dummy_hcd.ko`
- `trace_mmstat.ko`
- `tcp_htcp.ko`
- `tcp_westwood.ko`
- `mt6359-accdet.ko`

All nine passed static ELF-machine and exact kernel-release `vermagic` checks. This is not a runtime load test.

## Stock vendor module set

The separately supplied and audited stock vendor module archive contains exactly these ten modules and its corresponding `modules.load` metadata:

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

The intersection between the nine Build #310 outputs and the ten stock vendor modules is exactly **`trace_mmstat.ko`**. The other eight build outputs are not members of the audited stock vendor module set.

In particular, neither `mt6359_battery.ko` nor `mt6359-accdet.ko` appears in the stock vendor module directory, `modules.load`, or `modules.dep`.

## Duplicate-export warnings

Build #310 reports these duplicate exports in the extra MT6359 modules:

- `tpd_get_boot_mode` — `mt6359_battery.ko` and `vmlinux`
- `accdet_read_audio_res` — `mt6359-accdet.ko` and `vmlinux`
- `accdet_late_init` — `mt6359-accdet.ko` and `vmlinux`

These warnings are also present in the stock-config control build. They do not prove a stock runtime conflict because the two MT6359 modules are absent from the audited stock vendor module set and load list. They remain relevant if anyone proposes adding or loading those extra modules.

## Packaging decision

- Treat all nine `.ko` files as compile evidence only, not as a ready-to-install module bundle.
- Do not copy the eight non-stock outputs into the stock vendor module directory on the strength of this compile.
- Do not add either MT6359 module to a stock-matched module set without new device-specific evidence and a separate compatibility review.
- The stock vendor module ABI comparison for Build #310 is a separate PASS: 12,601 exports, no missing symbols, no CRC mismatches; see [the release gate report](T225_RELEASE_GATES_2026-12-05.md).

## Scope

This is a repository/artifact inventory only. No module was loaded on the tablet, no partition was modified, and no flashing or runtime compatibility is claimed. Overall disposition remains **HOLD — DO NOT FLASH**.