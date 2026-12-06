# C28 — MT6765 PWRAP regmap provider trace

Status: **PARTIAL — source-level compatible match confirmed; compile-time selection still open.**

## Scope and evidence

- Target: Samsung SM-T225 BEYE4, MT6765.
- Source inputs: pinned Samsung OSRC archives already used by C27.
- Archive SHA256 values:
  - `SM-T220_14_Opensource.zip`: `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`
  - `SM-T225_T225N_T227_14_Opensource_dts.zip`: `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`
- C28 artifact: `c28-pwrap-regmap-source`, artifact ID `16001852226`, SHA256 `cfe48d8ecca71808aee7d2e0ab845798d37f2bb249c9dc27d87d45e19afccdd7`.
- Artifact contains both candidate implementations:
  - `drivers/soc/mediatek/mtk-pmic-wrap.c`
  - `drivers/soc/mediatek/mtk-pmic-wrap_v1.c`

## Exact target DT compatible matching

C25/C26 recovered stock FDT evidence establishes:
- PWRAP node compatible: `mediatek,mt6765-pwrap`.
- Nested PMIC child compatible: `mediatek,mt6357`.

In `mtk-pmic-wrap.c`:
- The PWRAP OF table maps `mediatek,mt6765-pwrap` to `pwrap_mt6765` (lines 3058–3068).
- The slave OF table maps `mediatek,mt6357` to `pmic_mt6357` (lines 2885–2907).
- Probe initializes `wrp->regmap` with `devm_regmap_init(wrp->dev, NULL, wrp, wrp->slave->regmap)` (line 3275).
- `pwrap_node_to_regmap()` returns the registered wrapper's `wrp->regmap` (lines 3095–3109).

In `mtk-pmic-wrap_v1.c`:
- The PWRAP table also recognizes `mediatek,mt6765-pwrap` (lines 4229–4239).
- But its slave table uses `mediatek,mt6357-pmic`, not the target FDT's `mediatek,mt6357` (lines 3954–3976).
- It also initializes `wrp->regmap` using `devm_regmap_init()` (line 4568).

Therefore the non-v1 implementation is the exact compatible-table match for the stock target PMIC child. The v1 implementation does not match that child compatible as written.

## Regmap handoff to MT6357 MFD / EFUSE

C27 already established that `mt6397-core.c` obtains the PMIC regmap from its parent device via `dev_get_regmap(pdev->dev.parent, NULL)`, then creates the MT6357 MFD children. The MT6357 EFUSE child consumes the parent chip's regmap. C28 now establishes the source-level PWRAP provider path that creates a regmap and exposes it through the wrapper's platform-device data.

## Remaining blocker

The artifact did not yet include `drivers/soc/mediatek/Makefile` / `Kconfig` evidence proving which of the two mutually alternative source files is selected in the exact T225 BEYE4 build. A follow-up CI capture was added to the C28 workflow, but its result has not yet been observed. Until the build-selection line and final target config are captured, mark the full provider chain **PARTIAL**, not closed.

## Safety and validation boundary

This is static source/DT matching only. It is not proof of runtime probe order, successful PMIC communication, tablet boot, or flash readiness. No device operation or configuration change was performed. Overall device readiness remains **HOLD**.
