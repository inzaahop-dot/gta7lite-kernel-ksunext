# C9 — T225 Base-DTB and Board-Overlay Architecture Reconciliation

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4  
Scope: read-only source inspection, artifact comparison, and offline device-tree structural validation; no kernel or device-tree source modifications.

## Result

**The apparent MT6765-versus-MT8768T mismatch is explained by the upstream device-tree architecture.** It is not, by itself, evidence that the build targets the wrong SoC.

The intended layering is:
1. Base SoC tree: MT6765.
2. Board/peripheral overlay: Tab A7 Lite LTE / MT8768T.
3. Samsung boot image contains the base FDT; the board overlay is a separate DTBO input.

The stock boot-image FDT extracted by the user has:
- root `model = "MT6765"`;
- root `compatible = "mediatek,MT6765"`;
- FDT header at offset 64 inside the Samsung DT table;
- size 407,313 bytes;
- SHA-256 `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`.

The public gta7lite kernel source at commit `4497b6897b9d97053bcd99c2551ef2356cb69278` contains:
- `arch/arm64/boot/dts/mediatek/mt6765.dts`, whose root model and compatible are MT6765 and `mediatek,MT6765`;
- `arch/arm64/boot/dts/mediatek/ot8.dts`, a `/plugin/` overlay that modifies base-tree labels including `chosen`, `odm`, `pio`, `i2c0`, `touch`, `consys`, `accdet`, and `main_pmic`;
- `arch/arm64/boot/dts/mediatek/mt8768t_gta7lite_eur_open_00.dts`, which includes `ot8.dts` and `mt8768t-gta7lite_common.dtsi`, and declares board compatibility `Samsung,Tab-A7-Lite EUR OPEN 00` and `Mediatek,MT8768T`;
- `arch/arm64/boot/dts/mediatek/mt8768t-gta7lite_common.dtsi`, which adds the root-level `usb_notifier` overlay node.

An independent T220 machine recipe in the SHR distribution documents the same Samsung configuration pattern: `mt6765` as the appended base DTB and `mt8768t_gta7litewifi_eur_open_00` as the board overlay. This corroborates the sibling Wi-Fi architecture, not exact LTE firmware equivalence.

## Updated validation evidence — Build #345

Workflow run: [#345](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47657506700)  
Commit: `1b9558eb77b1afe18003c997b50f90d0cd8d002e`  
Artifact: `t225-beye4-kernelsu-compile-only`, artifact ID `15992369103`.

The #345 artifact contains the source-built base DTB, LTE board overlay, merged output, decompiled DTS files, symbol audit, and SHA-256 manifest. The comparison against the user's extracted stock FDT and the earlier local offline application established:

- Source-built `mt6765.dtb` SHA-256: `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`.
- User-extracted stock base FDT SHA-256: the same value. This is byte-for-byte identity, not merely matching root properties.
- LTE overlay external fixups: 45 total; all 45 resolve against the base `__symbols__` table; 0 missing.
- Overlay fragments: 62 total (61 numbered fragments plus the model fragment).
- `fdtoverlay` completed successfully against the source-built MT6765 base DTB.
- The merged output from the user's earlier offline application has SHA-256 `ce36fdc9102c9359a567efd9114f787a502a42f0adfa693454574a3b4f896933` and 332 defined, unique phandles.

Because the source-built base DTB is byte-identical to the extracted stock base FDT, the #345 structural overlay application used a base whose bytes match the user's stock FDT. This establishes offline FDT/DTBO structural compatibility for the tested files.

## SIM hot-plug EINT remains unresolved

The LTE overlay contains:
- SIM1 hot-plug GPIO mapping to PIO47;
- SIM2 hot-plug GPIO mapping to PIO46;
- two-cell `interrupts` properties in the SIM EINT nodes, without an explicit local `interrupt-parent`.

The source-tree audit found the corresponding definitions in `arch/arm64/boot/dts/mediatek/ot8/cust.dtsi`, but no direct C/H consumer in the scanned public OSRC source. The public source search does not include proprietary modem firmware or binaries. Therefore the intended semantic interpretation of the two-cell SIM EINT interrupt specifiers remains unconfirmed. Do not infer or add an `interrupt-parent` solely to silence a DTC warning.

## Exact source references inspected

- Kernel source repository: https://github.com/gta7lite/android_kernel_samsung_ot8
- Pinned source commit inspected: `4497b6897b9d97053bcd99c2551ef2356cb69278`
- Base DTS: https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/arch/arm64/boot/dts/mediatek/mt6765.dts
- OT8 board overlay source: https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/arch/arm64/boot/dts/mediatek/ot8.dts
- LTE board overlay entry: https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/arch/arm64/boot/dts/mediatek/mt8768t_gta7lite_eur_open_00.dts
- Shared board overlay: https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/arch/arm64/boot/dts/mediatek/mt8768t-gta7lite_common.dtsi
- Sibling T220 build recipe: https://github.com/shr-distribution/meta-smartphone/blob/f4079562efc206cc8992b648c3bddfa3114cb011/meta-samsung/recipes-kernel/linux/linux-samsung-sm-t220_git.bb
- Build #345 workflow and artifact evidence: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47657506700
- Related consolidated intake report: `docs/audits/C8-T225-STOCK-BOOT-FDT-AND-BUILD-DTBO-INTAKE.md`

## What this does and does not prove

Established:
- The stock base FDT and source-built MT6765 base DTB are byte-identical.
- The LTE overlay's 45 external fixups all resolve against that base's symbol table.
- Offline `fdtoverlay` application succeeds and produces a structurally merged FDT.
- The LTE-specific overlay target is used; it must not be replaced with the T220 Wi-Fi overlay.
- The base/overlay architecture is internally consistent for the audited stock FDT and source artifact.

Not established:
- Runtime device-tree application by the Samsung boot chain.
- Correct runtime behavior of all peripherals after overlay application.
- SIM modem EINT semantic behavior.
- Bootability or runtime behavior of the compiled KernelSU kernel on the physical SM-T225.

## Next technical gate

Do not repeat the already-passed base-DTB hash, external-fixup, or offline-application checks. Consolidate the remaining open items: SIM EINT semantics (if authoritative vendor evidence becomes available), kernel build/runtime boundary, and any remaining stock firmware integration assumptions. Keep device validation separate from compile-only CI evidence.

## Status

**HOLD — compile and offline DTB/DTBO structural checks pass; device boot and runtime validation remain unverified.**  
No flashable package, boot image, installer, or device-writing operation was created or approved by this audit.
