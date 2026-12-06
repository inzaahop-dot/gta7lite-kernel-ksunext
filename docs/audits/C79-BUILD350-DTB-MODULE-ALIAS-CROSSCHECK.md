# C79 — Build #350 target DTB and module OF-alias cross-check

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Source artifact: Build #350, run `47676527213`, artifact ID `16000666249`  
Artifact ZIP SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`  
Scope: offline inspection of the archived combined target DTB, exact module metadata, kernel config, and built-in module inventory. No device access, module loading, source/config changes, or packaging.

## Result

**C79: PASS — the target MMC host path is identified as MediaTek MSDC, not the generic SDHCI module pair; the generated 8250 OF module has no matching compatible in the inspected target DTB; the MT6359 modules likewise have no target compatible match.**

This resolves important portions of the C77/C78 module relevance questions using exact Build #350 artifact contents. It remains static evidence and does not prove runtime probe or driver stability.

## Artifact identity and file hashes

| Artifact member | SHA-256 |
|---|---|
| `mt6765-plus-gta7lite-lte.dtb` | `ce36fdc9102c9359a567efd9114f787a502a42f0adfa693454574a3b4f896933` |
| `module-metadata-audit.txt` | `a884ce7cef7830f247146f419cc58ba21c6f3af218520f6e51ced42cb64ebd08` |
| `kernel-config` | `25855213887385fc3de9d16776dce2f23db48bea82d28bea772b597a4b954750` |
| `modules.builtin` | `1aece5a5777508e2ea4b98a8a89c17cbedd75b4fd43e120850a2d4618c87c9e4` |

The DTB was parsed as a flattened device tree (FDT), reading the structure and strings blocks and decoding each node's `compatible` property. The parsed combined DTB contains 492 nodes with compatible properties. This is an offline archive inspection, not a live-device tree capture.

## 1. MMC / SDHCI distinction

The combined target DTB contains these MediaTek MSDC controller nodes:

| Node | Compatible |
|---|---|
| `/msdc@11230000` | `mediatek,msdc` |
| `/msdc@11240000` | `mediatek,msdc` |
| `/msdc@11250000` | `mediatek,msdc2` |
| `/msdc@11260000` | `mediatek,msdc3` |

The Build #350 `modules.builtin` inventory contains:

`kernel/drivers/mmc/host/mediatek/ComboA/msdc.ko`

The archived config has `CONFIG_MMC=y` and `CONFIG_MMC_MTK_PRO=y`. The two generated generic SDHCI outputs are:
- `sdhci.ko`, with no OF alias in the module metadata;
- `sdhci-pltfm.ko`, with no OF alias in the module metadata and a dependency on `sdhci`.

**Interpretation:** the target DTB and built-in inventory point to the MediaTek MSDC host implementation for the target controllers. The generic SDHCI pair is not shown as the target controller binding and is not part of the audited stock vendor module set. Their compile presence is explained by `CONFIG_MMC_SDHCI=m`, not by evidence that the target DTB binds them.

This does not prove the built-in MSDC driver successfully probes at runtime; it only identifies the static target driver path in the archived build.

## 2. Serial / 8250 OF alias cross-check

The combined target DTB contains:
- `/serial@11020000`: `mediatek,mt6758-uart`, `mediatek,mt6577-uart`
- `/serial@11030000`: `mediatek,mt6758-uart`, `mediatek,mt6577-uart`

The generated `8250_of.ko` metadata lists OF aliases for:
- `ns8250`, `ns16450`, `ns16550a`, `ns16550`, `ns16750`, `ns16850`;
- NVIDIA Tegra20, NXP LPC3220, Ralink RT2880, Altera 16550 variants;
- `mediatek,mtk-btif`;
- Marvell MMP, TI DA830, and Nuvoton NPCM750 UART variants.

It does **not** list `mediatek,mt6758-uart` or `mediatek,mt6577-uart`. Those two compatible strings were not found in the `8250_of.ko` alias list. The target DTB's parsed compatible inventory also does not contain `mediatek,mtk-btif`.

**Interpretation:** the archived evidence does not support binding the generated `8250_of.ko` to the two target UART nodes. The exact config/object mapping from C76 remains valid, but hardware relevance is not demonstrated.

## 3. MT6359 versus target MT6357

The combined target DTB contains:
- `/pwrap@1000d000/main_pmic/pmic_accdet`: `mediatek,mt6357-accdet`
- `/pwrap@1000d000/main_pmic/mtk_gauge`: `mediatek,mt6357-gauge`

The generated `mt6359_battery.ko` exposes `mediatek,mt6359-gauge`; that compatible is not present in the parsed target DTB. C71 records the corresponding MT6359 Kconfig default provenance. The generated `mt6359-accdet.ko` is likewise not evidence of a target MT6359 ACCDET node; the target node is MT6357.

**Interpretation:** keep both MT6359 modules outside any target stock-matched module set. Do not infer a runtime problem or recommend a config change from this static result alone.

## Updated module relevance disposition

| Module output | C79 evidence result | Disposition |
|---|---|---|
| `sdhci.ko` | No target SDHCI compatible binding shown; target controllers are MediaTek MSDC and a built-in MSDC driver is present | Generic compile output; not target module-set evidence |
| `sdhci-pltfm.ko` | No target SDHCI compatible binding shown; helper depends on generic SDHCI core | Generic compile output; not target module-set evidence |
| `8250_of.ko` | Target UART compatibles do not match its listed OF aliases | Target binding not demonstrated |
| `mt6359_battery.ko` | Module alias is MT6359 gauge; target DTB has MT6357 gauge | No target compatible match |
| `mt6359-accdet.ko` | Target DTB identifies MT6357 ACCDET | No target MT6359 node match |
| `dummy_hcd.ko` | No target hardware binding is established by this cross-check | Auxiliary/test compile output |
| `tcp_htcp.ko` | Software congestion-control feature, not a DT hardware binding | Not a target hardware-driver requirement |
| `tcp_westwood.ko` | Software congestion-control feature, not a DT hardware binding | Not a target hardware-driver requirement |
| `trace_mmstat.ko` | C75 establishes stock vendor-set overlap | Stock overlap only; runtime replacement still unvalidated |

## Limits

- DTB and module metadata are from the compile artifact, not a live tablet capture.
- Compatible/alias matching is static and cannot prove that a driver probes successfully.
- The built-in MSDC inventory entry is not a runtime probe log.
- This report does not determine module load order, recommend config changes, or approve any module bundle.
- AVB, Samsung bootloader acceptance, recovery/rollback, and runtime validation remain independent release gates.

## Final disposition

**C79: PASS — static DTB-to-module relevance cross-check completed for MMC, serial, and PMIC cases.**  
**Generic SDHCI, 8250 OF, and MT6359 outputs are not supported as target stock module requirements by this artifact evidence.**  
**Module packaging: NOT APPROVED. Runtime loading: NOT TESTED.**  
**Overall project: HOLD / NO-GO — DO NOT FLASH.**
