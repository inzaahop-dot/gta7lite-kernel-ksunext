# C65 — Build #310 vs #350 PMIC configuration parity

Date: 2026-12-06  
Repository: `inzaahop-dot/gta7lite-kernel-ksunext`  
Scope: read-only comparison of the two published GitHub Actions compile-only artifacts. No device operation.

## Inputs

| Item | Build #310 | Build #350 |
|---|---|---|
| Workflow run | [47496650669](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47496650669) | [47676527213](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47676527213) |
| Commit | `0a2bc65e53df74878ee32d4c39d980e559c35897` | `733a3a6008bb43b3297a422a54f5b2abf3a02de9` |
| Artifact ID | `15924026383` | `16000666249` |
| Artifact size | 35,262,228 bytes | 47,125,065 bytes |
| Artifact SHA-256 (GitHub digest) | `e0b23821e27ba1d1bf4ab84953372a2a6a112b8622e8f8afc198d81cfa258998` | `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927` |
| Conclusion | success | success |

Both artifacts identify the same target: SM-T225 LTE, T225XXSBEYE4, Linux 4.19.191. Both manifests identify compile-only output and explicitly state that no boot image or flashable package was created.

## Configuration hashes

The following files were extracted from each artifact and hashed independently:

| File | Build #310 SHA-256 | Build #350 SHA-256 | Result |
|---|---|---|---|
| `kernel-config` | `25855213887385fc3de9d16776dce2f23db48bea82d28bea772b597a4b954750` | `25855213887385fc3de9d16776dce2f23db48bea82d28bea772b597a4b954750` | identical |
| `kernel-config-ksu` | `25855213887385fc3de9d16776dce2f23db48bea82d28bea772b597a4b954750` | `25855213887385fc3de9d16776dce2f23db48bea82d28bea772b597a4b954750` | identical |
| `kernel-config-stock-baseline` | `5aa92a479cea291076e5cb550b055e0b41f00bb14b9cadd3e379550c9cc9e1e3` | `5aa92a479cea291076e5cb550b055e0b41f00bb14b9cadd3e379550c9cc9e1e3` | identical |
| `manifest.txt` | `714cec9a70b86ac8c32f37d702efbc827bf439093b358e6e42b2ce6e80d28d9d` | `714cec9a70b86ac8c32f37d702efbc827bf439093b358e6e42b2ce6e80d28d9d` | identical |

The three configuration files are byte-identical across the two artifacts. The manifest is also byte-identical.

## PMIC-related values present in both build configurations

The values below are identical in #310 and #350:

- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_CHARGER_TYPE_MT6357=y`
- `CONFIG_REGULATOR_MT6357=y`
- `# CONFIG_REGULATOR_MT6359 is not set`
- `CONFIG_MTK_SND_SOC_CODEC="mt6357"`
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`
- `CONFIG_MTK_PMIC_WRAP=y`
- `CONFIG_MT6359_EFUSE=y`
- All listed `CONFIG_MTK_PMIC_CHIP_MT635x` selectors remain unset.
- `CONFIG_MFD_MT6397=y` and `CONFIG_RTC_DRV_MT6397=y`.

The stock-baseline config has the same PMIC-related values as the KSU config in both artifacts. The KernelSU integration did not introduce a PMIC configuration delta in these artifacts.

## Interpretation

1. **No PMIC configuration drift between #310 and #350.** The relevant config files are byte-identical, not merely semantically similar.
2. **The previously identified MT6359 module concern remains unchanged.** Both builds still select `BATTERY_MT6359=m` and `SND_SOC_MT6359_ACCDET=m`, while the target stock device-tree evidence points to MT6357. Earlier C23/module-set analysis identified duplicate exported symbols for these MT6359 modules and noted that they are absent from the inspected BEYE4 vendor module inventory. This C65 comparison does not independently repeat or expand that source/loader audit.
3. **Do not infer that `CONFIG_MT6359_EFUSE=y` selects the board PMIC.** The target DT evidence distinguishes the MT6357 PMIC EFUSE provider from the separate SoC devinfo EFUSE node. A config symbol alone does not establish which runtime consumer path is exercised.
4. **Artifact digests differ because the ZIP artifacts differ in content/size.** The matching config and manifest hashes establish parity for those files only; they do not prove the entire build inputs, source archives, binaries, or outputs are identical.

## Result

**C65: PASS — PMIC configuration parity between build artifacts #310 and #350.**

This is a narrow comparison result, not a device-readiness result. It does not resolve the MT6359 module compatibility concern, runtime PMIC/EFUSE behavior, AVB acceptance, or verified recovery.

**Overall project status remains HOLD / NO-GO.** Both artifacts are compile-only; runtime compatibility, AVB acceptance, and recovery/rollback remain unproven. No installation or device-write operation was performed.
