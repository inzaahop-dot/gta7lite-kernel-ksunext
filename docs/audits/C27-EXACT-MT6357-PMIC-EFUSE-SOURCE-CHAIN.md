# C27 — Exact MT6357 PMIC EFUSE source-chain audit

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225, firmware lineage T225XXSBEYE4  
Scope: read-only inspection of the exact assembled Samsung OSRC release-13155 mirror source inputs used by the BEYE4 source workflow. No device operation, kernel configuration change, build, signing, packaging or deployment.

## 1. Source provenance and artifact

GitHub Actions run: [47681610143](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47681610143) — success.  
Artifact: `c27-exact-pmic-source-snapshot` (ID `16001117537`, 70,851 bytes).

The workflow verified both archive hashes before extracting the source tree:

| Input | SHA-256 |
|---|---|
| `SM-T220_14_Opensource.zip` | `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806` |
| `SM-T225_T225N_T227_14_Opensource_dts.zip` | `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634` |

Trust limitation: archive bytes are retrieved from the Internet Archive mirror associated with Samsung OSRC release 13155. The SHA-256 values pin the bytes and prove integrity relative to those pins; they are not Samsung-authenticated signatures.

The uploaded artifact contains 15 exact source/binding files and their SHA-256 manifest. Relevant file hashes:

| File | SHA-256 |
|---|---|
| `drivers/nvmem/mt6359-efuse.c` | `eab549f14fa4e331d7e3348392be32167e4c662d841236b57e5e77ed68c9a42d` |
| `drivers/mfd/mt6397-core.c` | `ab0953f7e7817197ca59dbacafb25f47de8330f6f19c692f3e0b53ddfa720fc8` |
| `arch/arm64/boot/dts/mediatek/mt6357.dtsi` | `393ff44ba08344dd6f658b6738b6b52ad911dd20a747b70f5e3845aa87d3522a` |
| `arch/arm64/boot/dts/mediatek/mt6765.dts` | `62a9144cc0de6a83fe51104814d065512e9d9ee69b7d262f4d6a164e7b587e93` |

## 2. Exact device-tree match

The assembled MT6765 DTS defines:

- `pwrap@1000d000` with compatible `mediatek,mt6765-pwrap`, register range `0x1000d000/0x1000`, and three named clocks.
- Child `main_pmic` with compatible `mediatek,mt6357`.
- The included `mt6357.dtsi` defines `pmic_efuse` with compatible `mediatek,mt6357-efuse`.

The exact recovered stock FDT audit (C25/C26) independently found the same `mediatek,mt6357-efuse` compatible under the MT6357 PMIC hierarchy. No `mediatek,mt6359-efuse` compatible was found in the target tree.

## 3. Driver binding and parent regmap chain

The source closes the main uncertainty left open by C26:

1. `mt6397_probe()` in `drivers/mfd/mt6397-core.c` obtains the PMIC regmap from its parent using `dev_get_regmap(pdev->dev.parent, NULL)`. If absent, it returns `-ENODEV`.
2. The MFD core reads the PMIC chip ID and, for `MT6357_CHIP_ID`, calls `devm_mfd_add_devices()` with the `mt6357_devs` table.
3. That table contains an MFD child whose `of_compatible` is `mediatek,mt6357-efuse`. This creates the platform child corresponding to the `pmic_efuse` DT node.
4. The EFUSE driver's `mt6359_efuse_probe()` obtains the parent MFD driver's `struct mt6397_chip` via `dev_get_drvdata(pdev->dev.parent)`, then uses `chip->regmap`. It does not need its own DT `reg` property.
5. The driver's OF match table explicitly maps `mediatek,mt6357-efuse` to `mt6357_efuse_data`, with MT6357-specific OTP base and clock-gating register offsets. The MT6359 compatible selects a separate data table.
6. On successful probe, the driver registers a read-only NVMEM provider with stride 2, word size 2, and size `128 * 2` bytes.

Therefore, the absence of a `reg` property on the PMIC EFUSE child is expected in this implementation: register access is inherited through the parent PMIC MFD regmap, which in turn receives the regmap from the PMIC Wrapper parent.

## 4. Kconfig and build interpretation

- `CONFIG_MT6359_EFUSE` is a tristate option depending on `MFD_MT6397` (or COMPILE_TEST).
- Its Makefile entry builds `nvmem-mt6359-efuse.o` from `mt6359-efuse.o`.
- Despite the historical driver/config name, the single driver supports both MT6357 and MT6359 through its OF match table.
- Build #350 has `CONFIG_MT6359_EFUSE=y` and lists `kernel/drivers/nvmem/nvmem-mt6359-efuse.ko` in `modules.builtin`. This is a built-in driver, not a separately loadable module.
- The same option is present in the stock-baseline config; this is inherited stock configuration, not a KernelSU-specific change.

This is a strong static explanation for why the target MT6357 EFUSE node is served by the driver compiled under the apparently MT6359-named Kconfig option. Do not disable the option solely because the target PMIC is MT6357.

## 5. Boundaries and remaining checks

This audit establishes source-level binding and data flow, not runtime success. It does not prove that the target boot completed the MFD probe, that the runtime parent regmap was initialized successfully, or that NVMEM consumers read valid calibration data.

The exact MT6765 PWRAP provider implementation and its regmap registration path should still be independently traced to close the upstream half of the regmap chain. The legacy `drivers/misc/mediatek/pmic_wrap/mtk_pmic_wrap.c` included in the artifact is not by itself proof of the generic PWRAP parent's regmap registration path.

No configuration or device changes are recommended from this source audit.

## 6. Result

- Exact target DT compatible: **MT6357 EFUSE**.
- MFD child mapping: **confirmed in source**.
- Parent regmap handoff: **confirmed from MFD parent into EFUSE child**.
- MT6357-specific EFUSE register data: **confirmed**.
- Built-in status in Build #350: **confirmed**.
- Runtime probe/read validation: **not performed**.
- Device readiness: **HOLD**.
