# Build #335 — duplicate MediaTek exports and PMIC configuration audit

Date: 2026-12-06  
Workflow run: [47643006987](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47643006987)  
Branch: `work/t225-beye4-lld-validation`  
Target: Samsung SM-T225 LTE, Android 14, `T225XXSBEYE4`, Linux `4.19.191-28847731-abT225XXSBEYE4`

## Scope

Read-only review of the archived Build #335 text evidence. No kernel source, configuration, device partition, or firmware was modified by this audit.

## Finding 1 — three duplicate exported symbols are confirmed

The build log records three MODPOST warnings:

- `tpd_get_boot_mode`: exported in `vmlinux` and `drivers/power/supply/mt6359_battery.ko`.
- `accdet_read_audio_res`: exported in `vmlinux` and `sound/soc/codecs/mt6359-accdet.ko`.
- `accdet_late_init`: exported in `vmlinux` and `sound/soc/codecs/mt6359-accdet.ko`.

The provider audit confirms that each symbol has a kernel-image definition and a module definition. For all three, the CRC recorded in the module matches the CRC recorded in `vmlinux`. This is evidence of matching symbol-version metadata; it is **not** proof that duplicate export registration is harmless at runtime.

The build itself completed successfully despite these warnings. The warnings are therefore not compile blockers, but they remain an unresolved module/export hygiene issue and must not be silently treated as a clean MODPOST result.

## Finding 2 — MT6357 and MT6359 options are enabled simultaneously

The archived generated configuration/dependency audit records:

| Option | Value |
|---|---:|
| `CONFIG_MTK_SND_SOC_CODEC` | `"mt6357"` |
| `CONFIG_BATTERY_MT6357` | `y` |
| `CONFIG_BATTERY_MT6359` | `m` |
| `CONFIG_SND_SOC_MT6357_ACCDET` | `y` |
| `CONFIG_SND_SOC_MT6359_ACCDET` | `m` |

The source Makefiles show that both battery variants and both ACCDET variants can be built from this configuration. The three duplicate warnings point specifically to the MT6359 modules whose exports are already present in the linked kernel image.

This establishes a configuration-level overlap. It does **not** establish which PMIC silicon is physically populated on the user's tablet. A codec config string or presence of a driver in the build is not sufficient hardware identification.

## Assessment

- The duplicate exports are real and directly evidenced by the linker/MODPOST outputs.
- Matching CRCs reduce concern about a symbol-version mismatch, but do not resolve duplicate-provider semantics or prove runtime module loading.
- The current config appears internally over-inclusive: MT6357 is selected as the codec and built in for battery/ACCDET, while corresponding MT6359 battery/ACCDET modules are also enabled.
- It would be premature to disable MT6359 options solely from this report. First establish the exact board PMIC/compatible data from the SM-T225 BEYE4 device tree and compare with the stock firmware's own module/config inventory.
- No changes to PMIC config or driver source are recommended in this audit. Preserve the existing build as compile-only evidence until hardware identity and device-tree bindings are independently confirmed.

## Required follow-up evidence

1. Inspect the exact BEYE4 base DTB and relevant PMIC/MFD/codec nodes, including compatible strings and phandle relationships.
2. Compare the stock firmware's shipped modules and module load metadata against the candidate build's MT6357/MT6359 driver inventory.
3. Re-run the static export-provider audit after the hardware mapping is established; record any deliberate duplicate export policy explicitly.
4. Keep runtime claims out of the report until supported by device-side logs. Compilation and CRC parity do not demonstrate successful probe, battery reporting, charging, audio accessory detection, or module loading.

## Status

**HOLD — compile-only; not device-tested; not installation-ready.**  
No flashable package is produced or approved by this audit.
