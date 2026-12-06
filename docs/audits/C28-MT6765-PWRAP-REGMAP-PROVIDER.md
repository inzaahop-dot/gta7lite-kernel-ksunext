# C28 — MT6765 PWRAP regmap provider trace

Status: **SOURCE CHAIN CLOSED AT STATIC BUILD-SELECTION LEVEL. Runtime remains unverified.**

## Pinned source and CI evidence

- Target: Samsung SM-T225 BEYE4, MT6765.
- Samsung OSRC archive SHA256:
  - `SM-T220_14_Opensource.zip`: `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`
  - `SM-T225_T225N_T227_14_Opensource_dts.zip`: `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`
- CI run #4: [47683767056](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47683767056), success.
- Artifact ID: `16002162672`, `c28-pwrap-regmap-source`, 282,334 bytes.
- Artifact SHA256: `ae2ea68878088992678b16ae57c255eb96c55099eaee3fb76f77b8ad67b60de4`.

## Driver selection — exact Makefile rule

The captured `drivers/soc/mediatek/Makefile` selects `mtk-pmic-wrap_v1.o` only if `CONFIG_MTK_PLATFORM` matches one of:
`mt6768`, `mt6739`, `mt6785`, `mt6853`, `mt6771`, `mt6873`, `mt6885`.

Otherwise it selects `mtk-pmic-wrap.o`.

The target stock configuration identifies `CONFIG_MTK_PLATFORM="mt6765"` (C13 target-config evidence). MT6765 is not in the v1 allow-list. Therefore the target Makefile selects **`mtk-pmic-wrap.o`**, not `mtk-pmic-wrap_v1.o`.

Kconfig defines `CONFIG_MTK_PMIC_WRAP` as tristate and selects REGMAP. The target stock DT has `mediatek,mt6765-pwrap` and nested PMIC compatible `mediatek,mt6357`.

## Provider and child handoff

In the selected `mtk-pmic-wrap.c`:
- PWRAP OF match maps `mediatek,mt6765-pwrap` to `pwrap_mt6765`.
- PMIC slave match maps `mediatek,mt6357` to `pmic_mt6357`.
- Probe initializes `wrp->regmap` through `devm_regmap_init(wrp->dev, NULL, wrp, wrp->slave->regmap)`.
- `pwrap_node_to_regmap()` returns the wrapper's regmap for consumers.

The alternative v1 implementation expects `mediatek,mt6357-pmic` for the slave, which does not match the stock target node.

C27 established the downstream MFD handoff: `mt6397-core.c` obtains the parent device regmap with `dev_get_regmap(pdev->dev.parent, NULL)`, then creates MT6357 MFD children. The MT6357 EFUSE child uses the MFD chip's regmap. C25/C26 establish that the target FDT actually contains `mediatek,mt6357-efuse`.

## Conclusion

The static target chain is now internally consistent:

`MT6765 Makefile selection → mtk-pmic-wrap.c → PWRAP regmap → MT6357 MFD → MT6357 EFUSE NVMEM`.

This closes the C28 source/config-selection question. It does **not** prove successful hardware probe, PMIC communication, boot stability, or flash compatibility.

## Remaining global blockers

- No verified successful boot of this custom kernel on the SM-T225.
- Samsung bootloader acceptance of a modified boot image and the exact AVB/trust path remain unresolved.
- No verified recovery/rollback path has been demonstrated on the tablet.
- Runtime PMIC, modem, SIM/EINT, display and peripheral validation is absent.

No flashing, partition writes, AVB bypass, or device operation was performed. Overall readiness remains **HOLD**.
