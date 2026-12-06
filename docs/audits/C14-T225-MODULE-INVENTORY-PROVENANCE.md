# C14 — SM-T225 module inventory provenance and packaging boundary

Date: 2026-12-06
Target: SM-T225 LTE / gta7lite / T225XXSBEYE4
Branch: `work/t225-beye4-lld-validation`
Scope: reconcile existing module-set evidence with the current Build #346 compile-only baseline. Read-only repository audit; no module loading, device writes, packaging for installation, or boot attempt.

## Executive result

**MODULE PACKAGING: NOT APPROVED. BUILD #310 INVENTORY IS KNOWN; BUILD #346 INVENTORY PARITY IS NOT YET ESTABLISHED.**

The project already contains a detailed Build #310 module-set audit. It must not be silently treated as a Build #346 inventory. C13's broad statement that nine generated modules were checked is based on Build #333 static evidence, while the exact ten-module stock-vendor comparison located in the repository is specifically tied to Build #310. These are distinct evidence records and should remain separately attributed.

## Exact Build #310 inventory

The Build #310 compile-only artifact contains:

- `sdhci-pltfm.ko`
- `sdhci.ko`
- `mt6359_battery.ko`
- `8250_of.ko`
- `dummy_hcd.ko`
- `trace_mmstat.ko`
- `tcp_htcp.ko`
- `tcp_westwood.ko`
- `mt6359-accdet.ko`

The separately audited stock vendor archive contains:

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

The exact intersection is `trace_mmstat.ko`. The other eight Build #310 outputs are not members of that audited stock vendor directory. The two MT6359 modules are absent from the audited stock vendor directory, `modules.load`, and `modules.dep`.

This is a set-membership finding, not proof that the eight other modules are intrinsically incompatible or useless. It means they are not justified as replacements or additions to the stock vendor module bundle by this evidence.

## Duplicate-export warnings

Build #310 reports:

- `tpd_get_boot_mode`: `mt6359_battery.ko` and `vmlinux`
- `accdet_read_audio_res`: `mt6359-accdet.ko` and `vmlinux`
- `accdet_late_init`: `mt6359-accdet.ko` and `vmlinux`

The same warnings appear in the stock-config control build. Because the two MT6359 modules are absent from the audited stock vendor set and load metadata, these warnings do not establish an existing stock runtime conflict. They remain relevant if a future proposal includes either module.

## What is and is not proven for Build #346

The repository's current baseline identifies Build #346 as the latest repeat-confirmed compile-only build. Its primary kernel and Device Tree outputs match Build #345.

The evidence inspected for this C14 review does **not** include a verified extraction of the Build #346 artifact's complete `.ko` inventory and a fresh comparison against the same stock vendor archive. Therefore:

- Do not claim that Build #346 contains exactly the nine Build #310 modules.
- Do not claim that Build #346 has the same stock-vendor intersection as Build #310.
- Do not infer module runtime loading or installability from a successful compile, MODPOST, ELF architecture, or vermagic.
- Do not use the Build #310 inventory as an installation manifest for Build #346.

The Build #333 static audit separately reports nine generated ARM64 modules passing ELF/vermagic checks. That supports static preflight for that build record only; it does not replace a Build #346 artifact inventory.

## ABI is a separate gate

The project records a stock-control comparison with 12,601 exports, no missing exports, no shared CRC mismatches, and byte-identical `module_layout` type data. This is a kernel/module ABI comparison against the workflow-prepared control, not a module-set membership test and not a runtime load test.

A module can have matching vermagic and compatible symbol CRCs while still being absent from the stock vendor set, not selected by `modules.load`, or dependent on platform/runtime conditions not established by static checks.

## Required next evidence

Before revising the module packaging decision, obtain the Build #346 artifact's exact `.ko` path/name inventory and compare it with the already audited stock vendor archive and its metadata. Record:

1. Build #346 run ID, commit SHA, artifact ID, and artifact SHA-256.
2. Every `.ko` path and module filename in the artifact.
3. Exact intersection and differences against the ten stock vendor modules.
4. Whether Build #346 contains `modules.load` / `modules.dep` and whether these are stock inputs or build outputs.
5. ELF architecture and exact vermagic for each module.
6. Any duplicate-export or unresolved-symbol warnings from that exact build.

Do not load modules on the tablet or create an installable vendor module bundle as part of this audit.

## Updated disposition

| Item | Status |
|---|---|
| Build #310 generated module list | Known |
| Build #310 vs stock vendor set | One common module: `trace_mmstat.ko` |
| Build #310 MT6359 extras | Not in audited stock vendor set/load metadata |
| Build #333 nine-module static preflight | Reported PASS; exact inventory not reconciled here |
| Build #346 exact module inventory | OPEN |
| Build #346 vs stock vendor set | OPEN |
| ABI comparison evidence | PASS in recorded stock-control comparison; not runtime |
| Runtime module loading | NOT TESTED |
| Vendor module replacement/installation | NOT APPROVED |

**Final status: MODULE ABI STATIC EVIDENCE EXISTS; BUILD #310 MODULE SET IS NOT A STOCK VENDOR REPLACEMENT; BUILD #346 MODULE INVENTORY MUST BE VERIFIED BEFORE ANY PACKAGING CONCLUSION; HOLD.**
