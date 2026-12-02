# Build #263 duplicate-export root-cause audit — 2026-12-02

## Result

The three MODPOST duplicate-export warnings are reproduced in **both** the stock-config control build and the KernelSU build from run #263. They are therefore a pre-existing source/configuration property, not a KernelSU-specific regression.

The two build logs contain the same three warnings:

- `drivers/power/supply/mt6359_battery: 'tpd_get_boot_mode' exported twice. Previous export was in vmlinux`
- `sound/soc/codecs/mt6359-accdet: 'accdet_read_audio_res' exported twice. Previous export was in vmlinux`
- `sound/soc/codecs/mt6359-accdet: 'accdet_late_init' exported twice. Previous export was in vmlinux`

## Source-level cause

Source reviewed at upstream `gta7lite/android_kernel_samsung_ot8`, commit `4497b6897b9d97053bcd99c2551ef2356cb69278`.

### Battery symbol

`drivers/power/supply/mtk_battery.c` defines and exports `tpd_get_boot_mode()`.

The power-supply Makefile links the same common object set into both aggregates:

- `mt6357_battery-objs := ... mtk_battery.o ...`
- `mt6359_battery-objs := ... mtk_battery.o ...`

With `CONFIG_BATTERY_MT6357=y` and `CONFIG_BATTERY_MT6359=m`, the common object is present in the built-in MT6357 battery path and again in the MT6359 module. This accounts for the built-in/module duplicate export.

### ACCDET symbols

Both `sound/soc/codecs/mt6357-accdet.c` and `sound/soc/codecs/mt6359-accdet.c` independently define and export:

- `accdet_read_audio_res(unsigned int)`
- `accdet_late_init(unsigned long)`

The two function bodies are byte-for-byte identical after extracting the function definitions from the reviewed source revision. The stock configuration selects `CONFIG_SND_SOC_MT6357_ACCDET=y` and `CONFIG_SND_SOC_MT6359_ACCDET=m`, so the MT6357 implementation is built into vmlinux and the MT6359 implementation is also exported by its module.

The MODPOST report shows matching CRCs for each built-in/module pair. This supports compatible prototypes under modversions but does not establish that the implementations are interchangeable in all runtime states.

## Target-device evidence

The upstream MT6765 device tree used by the gta7lite target identifies the main PMIC as `mediatek,mt6357` and includes `mt6357.dtsi`. The DTS exposes the PMIC's MT6357-related battery/ACCDET nodes. The target defconfig sets the codec family string to `mt6357`.

This confirms that MT6357 is the primary target path. It does not by itself prove that the MT6359 compatibility modules are never packaged or loaded by the shipped firmware.

The stock config snapshot used for Build #263 has the same mixed settings:
- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`

## Decision

**Classify the three warnings as inherited stock-baseline warnings, not KernelSU regressions.** No source or Kconfig change is justified for the KernelSU patchset on this evidence.

Do not remove the MT6359 modules or change the stock configuration just to silence MODPOST: doing so would create an unvalidated divergence from the shipped kernel configuration and may remove compatibility support. A future cleanup should be a separate vendor-source change, with target module inventory and runtime dependency evidence.

The overall release gate remains **HOLD — DO NOT FLASH** for the separate AVB/signing and device-runtime reasons. This audit does not claim that a kernel image is bootable or authenticated.
