# C69 — ACCDET source snapshot follow-up

Date: 2026-12-06  
Target: Samsung SM-T225 LTE / T225XXSBEYE4 / MT6765  
Scope: read-only examination of the existing C28 source artifact. No device operation or configuration change.

## Artifact provenance

Inspected the existing C28 GitHub Actions artifact:
- Run: `47683767056`
- Artifact ID: `16002162672`
- Downloaded ZIP SHA-256: `ae2ea68878088992678b16ae57c255eb96c55099eaee3fb76f77b8ad67b60de4`
- Source excerpt: `drivers/misc/mediatek/accdet/mt6357/accdet.c`
- Source SHA-256 (from artifact manifest): `bcc2f1e5e7744ae4e0256bc5891757fcc9ae814c975bcc1fc660f59306794b81`

The artifact is a curated source snapshot, not a complete kernel source tree.

## Findings

1. The source snapshot contains a distinct MT6357 ACCDET implementation at `drivers/misc/mediatek/accdet/mt6357/accdet.c`.
2. That implementation exports `accdet_read_audio_res` and `accdet_late_init`, matching two of the symbols previously reported as duplicate exports between the compiled `mt6359-accdet.ko` and `vmlinux`.
3. The implementation uses an externally defined `accdet_of_match` table. Its declaration is in `accdet.h`, but the definition is not present anywhere in the C28 artifact.
4. Therefore C28 strengthens the evidence that the source snapshot contains a target-family MT6357 ACCDET implementation, and explains the duplicate-export symbol names. It does **not** prove which exact object/module contains this source in the complete build, nor does it independently establish the OF compatible table.
5. The C28 artifact contains no `mt6359_battery` source, no `mt6359-accdet` source, and no `BATTERY_MT6359` / `SND_SOC_MT6359_ACCDET` Kconfig or Makefile definitions. Those two option provenance questions remain open.

## Interpretation

The generated MT6359-named ACCDET module should not be treated as target-required based on its filename or successful compilation. The available target evidence remains:
- MT6357-compatible ACCDET node in the target DTS;
- MT6357-specific child selected by the MT6357 MFD table;
- a separate MT6357 ACCDET source implementation in the C28 snapshot;
- absence of the MT6359 ACCDET module from the audited stock vendor module inventory and load lists;
- duplicate exports reported for the extra MT6359-named module.

This is strong static evidence against including the MT6359-named ACCDET module in a stock-matched target module set, but the missing `accdet_of_match` definition and complete build object mapping prevent a fully closed provenance chain.

No module configuration change is made or recommended here.

## Remaining blocker

To close the MT6359 battery and ACCDET Kconfig questions, the full exact source revision must be available for:
- the driver source that produces `mt6359_battery.ko`;
- the driver source that produces `mt6359-accdet.ko`;
- their Kconfig and Makefile entries;
- the definition of `accdet_of_match`;
- build object mapping showing which source files are linked into `vmlinux` and each module.

The current C27/C28 artifacts do not contain those files. Their absence is a hard evidence boundary; no assumptions are made from symbol names alone.

## Result

**C69: PARTIAL PASS — MT6357 ACCDET source and duplicate-export provenance strengthened; MT6359 battery/ACCDET Kconfig provenance remains blocked by missing source files.**

**Overall project status remains HOLD / NO-GO.** AVB acceptance, verified recovery/rollback, and runtime validation on the exact tablet are still unproven. All artifacts discussed here are compile/audit evidence only. No device-write operation was performed.
