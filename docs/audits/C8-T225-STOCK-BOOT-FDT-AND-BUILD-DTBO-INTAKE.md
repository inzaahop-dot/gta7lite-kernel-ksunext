# C8 — T225 stock boot FDT and build DTBO intake audit

**Status: INCOMPLETE / HOLD**  
**Target:** Samsung Galaxy Tab A7 Lite LTE, SM-T225 (gta7lite), stock Android 14 firmware family T225XXSBEYE4  
**Kernel build reference:** Build #336, compile-only run [47648415290](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47648415290)  
**Branch:** work/t225-beye4-lld-validation

## Purpose

Record the newly recovered on-device stock boot DTB and the build-side DTBO evidence. This report is an intake record, not a compatibility verdict. No image was modified and no device partition was accessed or changed.

## User-provided Termux evidence

### Stock boot image

The local read-only inspection of ~/t225-ap-audit/boot-audit/boot.img reported:

- Android boot magic: ANDROID!
- Boot header version: 2
- Product name: SRPTL16A011
- Kernel size: 15,842,433 bytes
- Ramdisk size: 1,480,439 bytes
- DTB container size: 407,377 bytes
- DTB load address: 0x47880000
- Kernel command line includes androidboot.hardware=mt6765
- OS patch level: 2025-05

The extracted DTB container has a 64-byte prefix. The FDT header begins at byte offset 64:

| Field | Observed value |
|---|---:|
| Container size | 407,377 bytes |
| Prefix before FDT | 64 bytes |
| FDT magic | d00dfeed |
| FDT total size | 407,313 bytes |
| Structure offset | 56 |
| Strings offset | 390,252 |
| FDT version | 17 |
| Boot CPU ID | 16 |
| FDT end offset | 407,377 |

The extracted standalone FDT is ~/stock-base-fdt.dtb, 407,313 bytes, SHA-256:

~~~
9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52
~~~

The original container was retained unchanged. The earlier failed dtc invocation against the whole container is explained by the 64-byte prefix; it is not evidence that the embedded FDT is corrupt.

### Build-side Device Tree object

The local build-side file ~/t225-audit325/mt8768t_gta7lite_eur_open_00.dtb has:

- Size: 37,357 bytes
- FDT magic at offset 0
- FDT total size: 37,357 bytes
- FDT version: 17
- SHA-256: 6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31

Its strings include fragment@0, __overlay__, and the root-compatible text Samsung,Tab-A7-Lite EUR OPEN 00 / Mediatek,MT8768T. This is structurally an overlay, not a standalone base tree. It must not be compared to the stock base DTB as though both were equivalent full device trees.

The user also inspected target-dtbo.dts (42,508 bytes). Its fragments use placeholder target = <0xffffffff> entries, with overlay fixups expected to resolve those placeholders. The separate DTS decompilation emitted warnings such as reg_format, unit_address_vs_reg, and interrupts_property. Such standalone-overlay warnings are not, by themselves, proof of a malformed DTBO.

## Important unresolved platform identity discrepancy

The stock boot DTB strings and kernel command line identify MT6765 / mediatek,MT6765. The build-side overlay identifies Mediatek,MT8768T and the Tab A7 Lite EUR OPEN 00 board description.

This discrepancy is not resolved by the current evidence. It may reflect platform-family naming and board-specific overlay conventions, but that explanation must not be assumed. The exact stock base DTB and overlay must be compared structurally, including target fixups and referenced symbols, before making a compatibility claim.

## Required follow-up evidence

1. Decompile the extracted standalone stock-base-fdt.dtb successfully and retain the complete dtc diagnostics.
2. Decompile the overlay and extract its __fixups__, __local_fixups__, __symbols__, fragment targets, and fragment count.
3. Check every external fixup symbol referenced by the overlay against the stock base DTB's __symbols__.
4. Check every target-path (if any) against an actual node in the stock base tree.
5. Where a symbol resolves, compare its resolved base-tree path and relevant parent cell properties with the overlay fragment's assumptions.
6. Keep unresolved targets explicitly unresolved; do not infer phandle compatibility from matching strings or from the successful compile.
7. Record the exact base FDT hash and overlay hash in the final audit.

## Current conclusion

- **Confirmed:** a valid FDT begins at offset 64 in the recovered stock boot DTB container.
- **Confirmed:** the standalone stock FDT was extracted with the hash above.
- **Confirmed:** the build-side 37,357-byte object is an overlay structure, not the base DTB.
- **Not yet confirmed:** overlay fixup resolution against the exact stock base tree.
- **Not yet confirmed:** DTBO application, kernel boot, runtime hardware operation, or KernelSU Next functionality on the tablet.

**Release gate remains HOLD.** Build #336 is a successful compile-only result; it is not device validation. No flashable package or installation procedure is authorized by this report.


## Follow-up: stock symbol table and overlay external fixups (user-provided excerpts)

The user subsequently decompiled the extracted stock FDT and supplied excerpts from the stock root, stock `__symbols__`, overlay `__fixups__`, overlay `__local_fixups__`, and overlay fragment targets.

### Confirmed from the supplied excerpts

- The stock root is `model = "MT6765"` and `compatible = "mediatek,MT6765"`.
- The stock base tree does contain a `__symbols__` node; it is not a symbol-less DTB.
- The shown portion of stock `__symbols__` includes at least `chosen`, `pio`, `gpio_usage_mapping`, `gpio`, `main_pmic`, and multiple MT6357 regulator/PMIC symbols.
- The overlay's `__fixups__` references many external symbols, including `chosen`, `odm`, `pio`, `i2c0` through `i2c9` (with selected instances), `touch`, `consys`, `accdet`, `irtx_pwm`, `audgpio`, `keypad`, `auxadc`, `md_auxadc`, `pmic_clock_buffer_ctrl`, `gpio_usage_mapping`, `gpio`, `main_pmic`, and several board-specific peripheral/regulator symbols.
- The overlay fragment listing includes fragments numbered 0 through 60 and an additional `fragment@model` using `target-path = "/"`.
- The overlay also has `__local_fixups__`; local phandle offsets must be validated independently from external symbol resolution.

### What this excerpt does not establish

The supplied stock `__symbols__` output is truncated at the `mt_pmic_vcama_ldo_reg` vicinity, while the overlay fixup list is much longer. Therefore it is not yet possible to produce a complete present/missing symbol matrix. A symbol appearing in the overlay's `__fixups__` is a requirement, not proof that the stock tree provides it. Likewise, the presence of some common names (for example `chosen`, `pio`, and `main_pmic`) does not establish that all fragment targets resolve.

No conclusion is drawn here about the exact number of unresolved symbols, whether any unresolved names are intentional, whether all target paths exist, or whether the overlay can be applied by the target bootloader/kernel. The full stock symbol-name set and full overlay fixup-name set must be compared mechanically before that conclusion.

### Current assessment

The MT6765-versus-MT8768T identity discrepancy remains open. The new evidence confirms that a symbol-based comparison is possible, but the excerpts alone are incomplete. Keep the release gate at **HOLD**; do not treat successful compilation, partial symbol overlap, or standalone DTS decompilation as device compatibility evidence.


## Automated comparison tooling added

To avoid relying on manually copied/truncated terminal excerpts, the repository now includes a read-only parser at `tools/dtbo-symbol-audit.py` and regression tests at `tests/test_dtbo_symbol_audit.py`. The existing read-only audit workflow was extended to run these tests when the parser, tests, or workflow change.

The tool accepts two complete decompiled DTS files and compares the overlay external-fixup label set with the stock base `__symbols__` label set. It reports resolved and missing labels, fragment target labels, fragment count, and `target-path` presence checks. It does not modify either file, apply the overlay, or prove hardware compatibility. Its `target-path` node inventory is a textual check and must be treated as preliminary.

This tooling change does not supply the missing full stock DTS content and does not change the current compatibility verdict. No kernel source, device-tree source, build artifact, or device partition was modified. Release status remains **HOLD**.


## Regression suite result — parser target-path correction

The first CI execution of the expanded read-only suite exposed a test failure: the parser's line-anchored expression did not detect `target-path = "/"` when it appeared inside a compact `fragment@model { ... }` declaration. The test suite also confirmed the existing PIT parser tests remained green.

The parser was corrected to find the `target-path` property independent of whether it is on a separate line. The correction is in commit `1b9558eb77b1afe18003c997b50f90d0cd8d002e`. GitHub Actions read-only regression run #5 completed successfully: [run 47657506708](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47657506708). Python syntax checking, all unit tests, and the PIT parser self-test passed.

This confirms the parser regression suite passes; it is not yet a comparison result for the user's complete stock DTS and overlay DTS. The compile-only workflow for the same commit was still pending at the time of this report update. Compatibility remains **HOLD** pending a full local input comparison and device-independent structural validation.


## Complete external-fixup comparison — user-run local parser result

The user ran the committed read-only parser against the complete local files `~/stock-base.dts` and `~/build-overlay.dts`. The returned JSON summary was:

| Check | Result |
|---|---:|
| Base `__symbols__` labels | 256 |
| Overlay external fixup labels | 45 |
| Resolved external fixup labels | 45 |
| Missing external fixup labels | 0 |
| Fragment blocks counted by parser | 62 |
| Fragment target labels missing from fixup set | 0 |
| `target-path` entries | `/` — exists in base DTS |

**All 45 external fixup names resolve against the stock base symbol table.** The 62 fragment count includes the 61 numbered fragments plus `fragment@model`; it should not be read as 62 numbered peripheral fragments. The root target-path check is a textual existence check.

This supersedes the earlier statement in this report that the complete symbol matrix was unavailable and the external-fixup comparison remained unperformed. The earlier partial excerpt was incomplete; the subsequent complete local parser output resolves that uncertainty.

### Interpretation and remaining limits

This is a meaningful positive structural result: there are no missing external symbol names in the overlay's `__fixups__` set against the recovered stock FDT's `__symbols__` table. It does **not** yet validate the byte offsets encoded in every fixup string, the phandle values at those offsets, the full `__local_fixups__` relocation graph, cell-width/property assumptions, or successful application by the device's actual DTBO loader. Nor does it prove kernel boot or peripheral operation.

The input identities remain the recorded hashes: stock base FDT `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`; build overlay `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`. The MT6765 base / MT8768T board-overlay naming is consistent with the source-tree layering described in C9, but the exact binary application checks are still open.

**Updated conclusion:** external symbol-name resolution PASS (45/45); full overlay structural/application validation INCOMPLETE; device validation NOT PERFORMED. Release gate remains **HOLD**.


## Offline libfdt overlay application — user-run result

The user ran the system `fdtoverlay` utility against the exact recovered stock base FDT and build-side overlay. Both input hashes matched the previously recorded values:

- Base FDT SHA-256: `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`
- Overlay SHA-256: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`

Command result: exit code `0`; `STATIC OVERLAY APPLICATION: PASS`. A separate merged DTB was created at the user's temporary path, size 424 KiB, SHA-256:

```
ce36fdc9102c9359a567efd9114f787a502a42f0adfa693454574a3b4f896933
```

The original stock FDT and overlay inputs were not overwritten. This result, together with the complete 45/45 external-fixup name resolution, confirms that libfdt successfully applied this overlay to the recovered stock FDT in an offline host-side test.

### Scope of this pass

This does not prove that the Samsung boot chain uses the same overlay application path/version or applies the same overlay in the same order. It does not validate all resulting peripheral semantics, hardware operation, kernel boot, or KernelSU Next runtime. The merged tree still requires a read-only structural inspection (root identity, key node presence, phandle integrity, and selected peripheral properties). Device validation remains unperformed.

**Updated status:** external fixup-name resolution PASS (45/45); offline libfdt application PASS; post-merge semantic inspection PENDING; device validation NOT PERFORMED. Release gate remains **HOLD**.


## Post-merge FDT inspection — user-provided Dropbox output

The user supplied `txt4.txt` containing the output of the merged-tree inspection. The report file was read from Dropbox; its recorded metadata is `/txt4.txt`, server-modified `2026-12-06T14:01:25Z`.

### Confirmed from the merged output

- Root `model`: `MT6765`.
- Root `compatible`: `mediatek,MT6765`.
- The merged root child list contains the original MT6765 platform tree and the overlay-added `usb_notifier` node.
- Relevant existing/merged platform nodes include touch, accdet, I2C controllers, USB controller/PHY, display/DSI, camera subsystem, and PMIC-related nodes. The PMIC subtree contains `compatible = "mediatek,mt6357"` and MT6357 battery/charger/ACCDET-related compatible strings.
- The script counted 332 defined phandles and 332 unique values; no duplicate phandle values were found by that scan.
- The merged DTS decompiled successfully. The captured diagnostics contain 80 warning lines: 1 `reg_format` and 79 `unit_address_vs_reg` warnings. No other warning classes appeared in the supplied warning section.

### Interpretation of the warnings

These are dtc structural/style diagnostics, not a direct proof that the overlay application failed. The output alone does not distinguish warnings inherited from the stock base tree from warnings introduced by the overlay. In particular, the single `reg_format` warning is at `/pwrap@1000d000/main_pmic/leds-mt6357/Isink1:reg`; it needs comparison with the stock-only decompilation before attributing it to the overlay. The 79 unit-address warnings likewise need a stock-only baseline comparison.

### Updated assessment

The offline overlay-application result remains PASS. The merged root identity remains MT6765, with no duplicate phandle values detected by the supplied scan. The merged tree exposes expected board/peripheral node families. However, a simple phandle uniqueness scan is not a full reference-integrity validator, and the current warning list has not been baseline-differenced against stock-only dtc output.

**Updated status:** external fixup-name resolution PASS (45/45); offline libfdt application PASS; merged-tree decompilation PASS; phandle uniqueness scan PASS (332/332); dtc warnings baseline attribution PENDING; semantic and device validation INCOMPLETE / NOT PERFORMED. Release gate remains **HOLD**.


## Stock-versus-merged dtc warning baseline — user-run comparison

The user compared normalized warning signatures from the stock-only and merged DTS decompilations. Results:

- Stock-only: 143 warnings.
- Merged: 161 warnings.
- New warning signatures: 30.
- Stock warning signatures no longer present: 12.
- Net count increase: 18.

The 30 new signatures comprise:

- 2 `interrupts_property` warnings at `/md1_sim1_hot_plug_eint` and `/md1_sim2_hot_plug_eint`: each reports an 8-byte `#interrupt-cells` property where the referenced interrupt-cell width implies 12 bytes.
- 3 `unit_address_format` warnings for `camera_main_af@0c`, `nfc@08`, and `camera_main_two_af@0c` (leading zero in unit address).
- 25 `unit_address_vs_reg` warnings for overlay-side ODM LED/panel/sardsi/vibrator nodes and pinctrl camera/EINT/GPS-LNA/IRTX child nodes.

The 12 signatures no longer present comprise eight `avoid_default_addr_size` warnings and four `reg_format` warnings on I2C child nodes (two AW87xxx PA nodes, Semtech SX932x, and ABOV SAR). These disappear in the merged result, consistent with overlay changes to the resulting tree's address/size-cell interpretation; this does not itself prove every affected device node is semantically correct.

Importantly, the remaining `reg_format` warning at `/pwrap@1000d000/main_pmic/leds-mt6357/Isink1` was already present in stock. No new `reg_format` signature was reported. The 25 new unit-address warnings are generally naming/structure diagnostics, but they still require review against the intended overlay source. The two new interrupt-related warnings are the priority for follow-up because they concern interrupt-cell encoding.

### Required follow-up

Inspect the exact properties of both `/md1_sim1_hot_plug_eint` and `/md1_sim2_hot_plug_eint` in stock-only and merged DTBs, including `compatible`, `interrupt-parent`, `interrupts`, and `#interrupt-cells`, and inspect the referenced interrupt controller's `#interrupt-cells`. Determine whether these are pre-existing nodes whose properties are changed by the overlay or overlay-created nodes. Do not patch the DTS based solely on dtc warning text.

**Updated status:** stock-versus-merged warning delta captured; no new `reg_format` signatures; 2 new interrupt-property warnings require semantic inspection; offline overlay application remains PASS; device validation NOT PERFORMED. Release gate remains **HOLD**.


## SIM hot-plug EINT parent investigation — follow-up

The user inspected the stock-only and merged decompiled trees.

### Exact SM-T225 evidence

- In the stock-only tree, `md1_sim1_hot_plug_eint` and `md1_sim2_hot_plug_eint` exist as labelled nodes with phandles `0xf8` and `0xf9`, but no interrupt properties are present in those base nodes.
- The overlay fragments 44 and 45 add the SIM hot-plug properties, including `interrupts = <0 8>` and `interrupts = <1 8>`, plus compatible/debounce/dedicated/src_pin/sockettype/status.
- The root node has `interrupt-parent = <0x01>`. In this exact stock base tree, phandle `0x01` resolves to `sysirq: intpol-controller@10200a80`, compatible `mediatek,mt6577-sysirq`, with `#interrupt-cells = <3>`. This is why dtc sees each two-cell SIM interrupt specifier as inconsistent after overlay application.
- The same stock base tree has `pio: pinctrl@1000b000`, compatible `mediatek,mt6765-pinctrl`, marked as an interrupt controller with `#interrupt-cells = <2>` and phandle `0x1f`.
- The extracted source inventory available to the user under `t225-audit325` contains built modules and selected audit/build files, but not the complete kernel source or the EINT driver source. The user's grep found no driver implementation for these compatibles in that directory.
- The saved stock config records `CONFIG_EINT_MTK=y`, `CONFIG_PINCTRL_MTK=y`, and `CONFIG_PINCTRL_MT6765=y`; this confirms the relevant driver families are enabled in the config, not their exact runtime parsing behavior.

### Comparative upstream DTS evidence (not device-specific proof)

A public MediaTek-derived device tree in NothingOSS contains the same two compatible strings and the same two-cell values for both SIM hot-plug nodes, but explicitly assigns `interrupt-parent = <&pio>` to each node:
https://github.com/NothingOSS/android_kernel_5.15_nothing_mt6886/blob/c09392da48d41a814258665c617249fa765ab222/arch/arm64/boot/dts/k6886v1_64/cust.dtsi

That is a strong corroborating example for the likely intended parent: the MTK PIO controller, not the inherited sysirq controller. A second public MediaTek-derived `cust.dtsi` also shows the same SIM node names and two-cell values, although without an explicit per-node parent in the displayed excerpt:
https://github.com/MotorolaMobilityLLC/kernel-mtk/blob/4cbe43fe20dc19b9c5218553468efb3b868567c5/cust.dtsi

These are other SoCs / kernel trees, so they are comparative evidence only. They do not prove the exact SM-T225 vendor binding or justify silently changing the target overlay.

### Assessment and next validation

The two new `interrupts_property` warnings are explained by the inherited root parent (`sysirq`, three cells) conflicting with the two-cell SIM specifiers. The target's own PIO controller uses two cells, and an independent MediaTek-derived DTS uses explicit PIO parenting for these exact SIM compatible strings. Therefore `interrupt-parent = <&pio>` on both SIM nodes is now the leading hypothesis for the intended wiring.

Do not change the overlay yet. Before treating this as a confirmed target fix, compare against the exact Samsung/MediaTek source DTSI for the SM-T225 OSRC release and, if available, inspect the target kernel's EINT driver path that consumes these nodes. The original driver source was not present in the user's current extracted audit directory.

**Updated status:** structural mismatch source identified; likely PIO parent corroborated by matching MediaTek-derived DTS examples; exact SM-T225 source/driver confirmation PENDING; no overlay modification made; device validation NOT PERFORMED. Release gate remains **HOLD**.


## Exact Samsung OSRC source-tree SIM EINT audit — GitHub Actions run #16

The source-tree audit workflow assembled the Samsung OSRC release 13155 base archive with the T225XXSBEYE4 delta, verified both pinned archive hashes, and scanned 541 DTS/DTSI files plus the MediaTek EINT/PIO driver source. The read-only workflow completed successfully:

- Workflow run: [47659634130](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47659634130)
- Commit: `5c73d6f9765156bcb43318ae1b6feda4ff399770`
- Artifact: `t225-beye4-source-tree-audit`, ID `15991832519`, 3,899,491 bytes
- Artifact SHA-256 digest reported by GitHub: `a9f670cf220e928586bc6362830a4482f2bcfca8d8bda639e7b5cfa23a7a16c3`
- Artifact expires 2026-12-20.
- The source archives are Archive.org mirror copies verified against project-pinned hashes, not Samsung-authenticated signatures.

### Exact vendor DTS evidence

The assembled Samsung source contains the same two SIM hot-plug compatible strings in multiple MediaTek board DTSI files, including:

- `source/arch/arm64/boot/dts/mediatek/hs03s/cust.dtsi`
- `source/arch/arm64/boot/dts/mediatek/hs04/cust.dtsi`

Both define:

```dts
&md1_sim1_hot_plug_eint {
    compatible = "mediatek,md1_sim1_hot_plug_eint-eint";
    interrupts = <0 8>;
    debounce = <0 10000>;
    dedicated = <0 0>;
    src_pin = <0 1>;
    sockettype = <0 0>;
    status = "okay";
};

&md1_sim2_hot_plug_eint {
    compatible = "mediatek,md1_sim2_hot_plug_eint-eint";
    interrupts = <1 8>;
    debounce = <1 10000>;
    dedicated = <1 0>;
    src_pin = <1 2>;
    sockettype = <1 0>;
    status = "okay";
};
```

Those exact source excerpts do **not** show an explicit `interrupt-parent` on either SIM node. The source-tree audit also found the corresponding labelled SIM nodes in MediaTek SoC DTS files. However, the T225 delta archive itself contains only the DTS Makefile and two defconfig files; it does not include a T225-specific `cust.dtsi`. The hs03s/hs04 files are vendor-tree comparators, not proof that either is the exact Tab A7 Lite board include.

### Driver source presence

The exact assembled 4.19.191 vendor source includes:

- `drivers/pinctrl/mediatek/mtk-eint.c`
- `drivers/pinctrl/mediatek/pinctrl-mt6765.c`
- `drivers/pinctrl/mediatek/pinctrl-moore.c`

The audit located the generic EINT domain initialization (`irq_domain_add_linear`) and MT6765 EINT hardware registration path. This confirms the relevant PIO/EINT implementation is present in the assembled Samsung source. The current artifact's driver scan is an inventory/context extract, not a complete trace from the modem SIM consumer through OF IRQ parsing to the exact parent used at runtime.

### Reconciliation with the recovered SM-T225 stock FDT

The recovered tablet FDT still provides the strongest evidence for the actual running base tree: root default `interrupt-parent` resolves to the three-cell sysirq controller, while the MT6765 PIO node advertises two interrupt cells. The user's overlay adds the vendor-style two-cell SIM specifiers without an explicit parent, and the merged-DTS warning is therefore reproducible.

The exact Samsung OSRC comparator is important new evidence: Samsung's own related MediaTek DTSI files use the same two-cell values and omit a per-node parent in the shown blocks. This weakens any claim that adding `interrupt-parent = <&pio>` is already confirmed by Samsung's target source. It does not remove the concrete mismatch in the recovered SM-T225 FDT. The remaining question is whether the relevant board include sets a parent elsewhere, whether the modem SIM consumer interprets these properties through a vendor-specific path, or whether the shipped tree contains an inherited-parent inconsistency.

**Decision:** do not modify the overlay yet. The exact target board-level parent/consumer path remains unconfirmed. Keep the two interrupt warnings as an unresolved semantic issue, not as proof of a failed overlay. The offline libfdt application remains PASS; kernel boot and device validation remain NOT PERFORMED. Release gate remains **HOLD**.


## OT8-specific vendor DTS match — source audit #16

A closer pass over the source audit output identified the exact OT8 family file:

`source/arch/arm64/boot/dts/mediatek/ot8/cust.dtsi`

Its SIM hot-plug section uses:

- SIM1: `compatible = "mediatek,md1_sim1_hot_plug_eint-eint"`, `interrupts = <0 8>`
- SIM2: `compatible = "mediatek,md1_sim2_hot_plug_eint-eint"`, `interrupts = <1 8>`
- Both include the same debounce, dedicated, src_pin, sockettype, and status values found in the recovered build overlay.
- Neither shown node block declares `interrupt-parent`.

This is a closer vendor-source match than the earlier hs03s/hs04 comparators and strongly suggests the overlay's SIM property values were derived from the OT8 vendor DTS family. It still does not establish that `ot8/cust.dtsi` is included by the exact SM-T225 TabA7_Lite board DTS build path, nor explain how the inherited interrupt parent is resolved in the final shipped FDT.

A follow-up workflow run is now tracing the OT8 board include chain, the MT6765 root/PIO interrupt-parent declarations, and the exact EINT source context:

- Commit: `8ced12e08c546c3276fbd4c503272fba8298eaae`
- Run: [47660032024](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47660032024)

**Assessment:** OT8 vendor DTS match for both SIM nodes PASS; exact TabA7_Lite include-chain and parent interpretation PENDING. No DTBO changes made. The two-cell versus inherited three-cell discrepancy in the recovered stock FDT remains unresolved. Release gate remains **HOLD**.


## OT8 board include-chain and IRQ-parent trace — source audit #17

A second read-only source-tree workflow completed successfully and expanded the exact-source trace beyond the earlier #16 inventory:

- Workflow: [47660032024](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47660032024)
- Source-audit commit: `8ced12e08c546c3276fbd4c503272fba8298eaae`
- Job: `146115223954`, conclusion `success`
- Artifact: `t225-beye4-source-tree-audit`, ID `15991509930`, 3,918,881 bytes
- GitHub artifact digest: `sha256:68fa72d8136e7dca3fbaa303aab40c9a626f3e6da1941d173815237d48c83643`
- Artifact expires 2026-12-20.

### Exact board and SoC DTS chain

The assembled Samsung source confirms:

- `mediatek/mt6765.dts` includes `mediatek/TabA7_Lite/AX3565-OT8-common.dtsi` at line 4263.
- `AX3565-OT8-common.dtsi` includes `Tablite-sdhc.dtsi`, `ot8-battery.dtsi`, `ot8-tp.dtsi`, `ot8-sar.dtsi`, and `ot8-audio.dtsi`.
- The inspected `AX3565-OT8-common.dtsi` does **not** include `mediatek/ot8/cust.dtsi`.
- The separate `mediatek/ot8.dts` file includes `mediatek/ot8/cust.dtsi`, but the extracted include evidence does not establish that this is the board source path used for the TabA7_Lite target.
- The MediaTek DTS Makefile lists both `mt6765.dtb` and `mt8768t_gta7lite_eur_open_00.dtb`; their relationship is not to be conflated with the board include above.

This means the OT8 `cust.dtsi` SIM definitions are an exact family-level source match for the recovered overlay values, but are **not proven to be included** by the `mt6765.dts` → `AX3565-OT8-common.dtsi` chain.

### Parent-cell facts in the exact MT6765 SoC DTS

The exact Samsung `mediatek/mt6765.dts` source declares:

- Root `interrupt-parent = <&sysirq>`.
- `sysirq` compatible `mediatek,mt6577-sysirq`, with `#interrupt-cells = <3>`.
- `pio` compatible `mediatek,mt6765-pinctrl`, marked as an interrupt controller with `#interrupt-cells = <2>`.
- The two SIM EINT labels are declared as empty nodes in the SoC DTS and are later populated by board/family DTSI data.

The OT8 `cust.dtsi` SIM blocks use `interrupts = <0 8>` and `interrupts = <1 8>`, respectively, and do not set `interrupt-parent` in those blocks. Since the TabA7_Lite common include does not include that OT8 `cust.dtsi`, the source evidence does not establish that these particular SIM blocks enter the TabA7_Lite final DTB through that include chain.

### Driver-source scope

The exact assembled source includes `drivers/pinctrl/mediatek/mtk-eint.c` and `pinctrl-mt6765.c`. The captured driver context shows EINT domain creation with `irq_domain_add_linear()`, IRQ mappings, and chained-handler setup. This confirms the relevant MT6765 EINT implementation exists in the source tree, but does not trace the SIM modem consumer's property parsing or prove which parent it expects.

### Reconciled conclusion

The two new merged-DTS `interrupts_property` warnings are mechanically explained by the recovered stock FDT's inherited three-cell `sysirq` parent being paired with two-cell SIM interrupt specifiers. The same SoC source also defines a two-cell PIO interrupt controller. However:

1. The OT8 SIM values match the overlay, but the OT8 `cust.dtsi` include is not present in the inspected TabA7_Lite common chain.
2. The exact SIM consumer/IRQ parsing path is not established by the captured driver context.
3. Adding `interrupt-parent = <&pio>` remains a plausible hypothesis, **not a confirmed Samsung T225 correction**.

No DTS/DTBO source was modified. Keep both SIM interrupt warnings open for further static source analysis. Offline libfdt application remains PASS; kernel boot, runtime interrupt operation, and KernelSU Next operation remain NOT PERFORMED. Release gate remains **HOLD**.


## Exact gta7lite overlay include path and SIM source reconciliation — source audit #18

A third read-only Samsung OSRC source-tree audit completed successfully and captured the exact board overlay DTS and its include relationships:

- Workflow run: [47660580738](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47660580738)
- Commit: `945b8d60aa3df650ea99a88517ed17f0ffe21db0`
- Job: `146116942732`, conclusion `success`
- Artifact: `t225-beye4-source-tree-audit`, ID `15992461486`, 3,919,304 bytes
- GitHub artifact digest: `sha256:15a95a0924873470b7439894e904aa28e1c894976bce7890f83e18b051f8ce1c`
- Artifact expires 2026-12-20.

### Exact board overlay source

The assembled source's exact target file is:

`source/arch/arm64/boot/dts/mediatek/mt8768t_gta7lite_eur_open_00.dts`

It declares `/dts-v1/;` and `/plugin/;`, then includes:

```dts
#include "../mediatek/ot8.dts"
#include "mt8768t-gta7lite_common.dtsi"
```

The same file declares the board compatibility strings `Samsung,Tab-A7-Lite EUR OPEN 00` and `Mediatek,MT8768T`, matching the recovered build-side overlay identity.

The source audit also confirms that `source/arch/arm64/boot/dts/mediatek/ot8.dts` includes `mediatek/ot8/cust.dtsi` (line 586 in the assembled source). That `cust.dtsi` contains the two SIM hot-plug blocks with the exact values present in the built overlay:

- SIM1: `interrupts = <0 8>`
- SIM2: `interrupts = <1 8>`

Neither SIM block sets an explicit `interrupt-parent`.

**Correction to the previous section:** the earlier #17 discussion correctly noted that `AX3565-OT8-common.dtsi` does not include `ot8/cust.dtsi`, but it did not account for the direct include from the actual target overlay DTS to `ot8.dts`. The target overlay's include path does reach `ot8/cust.dtsi`. The exact SIM values are therefore not merely an OT8-family comparator; they are present through the target overlay source's direct include path.

### IRQ-parent interpretation remains unresolved

The exact Samsung `mediatek/mt6765.dts` source declares root `interrupt-parent = <&sysirq>`; `sysirq` has `#interrupt-cells = <3>`. Its `pio` controller has `#interrupt-cells = <2>`. Since the SIM blocks in the included OT8 `cust.dtsi` provide two-cell `interrupts` values but do not override `interrupt-parent`, the source layout is consistent with the two DTC warnings observed after applying the overlay to the recovered stock FDT.

This establishes the source of the property combination; it does **not** establish whether the modem-side SIM hot-plug consumer intentionally parses these properties outside the normal OF interrupt-parent path, whether another included fragment changes the effective parent, or whether the vendor DTS itself carries an inherited-parent inconsistency. The captured EINT driver context still does not trace the modem consumer's exact property parsing.

### Decision

- Exact target overlay DTS → `ot8.dts` → `ot8/cust.dtsi` include path: **CONFIRMED**.
- Exact Samsung SIM1/SIM2 values in the included source: **CONFIRMED**.
- Explicit per-node SIM `interrupt-parent`: **ABSENT** in the source blocks.
- DTC two-cell versus inherited three-cell warning mechanism: **EXPLAINED**.
- Whether PIO should be assigned explicitly, or whether the modem consumer uses a vendor-specific parsing path: **NOT CONFIRMED**.

No DTS/DTBO or kernel source was changed. Do not add `interrupt-parent = <&pio>` based solely on the warning. The next static check should inspect the complete `ot8.dts` top-level include chain and search the assembled source for the SIM compatible strings in modem/EINT consumer code, not just the generic pinctrl EINT driver.

Offline libfdt application remains PASS. Kernel boot, runtime SIM interrupt operation, and KernelSU Next operation remain NOT PERFORMED. Release gate remains **HOLD**.


## Additional OT8 EINT comparison from source audit #18

The full extracted `ot8/cust.dtsi` context provides a useful same-file control. Several other EINT-related nodes immediately before the SIM blocks explicitly set:

```dts
interrupt-parent = <&pio>;
```

The SIM1 and SIM2 blocks at approximately lines 500 onward do not set that property. This is stronger evidence than comparing against a different MediaTek device tree: Samsung's own OT8 board configuration uses explicit PIO parents for nearby EINT nodes, but omits them for the two modem SIM hot-plug nodes.

This omission may be intentional because the SIM nodes are consumed by a vendor modem path that interprets their `interrupts` cells separately; it may also be an inherited DTS omission. The generic pinctrl EINT driver's existence alone does not distinguish those possibilities. Do not infer that adding PIO is safe merely because adjacent nodes use it.

The next source-only investigation is to trace all references to `md1_sim1_hot_plug_eint`, `md1_sim2_hot_plug_eint`, and the compatible strings through the full assembled tree, including modem platform data and any proprietary-interface shims. If no consumer is present in the public OSRC, record the limit explicitly rather than guessing.

No source or overlay changes were made. Release gate remains **HOLD**.


## SIM hot-plug global source search — workflow #20

A whole-tree text scan was added to the Samsung OSRC assembly workflow and completed successfully.

- Workflow run: [47661485453](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47661485453)
- Commit: `6c0ad09590e8a665c7a6b1705ffdf7789a9f1d76`
- Artifact: `t225-beye4-source-tree-audit`, ID `15992766231`, 3,921,753 bytes
- Artifact digest: `sha256:e6ca302056127e4f5803afbf6e30b66b3168e09477a503b9cbbd9b42027e1e2f`
- Expiry: 2026-12-20.

### Whole-tree search result

The scan examined **66,152 source text files** (`.c`, `.h`, `.dts`, `.dtsi`, `.mk`, `.txt`) and found 52 lines matching SIM hot-plug labels, compatibles, or `GPIO_SIM1/2_HOT_PLUG` names.

All 52 matches are in Device Tree source files. No matching consumer reference was found in C or header source. The hits consist of:
- MT6765/MT6768 SIM EINT label declarations;
- the target OT8 and other board-family SIM EINT blocks;
- GPIO hot-plug mapping entries in OT8-family board DTSI files.

This is a bounded negative result for the assembled public OSRC text tree, not proof that no consumer exists in Samsung's proprietary modem firmware, generated binaries, or code using indirect property names.

### Target board GPIO map and modem pdata

The exact target-included `mediatek/ot8/cust.dtsi` contains:

```dts
GPIO_SIM2_HOT_PLUG = <&pio 46 0>;
GPIO_SIM1_HOT_PLUG = <&pio 47 0>;
```

Thus the board GPIO usage map assigns SIM2 hot-plug to PIO line 46 and SIM1 hot-plug to PIO line 47. This confirms the board-level GPIO mapping, but does not by itself prove that the two `md1_sim*_hot_plug_eint` nodes should use PIO as their OF interrupt parent. The GPIO usage map and the modem EINT property's interrupt-domain interpretation are distinct data paths.

The extracted `modem-MT6765ap-pdata.dtsi` defines Samsung's `sec_modem,modem_pdata` node, MT6765ap modem identity, SIPC 5.0, shared-memory link, and modem I/O devices. It contains no SIM hot-plug EINT label or compatible reference. The global scan likewise found no direct SIM hot-plug consumer in public C/H code.

### Updated conclusion

- Target OT8 SIM GPIO map (SIM1 PIO 47; SIM2 PIO 46): **CONFIRMED**.
- Public OSRC direct C/H consumer of SIM hot-plug EINT properties: **NOT FOUND** in the 66,152-file text scan.
- Samsung modem platform data file inspected; no direct SIM EINT reference: **CONFIRMED**.
- Proprietary modem firmware / indirect consumer behavior: **OUTSIDE AVAILABLE SOURCE EVIDENCE**.
- Whether to add `interrupt-parent = <&pio>`: **STILL NOT CONFIRMED**.

The warning is now fully localized to the exact target source combination, and the GPIO mapping is known. But the missing consumer prevents a safe conclusion about how the modem consumes the two-cell interrupt tuples. No DTS, DTBO, kernel configuration, or kernel source was modified. Keep the release gate at **HOLD**; compile and offline overlay application results do not establish runtime SIM behavior or device bootability.
