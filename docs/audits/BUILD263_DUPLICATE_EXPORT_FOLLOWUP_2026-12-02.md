# Build #263 duplicate-export follow-up — 2026-12-02

## Evidence reviewed

Re-opened artifact `t225-beye4-kernelsu-compile-only` from Actions run #263 (artifact ID `15588538167`). This is static build evidence only.

The artifact's configuration/dependency audit records:

- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`

The duplicate-export provider audit maps all three warnings to a built-in `vmlinux` provider and a same-named export in an MT6359 module:

| Symbol | Built-in provider | Module provider | CRC |
|---|---|---|---|
| `tpd_get_boot_mode` | `vmlinux` | `mt6359_battery.ko` | `0x9a80b8a9` |
| `accdet_read_audio_res` | `vmlinux` | `mt6359-accdet.ko` | `0x3746acd8` |
| `accdet_late_init` | `vmlinux` | `mt6359-accdet.ko` | `0x80c9cb7b` |

The provider audit shows identical CRC values for each built-in/module pair. The stock and KSU `Module.symvers` evidence lists these symbols as `vmlinux` exports.

## Interpretation

These are not three random KernelSU-induced symbol changes. They arise in a mixed-PMIC configuration where the MT6357 battery/accdet variants are built in while MT6359 variants are modules. Both variants expose identically named interfaces.

Matching CRCs establish type/signature compatibility as represented by modversions; they do **not** prove that the MT6357 and MT6359 implementations are behaviorally interchangeable. Nor does this static artifact prove whether any runtime module depends on resolving one of these names from the MT6359 module.

No source change is made based solely on these warnings. Removing exports or changing the PMIC Kconfig selection without checking the target's actual PMIC/device tree and downstream consumers could break hardware support.

## Required follow-up before distribution

1. Confirm from the T225 BEYE4 device tree and shipped vendor module set which PMIC variant is actually used and whether MT6357 built-in plus MT6359 modules is intentional.
2. Trace all in-tree and out-of-tree consumers of the three symbols; distinguish imports from mere duplicate definitions.
3. Compare the MT6357 and MT6359 function bodies and call contracts; CRC equality is insufficient.
4. If the duplicate exports are confirmed unnecessary, prepare a minimal source/Kconfig change and rerun the stock-control and KSU builds, MODPOST, Module.symvers, and module preflight.
5. Keep runtime load and device validation as separate gates.

## Decision

**No regression attributable to KernelSU is demonstrated by these duplicate-export warnings, but they remain an unresolved vendor-source/configuration issue.** Do not suppress the warnings or remove exports until the consumer and PMIC audit is complete. This report does not change the overall **HOLD — DO NOT FLASH** status.
