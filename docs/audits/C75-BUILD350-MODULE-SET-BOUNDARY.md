# C75 — Build #350 module inventory and stock-set boundary

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Source artifact: Build #350, GitHub Actions run `47676527213`, artifact ID `16000666249`  
Artifact SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`  
Scope: offline inspection of module metadata in the compile-only artifact and comparison with the previously audited stock vendor module inventory. No modules were loaded and no device or partition was modified.

## Result

**C75: PASS — Build #350 contains the same nine generated module paths recorded for Build #310. Only one of those nine overlaps the audited ten-module stock vendor set.**

The Build #350 compile artifact must not be treated as a replacement module bundle for the tablet. Static AArch64 and vermagic checks do not prove that a module is part of the stock load set, safe to load, or runtime-compatible.

## Build #350 module inventory

The artifact's `module-metadata-audit.txt` contains nine module records. The file is 24,897 bytes and has SHA-256:

`a884ce7cef7830f247146f419cc58ba21c6f3af218520f6e51ced42cb64ebd08`

| Module | SHA-256 |
|---|---|
| `sdhci-pltfm.ko` | `0eb9d0b4a4e8e1ab4bfae327661c96cde9d4a562bd6abef3e7b5691e33a184c4` |
| `sdhci.ko` | `730c4639b7d10ad32dba27aa04f5cc50f48d52309c5747006aee1fd286e7b858` |
| `mt6359_battery.ko` | `f097e58cf8ee48c85752972221cb95c92482cb553bd80a71c37da3815c106520` |
| `8250_of.ko` | `f27f03ce11289a98c693c99b1e9da98d75e160051a714fa72b6da77cc880fb1b` |
| `dummy_hcd.ko` | `4763832802712ecebb15dc48aaece2f07305687eb9a07e7ae483f2f6d6238a3e` |
| `trace_mmstat.ko` | `3f6aa6892e777c86f39a1829c40e6d5fabedcfaabe4a591d7edcd926e775650d` |
| `tcp_htcp.ko` | `4bd701cbd9e92176b70c7882c3f1c6569a8085103af234cdc1ea0e69e9206f68` |
| `tcp_westwood.ko` | `25a45dbf89a35abdac5d63868a31628963ca2954bcef9b3c166dae66693fc0f6` |
| `mt6359-accdet.ko` | `23fed7137957f428d12af340dcf6a3c4f03f878069c5a7ff9a0bc5d879436969` |

All nine records identify ELF64/AArch64 modules with the exact target release vermagic `4.19.191-28847731-abT225XXSBEYE4`. This is static metadata evidence only.

## Comparison with the audited stock vendor module set

The existing [Build #310 module-set audit](T225_BUILD310_MODULE_SET_AUDIT_2026-12-05.md) records the separately supplied stock vendor archive and its `modules.load` metadata as containing exactly ten modules:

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

The intersection is exactly one module: `trace_mmstat.ko`. The other eight Build #350 outputs are not members of that audited stock vendor set. This comparison reuses the already audited stock archive inventory; it does not claim that the Build #350 artifact contains a new copy of the stock vendor archive.

## MT6359 modules and duplicate exports

Build #350 contains:
- `mt6359_battery.ko`, OF alias `mediatek,mt6359-gauge`
- `mt6359-accdet.ko`

C71 establishes that the exact Build #350 downstream Kconfig defaults these options to modules when the relevant conditions are met. C67–C70 and the target DTS/MFD evidence separately show why compile-time presence must not be confused with proof of target PMIC selection or stock module membership.

The artifact's `duplicate-export-warnings.txt` is 332 bytes, SHA-256 `4c634c3f51840cb41ae10922240439f5cd60ecde459428a10590eb5307fee309`, and records:
- `tpd_get_boot_mode` exported by `mt6359_battery` and `vmlinux`;
- `accdet_read_audio_res` exported by `mt6359-accdet` and `vmlinux`;
- `accdet_late_init` exported by `mt6359-accdet` and `vmlinux`.

These warnings are compile/link evidence, not proof of a runtime failure. They are also not proof that the modules should be included or loaded. Since neither MT6359 module appears in the audited stock vendor module inventory, they remain excluded from any stock-matched module-set claim.

## Packaging boundary

- Treat all nine Build #350 modules as compile outputs, not as an installable module bundle.
- Do not copy the eight non-stock modules into the vendor module directory on the strength of vermagic or compile success.
- Do not add either MT6359 module to a stock-matched set without separate, device-specific evidence and a compatibility review.
- Do not infer runtime load order or dependencies from this module metadata report.
- No module was loaded on the SM-T225.

## Final disposition

**Build #350 module inventory: PASS — nine static module records verified.**  
**Overlap with audited stock vendor set: one module, `trace_mmstat.ko`.**  
**Installable module bundle: NOT APPROVED. Runtime loading: NOT TESTED.**

**Overall project remains HOLD / NO-GO — DO NOT FLASH.**
