# C68 — MT6359 battery/ACCDET MFD binding check

Date: 2026-12-06  
Target: Samsung SM-T225 LTE / T225XXSBEYE4 / MT6765  
Scope: read-only analysis of the pinned source snapshot already used by C27, with comparison to target DTS and generated-module inventory. No device operation.

## Source snapshot

Input: C27 artifact `c27-exact-pmic-source-snapshot`, GitHub Actions run 47681610143, artifact ID 16001117537. The artifact contains the exact source excerpts and SHA-256 manifest for the pinned Samsung OSRC release-13155 mirror inputs.

Relevant file hashes:
- `drivers/mfd/mt6397-core.c`: `ab0953f7e7817197ca59dbacafb25f47de8330f6f19c692f3e0b53ddfa720fc8`
- `arch/arm64/boot/dts/mediatek/mt6357.dtsi`: `393ff44ba08344dd6f658b6738b6b52ad911dd20a747b70f5e3845aa87d3522a`
- `arch/arm64/boot/dts/mediatek/mt6765.dts`: `62a9144cc0de6a83fe51104814d065512e9d9ee69b7d262f4d6a164e7b587e93`

The artifact is a selected source snapshot, not the complete kernel source tree. It does not contain the battery/ACCDET driver source files or their Kconfig/Makefile definitions.

## 1. Target ACCDET binding

The target `mt6357.dtsi` defines the PMIC child:
- compatible: `mediatek,mt6357-accdet`
- node label: `pmic_accdet`
- status: `okay`
- it references the MT6357 PMIC EFUSE provider and PMIC AUXADC.

This is an explicit MT6357 ACCDET device-tree binding.

## 2. MFD core selects chip-specific child tables

In `drivers/mfd/mt6397-core.c`, the MFD probe reads the PMIC chip ID and creates a chip-specific child-device table:

- `MT6357_CHIP_ID` → `mt6357_devs`
- `MT6358_CHIP_ID` → `mt6358_devs`
- `MT6359_CHIP_ID` → `mt6359_devs`

The MT6357 table contains:
- `mt635x-accdet` with OF compatible `mediatek,mt6357-accdet`
- MT6357 AUXADC, EFUSE, regulator, battery-OC throttling, gauge, RTC and sound children.

The MT6359 table instead contains:
- `mt635x-accdet` with OF compatible `mediatek,mt6359-accdet`
- MT6359-specific AUXADC, EFUSE, regulator, gauge, battery-OC throttling and sound children.

This is a chip-ID-gated distinction, not a generic selection of both PMIC child tables.

## 3. Meaning for the generated MT6359 ACCDET module

The Build #310 artifact inventory includes `mt6359-accdet.ko`, but the audited target DTS advertises `mediatek,mt6357-accdet`, and the MT6357 MFD child table creates the MT6357-compatible ACCDET child.

Therefore, the presence of `mt6359-accdet.ko` in the compile output is **not evidence that it is the target ACCDET driver**. The static evidence instead points to the MT6357-compatible ACCDET path for this target.

Caution: the ACCDET driver source file itself is not in the C27 selected snapshot. This report therefore does not independently inspect the exact OF match table inside the generated MT6359 module. The conclusion is based on the target DTS and MFD child-table selection.

## 4. Meaning for the generated MT6359 battery module

The Build #310 inventory also includes `mt6359_battery.ko`. The MT6357 MFD table includes MT6357 gauge and battery-over-current-throttling children, while the MT6359 MFD table has its own MT6359 gauge and battery-over-current-throttling children.

However, the C27 artifact does not include the MT6359 battery driver source or its binding/Kconfig. The exact OF match table, module alias, and any alternate platform-device creation path for `mt6359_battery.ko` therefore remain unverified.

The current evidence does not justify adding that module to the target stock module set, nor does it justify changing the kernel configuration.

## 5. Relation to the stock vendor module inventory

The Build #310 stock-module audit found that neither `mt6359_battery.ko` nor `mt6359-accdet.ko` appears in the audited stock vendor module directory, `modules.load`, or `modules.dep`. The generated modules also had duplicate-export warnings:
- `tpd_get_boot_mode`
- `accdet_read_audio_res`
- `accdet_late_init`

Those findings reinforce that compile success is not a reason to package or load the two MT6359 modules. This report does not claim that their mere presence in the build output causes a boot failure.

## Result

**C68: PARTIAL PASS — MT6359 ACCDET is not the DTS/MFD-selected ACCDET path for the audited MT6357 target. MT6359 battery module binding remains unresolved.**

Next source evidence needed to close the remaining gap:
- exact `drivers/power/supply` or vendor battery driver source producing `mt6359_battery.ko`;
- exact ACCDET driver source producing `mt6359-accdet.ko`;
- corresponding Kconfig and Makefile entries;
- full source revision identity for those files and any alternate platform-device creation/load path.

No configuration change is recommended from this partial audit.

**Overall project status remains HOLD / NO-GO.** Runtime PMIC/charging/audio behavior, AVB acceptance, and verified recovery/rollback remain unproven. Build artifacts remain compile-only. No device-write operation was performed.
