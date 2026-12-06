# C23 — PMIC Kconfig Provenance and Target Evidence

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Evidence: Build #350, run 47676527213, artifact 16000666249  
Scope: static-only source/configuration reconciliation. No device operation, source config mutation, module loading, or deployment packaging.

## Executive result

**The MT6359 modules are explained by generic Kconfig defaults, not by demonstrated SM-T225 board selection. The captured stock config itself enables them as modules.** Target DT evidence points to MT6357. This identifies a configuration/source hygiene issue inherited from the stock config, not proof that the modules are active at runtime.

Do not silently edit the captured stock config. Do not load or package either MT6359 module. Device readiness remains HOLD.

## Build #350 provenance

- Workflow run #350 / 47676527213
- Commit: 733a3a6008bb43b3297a422a54f5b2abf3a02de9
- Artifact: t225-beye4-kernelsu-compile-only, ID 16000666249
- Artifact SHA-256: f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927
- Downloaded artifact was independently hashed and matched the GitHub digest.

## 1. Configuration provenance

The artifact contains kernel-config, kernel-config-ksu, and kernel-config-stock-baseline. All three have identical PMIC selections:

- CONFIG_BATTERY_MT6357=y
- CONFIG_BATTERY_MT6359=m
- CONFIG_MFD_MT6397=y
- CONFIG_CHARGER_TYPE_MT6357=y
- CONFIG_REGULATOR_MT6357=y
- CONFIG_MTK_SND_SOC_CODEC="mt6357"
- CONFIG_SND_SOC_MT6357_ACCDET=y
- CONFIG_SND_SOC_MT6359_ACCDET=m
- CONFIG_MT6359_EFUSE=y
- CONFIG_SND_SOC_MT6359 is not set
- All listed CONFIG_MTK_PMIC_CHIP_MT635x selectors, including MT6357 and MT6359, are not set.

The PMIC settings are identical in the stock-baseline and KernelSU configs. KernelSU integration did not introduce the MT6359 selections.

## 2. Why Kbuild emits the MT6359 modules

Build #350 archives the source Kconfig and Makefile excerpts.

### Battery driver

source/drivers/power/supply/Kconfig defines BATTERY_MT6357 and BATTERY_MT6359 as tristate options. Both depend on MFD_MT6397 and NET; both have default m.

source/drivers/power/supply/Makefile maps CONFIG_BATTERY_MT6357 to mt6357_battery.o and CONFIG_BATTERY_MT6359 to mt6359_battery.o.

Because MFD_MT6397=y and the captured config sets BATTERY_MT6359=m, Kbuild builds mt6359_battery.ko.

### ACCDET driver

source/sound/soc/codecs/Kconfig defines SND_SOC_MT6357_ACCDET and SND_SOC_MT6359_ACCDET as tristate options with default m. The inspected option definitions do not express a board-specific MT6359 dependency.

source/sound/soc/codecs/Makefile maps CONFIG_SND_SOC_MT6359_ACCDET to mt6359-accdet.o, so the captured =m selection emits mt6359-accdet.ko.

The generic defaults explain why these options can be present in a broad vendor kernel config even when the target board DTS uses MT6357. They do not prove that the MT6359 drivers bind to hardware or are requested by Android at boot.

## 3. Target device evidence favors MT6357

The Build #350 source audit records:

- The target MT6765 DTS contains a PMIC node with compatible = "mediatek,mt6357".
- That DTS includes mediatek/mt6357.dtsi.
- The generic mt6359.dtsi was found included by the inspected MT6779 EVB DTS, not by the inspected target MT6765 DTS.
- The recovered stock SM-T225 boot FDT audit records compatible = "mediatek,mt6357" and MT6357 battery/charger/ACCDET-related nodes.
- The previously inspected Tab A7 Lite board common source chain selects OT8 battery/audio includes; no inclusion of the separate generic MT6359 DTSI was found.

This is strong static evidence for MT6357 on the target, but source DTS and recovered boot FDT remain separate evidence inputs. It does not prove all PMIC functions or runtime service paths.

## 4. Duplicate exports and module-load boundary

Build #350 records three duplicate export pairs:

| Symbol | Built-in provider | Extra module provider |
|---|---|---|
| tpd_get_boot_mode | vmlinux | mt6359_battery.ko |
| accdet_read_audio_res | vmlinux | mt6359-accdet.ko |
| accdet_late_init | vmlinux | mt6359-accdet.ko |

The CRCs match, but Samsung's audited loader rejects a module that re-exports a symbol already present in the kernel export namespace. The exact BEYE4 vendor module inventory and modules.load audited earlier do not include either MT6359 module. No explicit normal-boot init reference was found in the inspected scripts; absence from those paths does not rule out every alternate service or binary request.

**Disposition:** do not load, package, or add either MT6359 module to a vendor load manifest. Their presence in a CI artifact is only a consequence of the captured config and generic Kbuild rules.

## 5. What must not be changed based on this audit

- Do not change the captured stock config merely to silence MODPOST warnings.
- Do not force BATTERY_MT6359=n or SND_SOC_MT6359_ACCDET=n without a controlled config provenance study and full dependency analysis.
- Do not infer that CONFIG_MT6359_EFUSE=y means the MT6359 battery or ACCDET modules are required; this is a separate symbol and its consumers must be traced independently.
- Do not treat matching CRCs, successful compilation, or matching vermagic as proof of module loadability.
- Do not create a deployment module bundle from the nine CI outputs.

## 6. Remaining narrow questions

1. Trace all references and consumers of CONFIG_MT6359_EFUSE and determine whether any are compiled into the target MT6357 path.
2. Determine why the captured stock config has both generic ACCDET variants enabled despite the target's MT6357 DTS, including whether this is an upstream/vendor-wide default or an explicit defconfig choice.
3. Reconcile the complete exact-firmware vendor init/service/binary request surface for the two MT6359 module filenames. The current inspected paths are not exhaustive.
4. Keep PMIC runtime binding, battery/charging behavior, headset detection, and module loading untested until separately validated on the exact device.

## Gate conclusion

| Gate | Result |
|---|---|
| Build #350 compile-only | PASS |
| PMIC selections unchanged by KernelSU | PASS |
| Generic Kconfig default explanation | PASS |
| Target stock FDT PMIC identity | MT6357 evidenced |
| Target MT6359 hardware requirement | NOT ESTABLISHED |
| MT6359 modules in audited stock vendor module manifest | NO |
| Duplicate-export load hazard if requested | CONFIRMED from Samsung loader source |
| Complete alternate request-path exclusion | OPEN |
| Runtime PMIC/module behavior | NOT TESTED |
| Device readiness | **HOLD** |

**C23 conclusion:** the MT6359 build outputs are inherited generic Kconfig selections, not evidence of target-board need. Preserve the stock evidence, keep those modules out of any deployment plan, and continue the source-level audit. No flashable package or device modification is authorized.
