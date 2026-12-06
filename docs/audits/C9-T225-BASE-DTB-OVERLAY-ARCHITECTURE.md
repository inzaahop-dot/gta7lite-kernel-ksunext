# C9 — T225 Base-DTB and Board-Overlay Architecture Reconciliation

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4  
Scope: read-only source inspection and reconciliation; no kernel or device-tree source modifications.

## Result

**The apparent MT6765-versus-MT8768T mismatch is explained by the upstream device-tree architecture.** It is not, by itself, evidence that the build targets the wrong SoC.

The stock boot-image DTB extracted by the user has:
- root `model = "MT6765"`;
- root `compatible = "mediatek,MT6765"`;
- an FDT header at offset 64 inside the Samsung DT table;
- extracted FDT SHA-256 `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`.

The public gta7lite kernel source at commit `4497b6897b9d97053bcd99c2551ef2356cb69278` contains:
- `arch/arm64/boot/dts/mediatek/mt6765.dts`, whose root model and compatible are exactly `MT6765` and `mediatek,MT6765`;
- `arch/arm64/boot/dts/mediatek/ot8.dts`, a `/plugin/` overlay that modifies base-tree labels such as `chosen`, `odm`, `pio`, `i2c0`, `touch`, `consys`, `accdet`, `main_pmic`, and other peripheral nodes;
- `arch/arm64/boot/dts/mediatek/mt8768t_gta7lite_eur_open_00.dts`, which includes `ot8.dts` and `mt8768t-gta7lite_common.dtsi`, and declares board compatibility `Samsung,Tab-A7-Lite EUR OPEN 00` and `Mediatek,MT8768T`;
- `arch/arm64/boot/dts/mediatek/mt8768t-gta7lite_common.dtsi`, which adds the root-level `usb_notifier` overlay node.

This establishes the intended layering:
1. Base SoC tree: MT6765.
2. Board/peripheral overlay: Tab A7 Lite / MT8768T.
3. Samsung DT table packages the base FDT in the boot image, while the board overlay is a separate DTBO input.

An independent T220 machine recipe in the SHR distribution documents the same Samsung configuration pattern: `mt6765` as the appended base DTB and `mt8768t_gta7litewifi_eur_open_00` as the board overlay. That is corroborating architecture evidence for the Wi-Fi sibling, not proof of exact LTE firmware equivalence.

## Exact source references inspected

- Kernel source repository: https://github.com/gta7lite/android_kernel_samsung_ot8
- Pinned source commit inspected: `4497b6897b9d97053bcd99c2551ef2356cb69278`
- Base DTS: https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/arch/arm64/boot/dts/mediatek/mt6765.dts
- OT8 board overlay source: https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/arch/arm64/boot/dts/mediatek/ot8.dts
- LTE board overlay entry: https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/arch/arm64/boot/dts/mediatek/mt8768t_gta7lite_eur_open_00.dts
- Shared board overlay: https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/arch/arm64/boot/dts/mediatek/mt8768t-gta7lite_common.dtsi
- Sibling T220 build recipe: https://github.com/shr-distribution/meta-smartphone/blob/f4079562efc206cc8992b648c3bddfa3114cb011/meta-samsung/recipes-kernel/linux/linux-samsung-sm-t220_git.bb

## What this does and does not prove

Established:
- The stock root identity `MT6765` is consistent with the source tree's base `mt6765.dts`.
- The board overlay's `MT8768T` compatibility is expected in the upstream layering and should not be treated as a root-DTB mismatch.
- The LTE overlay filename is distinct from the T220 Wi-Fi overlay; the LTE target must remain `mt8768t_gta7lite_eur_open_00`.

Not established:
- Byte-for-byte identity between the user's extracted stock base FDT and a freshly built `mt6765.dtb`.
- Full external-fixup label resolution against the user's complete stock `__symbols__` table.
- Exact phandle application of the built DTBO to the user's stock base FDT.
- Runtime device-tree application or hardware behavior.
- Bootability of the compiled kernel.

The local stock DTS excerpt previously supplied contains only a partial `__symbols__` section. The read-only `tools/dtbo-symbol-audit.py` and its tests are now in the repository, but a complete symbol comparison has not been run against the actual stock base. No symbol-resolution PASS is claimed.

## Next technical gate

Compare the complete stock base FDT symbol table with every external label in the built LTE overlay, then validate the exact base-plus-overlay application using the matching FDT tooling. Keep the current kernel artifact and source unchanged until those checks are complete.

## Status

**HOLD — compile-only evidence remains separate from device validation.**  
No flashable package, boot image, installer, or device-writing operation was created or approved by this audit.
