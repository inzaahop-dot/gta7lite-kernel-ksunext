# C67 — MT6359-named EFUSE driver supports target MT6357

Date: 2026-12-06  
Target: Samsung SM-T225 LTE / T225XXSBEYE4 / MT6765  
Scope: reconcile the MT6359-named EFUSE Kconfig option with the target MT6357 device-tree binding, using the previously captured exact source audit C27 and PWRAP audit C28. Read-only; no device operation.

## Why this follow-up exists

C66 separated three settings that must not be treated as one issue:
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`
- `CONFIG_MT6359_EFUSE=y`

The first two produce extra MT6359 modules. The EFUSE option is a separate driver and must be assessed against its own OF bindings.

## Exact source evidence from C27

C27 captured the exact source file `drivers/nvmem/mt6359-efuse.c` from the pinned Samsung OSRC release-13155 mirror inputs. Its recorded SHA-256 is:

`eab549f14fa4e331d7e3348392be32167e4c662d841236b57e5e77ed68c9a42d`

C27's source inspection established:
- The driver OF match table includes `mediatek,mt6357-efuse` and maps it to `mt6357_efuse_data`.
- The same driver has a separate MT6359 match/data table.
- The MT6357 match uses MT6357-specific OTP base and clock-gating register offsets.
- The driver gets the parent MFD chip data and uses the inherited PMIC regmap.
- On successful probe, it registers a read-only NVMEM provider.
- The Kconfig option `CONFIG_MT6359_EFUSE` is tristate and depends on `MFD_MT6397` (or COMPILE_TEST); its historical name does not mean it is MT6359-only.

C28 independently closed the static MT6765 PWRAP selection chain:
`MT6765 Makefile selection → mtk-pmic-wrap.c → PWRAP regmap → MT6357 MFD → MT6357 EFUSE NVMEM`.

C27 and C28 source archives are pinned by SHA-256 in their reports. Those hashes establish byte integrity against the recorded pins, not Samsung-authenticated signatures.

## Build evidence

C27 records that Build #350 has:
- `CONFIG_MT6359_EFUSE=y`
- `kernel/drivers/nvmem/nvmem-mt6359-efuse.ko` listed in `modules.builtin`

Thus the driver is built into the kernel, not emitted as an independently loadable module. C65 also established that the #310 and #350 config files are byte-identical.

## Correct interpretation

**The MT6359-named EFUSE option is justified by the target MT6357 device-tree binding in the captured source.** It is a dual-compatible driver. Its name is historical and does not indicate that the board must contain an MT6359 PMIC.

Therefore:
- Do not disable `CONFIG_MT6359_EFUSE` solely because the tablet's PMIC is MT6357.
- Do not conflate this built-in NVMEM driver with the separate `mt6359_battery.ko` and `mt6359-accdet.ko` outputs.
- C67 does not establish that the NVMEM provider successfully probes or returns valid data at runtime.

## Remaining MT6359 module question

The C67 evidence does **not** resolve:
- why `CONFIG_BATTERY_MT6359=m` is selected;
- why `CONFIG_SND_SOC_MT6359_ACCDET=m` is selected;
- whether either module is referenced by an alternate target-specific load/request path.

C66 remains blocked on exact Kconfig/Makefile/driver source provenance for those two options. The duplicate exports and absence from the audited stock vendor module set remain valid reasons not to treat those modules as part of a stock-matched module inventory.

## Result

**C67: PASS — the MT6359-named EFUSE option is explained by the dual-compatible MT6357/MT6359 NVMEM driver.**

This is a static source/configuration result only. Runtime probe/read behavior remains untested. The battery and ACCDET module provenance remains open.

**Overall project status remains HOLD / NO-GO.** AVB acceptance, verified recovery/rollback, and runtime device compatibility remain unproven. No device-write operation was performed.
