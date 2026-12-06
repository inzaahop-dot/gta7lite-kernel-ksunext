# C71 — Exact Build #350 MT6359 Kconfig defaults and module provenance

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / T225XXSBEYE4 / MT6765  
Scope: read-only re-analysis of the already published Build #350 artifact. This report supersedes the unresolved Kconfig-provenance portion of C66/C68/C69 and qualifies the generic upstream-only C70 result. No source or device changes were made.

## Artifact identity

- GitHub Actions run: `47676527213`
- Artifact ID: `16000666249`
- Artifact ZIP SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`
- `pmic-linker-dependency-audit.txt` SHA-256: `7add06718d0c2b46b9aada85851df9b00fda7d57737b0e1c690abfc9bf24ce0b`
- `linker-pmic-source-audit.txt` SHA-256: `25d56c733318847df95b98f5c198f7124eabfe59b365e5f863dff6c4ad1fcb8d`

The artifact includes source-context excerpts with source paths and line numbers, the generated config, module metadata, and the previous PMIC linker audit. The original complete Kconfig/driver files are not separately included in this artifact, so this report treats the captured excerpts as build-artifact evidence, not as a separately authenticated source archive.

## 1. Exact target-build Kconfig excerpts

### Battery MT6359

Captured from `source/drivers/power/supply/Kconfig`, lines 675–684:

```Kconfig
config BATTERY_MT6359
        tristate "MT6359 fuel gauge support"
        depends on MFD_MT6397
        depends on NET
        default m
```

The same captured source excerpt shows `BATTERY_MT6357` also has `default m`, but the actual generated config sets MT6357 built-in and MT6359 modular.

The Build #350 config has:
- `CONFIG_MFD_MT6397=y`
- `CONFIG_NET=y`
- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_BATTERY_MT6359=m`

Thus the MT6359 battery module is explained by its own downstream Kconfig `default m` with its dependencies satisfied. It is not evidence that the tablet has an MT6359 PMIC.

### MT6359 ACCDET

Captured from `source/sound/soc/codecs/Kconfig`, lines 1364–1370:

```Kconfig
config SND_SOC_MT6359_ACCDET
        tristate "MediaTek MT6359 ACCDET driver"
        default m
```

The same source excerpt shows `SND_SOC_MT6357_ACCDET` also has `default m`. Build #350 config has:
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`
- `CONFIG_MTK_PMIC_WRAP=y`

The target downstream Kconfig's explicit `default m` explains why the MT6359 ACCDET module is built. The option is not selected by KernelSU; C65 already established stock-baseline and KSU PMIC config parity.

## 2. Makefile provenance

The captured Build #350 source excerpts show:

- `source/drivers/power/supply/Makefile` lines 40–41:
  - `CONFIG_BATTERY_MT6359` builds `mt6359_battery.o`.
  - The composite module includes the shared battery service/algorithm/daemon objects and `mt6359-gauge.o`.
- `source/sound/soc/codecs/Makefile` lines 395:
  - `CONFIG_SND_SOC_MT6359_ACCDET` builds `mt6359-accdet.o`.
- The same sound Makefile separately maps `CONFIG_SND_SOC_MT6357_ACCDET` to `mt6357-accdet.o`.

This explains the module names in the compile artifact without inferring that either module is required at runtime.

## 3. Module metadata and target binding

Build #350 module metadata records:

- `mt6359_battery.ko`:
  - module name: `mt6359_battery`
  - OF alias: `mediatek,mt6359-gauge`
  - SHA-256: `f097e58cf8ee48c85752972221cb95c92482cb553bd80a71c37da3815c106520`
- `mt6359-accdet.ko`:
  - module name: `mt6359_accdet`
  - description: `MT6359 ALSA SoC accdet driver`
  - SHA-256: `23fed7137957f428d12af340dcf6a3c4f03f878069c5a7ff9a0bc5d879436969`

The target stock-DTS audit identifies MT6357 PMIC nodes and the MT6357 ACCDET compatible. The audited stock vendor module set and load metadata do not contain either MT6359 module. The MT6359 battery alias is for `mediatek,mt6359-gauge`, not the target's MT6357 gauge compatible.

The Build #350 artifact also records duplicate exports:
- `tpd_get_boot_mode` from `mt6359_battery` and `vmlinux`;
- `accdet_read_audio_res` from `mt6359-accdet` and `vmlinux`;
- `accdet_late_init` from `mt6359-accdet` and `vmlinux`.

These are build-time warnings relevant to module inclusion, but do not prove a stock runtime failure because the modules are absent from the audited stock vendor load set.

## 4. Corrected interpretation of C70

C70 used a public upstream Kconfig snapshot as background and correctly warned that it was not the exact Samsung downstream tree. The Build #350 artifact contains the more relevant downstream Kconfig excerpts. Those excerpts explicitly declare `default m` for both MT6359 options.

Therefore:
- The exact captured target-build config values are explained by downstream `default m` entries.
- The generic upstream-only observation is not the final answer for this downstream source tree.
- The selection is not evidence of an MT6359 PMIC on the tablet and is not a KernelSU-specific change.
- The exact full source files are still not included as raw files, but the build artifact preserves their relevant source excerpts and line references.

## Disposition

**C71: PASS — Kconfig default provenance is resolved from the Build #350 downstream source excerpts.** Both MT6359 modules are built because their respective options default to `m`; their presence in compile output is not evidence of target runtime necessity.

Conservative disposition remains:
- Do not add `mt6359_battery.ko` or `mt6359-accdet.ko` to a stock-matched target module set based on compile success.
- Do not change PMIC config based only on this report; any config change would require a separately controlled source/config/build review.
- Keep the MT6357 target DTS and stock vendor module inventory as the target-specific reference.

**Overall project status remains HOLD / NO-GO.** AVB acceptance, verified recovery/rollback, and runtime validation on the exact tablet are still unproven. Build #350 remains compile-only evidence. No device-write operation was performed.
