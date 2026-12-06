# C66 — MT6359 Kconfig provenance and target-selection review

Date: 2026-12-06  
Target: Samsung SM-T225 LTE / T225XXSBEYE4 / MT6765  
Scope: static review of published configuration evidence and the previously recorded build/module audit. No device operation.

## Question

Why do the compile-only artifacts contain MT6359 battery and ACCDET modules when the audited SM-T225 stock device tree and stock vendor module inventory point to MT6357?

## Evidence available

### 1. Target board evidence

The C61 stock-DTS audit found:
- Main PMIC EFUSE compatible: `mediatek,mt6357-efuse`.
- PMIC node is under the MT6765 PWRAP provider.
- The separate SoC devinfo EFUSE node is `mediatek,devinfo`.
- No MT6359 PMIC EFUSE compatible was found in the target stock base DTS.
- The target DTBO itself contains no EFUSE node; applying it did not alter the base PMIC EFUSE chain.

This is evidence for the audited target device-tree description, not a complete runtime inventory of every PMIC-related function.

### 2. Stock vendor module inventory

The Build #310 module-set audit lists ten stock vendor modules and the corresponding `modules.load` metadata. The intersection with the nine generated Build #310 modules is only `trace_mmstat.ko`.

Neither `mt6359_battery.ko` nor `mt6359-accdet.ko` appears in the audited stock vendor module directory, `modules.load`, or `modules.dep`.

The same audit records duplicate exports:
- `tpd_get_boot_mode`: `mt6359_battery.ko` and `vmlinux`.
- `accdet_read_audio_res`: `mt6359-accdet.ko` and `vmlinux`.
- `accdet_late_init`: `mt6359-accdet.ko` and `vmlinux`.

These are reasons not to assume the extra modules belong in the target module set. They do not prove a normal boot failure because the modules are absent from the audited stock load set.

### 3. Build configuration parity

C65 compared the actual published #310 and #350 artifacts. The following configuration files were byte-identical across both builds:
- `kernel-config`
- `kernel-config-ksu`
- `kernel-config-stock-baseline`

The PMIC-related settings are therefore unchanged between those two builds. The recorded values include:
- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_CHARGER_TYPE_MT6357=y`
- `CONFIG_REGULATOR_MT6357=y`
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`
- `CONFIG_MT6359_EFUSE=y`
- `CONFIG_MTK_PMIC_WRAP=y`
- `CONFIG_MTK_PMIC_CHIP_MT6357` and the listed MT635x selector symbols are unset.

The stock-baseline and KSU configuration files have matching PMIC values. The observed MT6359 selections are not a KernelSU-specific delta.

## What this establishes

1. MT6359 battery and ACCDET are selected as modules in both audited compile-only configurations.
2. Those modules are not part of the audited stock vendor module set or its load metadata.
3. The target stock DTS evidence identifies an MT6357 PMIC EFUSE node and a separate SoC devinfo EFUSE node.
4. The MT6359 module selections do not by themselves establish that the SM-T225 board uses an MT6359 PMIC, nor that these modules are required by the target.
5. The repeated settings across the stock-baseline and KSU configs indicate the selection is inherited from the captured configuration/build inputs, not introduced by the KernelSU patch.

## What remains unproven / blocker

The full Samsung kernel source tree and exact source revision used by the artifacts are not available in the repository snapshot inspected for this audit. The repository tree contains audit documents and config evidence, but not the complete MTK PMIC Kconfig/Makefile/driver source chain needed to independently prove the precise Kconfig default/select/dependency path for:
- `CONFIG_BATTERY_MT6359`
- `CONFIG_SND_SOC_MT6359_ACCDET`
- `CONFIG_MT6359_EFUSE`

Earlier C23 notes attributed the module selections to generic Kconfig defaults. This audit preserves that as a prior finding, but cannot independently re-derive it from the exact Kconfig source files here. A config value alone cannot identify which Kconfig statement selected it.

Also not established:
- whether any non-stock code path requests these modules on the exact BEYE4 firmware;
- whether the MT6359 EFUSE option has a consumer on this target;
- runtime PMIC, battery, charging, audio/ACCDET or EFUSE behavior.

## Disposition

**C66: PARTIAL / BLOCKED — target mismatch evidence is strong, exact Kconfig provenance is not independently reproduced from source.**

Conservative static disposition:
- Keep the audited stock MT6357 configuration as the reference.
- Do not add `mt6359_battery.ko` or `mt6359-accdet.ko` to a stock-matched module set based only on successful compilation.
- Do not change or disable PMIC options solely from this report; that requires exact source-level dependency analysis and a controlled compile-only comparison.
- Treat `CONFIG_MT6359_EFUSE=y` separately from the two MT6359 modules; it is not proof of target PMIC selection.

**Overall project status remains HOLD / NO-GO.** No runtime compatibility, AVB acceptance, or verified recovery proof is added by this static audit. The artifacts remain compile-only, not installation-ready. No device-write operation was performed.
