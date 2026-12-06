# C24 — MT6359 EFUSE Built-in Driver and DT Binding Audit

Date: 2026-12-06  
Baseline: Build #350 artifact 16000666249  
Scope: static artifact inspection only.

## Executive finding

C23 identified CONFIG_MT6359_EFUSE=y as a separate symbol needing trace. Build #350 confirms that this option is not merely an unused config label: the resulting kernel includes a built-in NVMEM driver named nvmem-mt6359-efuse, with probe/init symbols and the compatible string mediatek,mt6359-efuse present in vmlinux read-only data.

This is a stronger finding than the earlier assumption that MT6359_EFUSE was unrelated. However, the available evidence does not establish that the exact SM-T225 stock FDT contains a matching compatible node or that the driver binds at runtime. Therefore the target-specific status is **built-in driver present; DT match/runtime binding unproven**.

## Evidence from Build #350

Artifact: t225-beye4-kernelsu-compile-only  
Artifact SHA-256: f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927

### Config
All three archived configs (kernel-config, kernel-config-ksu, kernel-config-stock-baseline) contain:
- CONFIG_MT6359_EFUSE=y

The setting is inherited by the stock-control and KernelSU variants; KernelSU does not introduce it.

### Built-in inventory
modules.builtin contains:
- kernel/drivers/nvmem/nvmem-mt6359-efuse.ko

Because it appears in modules.builtin rather than the generated .ko list, it is built into the kernel image, not a separately loadable module in this artifact.

### Linked symbols
System.map contains:
- mt6359_efuse_probe
- mt6359_efuse_read
- mt6359_efuse_driver_init
- mt6359_efuse_driver_exit
- mt6359_efuse_driver
- mt6359_efuse_of_match

It also contains an initcall entry for mt6359_efuse_driver_init.

### Compatible strings
The archived vmlinux-rodata.bin contains:
- mediatek,mt6359-efuse
- mediatek,mt6357-efuse

The same strings are present in the stock-baseline rodata. This further confirms the EFUSE driver support is inherited from the captured stock configuration, not added by KernelSU.

## Target-tree comparison

The previously recovered stock SM-T225 boot FDT audit records MT6357 as the PMIC family and records MT6357 battery/charger/ACCDET-related nodes. The Build #350 source audit records that the target MT6765 DTS includes mt6357.dtsi, while the inspected mt6359.dtsi is included by an MT6779 EVB DTS, not the target MT6765 DTS.

The current evidence does not include a complete, machine-readable listing of every compatible property in the exact recovered stock FDT specifically searched for mediatek,mt6359-efuse and mediatek,mt6357-efuse, nor a runtime driver bind record. The presence of a compatible string in vmlinux only proves the driver can match such a node; it does not prove that the target DT contains one.

## Interpretation

- MT6359 battery and ACCDET modules: generic Kconfig defaults emit separate modules and create duplicate exports; they are absent from the audited stock vendor module manifest. Do not package/load them.
- MT6359 EFUSE: a separate built-in NVMEM driver is present. It must not be conflated with the MT6359 battery/ACCDET modules.
- The driver may include match entries for multiple PMIC variants, including MT6357 and MT6359. The actual target binding depends on the exact DT node and its compatible string.
- No conclusion about actual EFUSE read activity, calibration use, battery behavior, or hardware binding is made.

## Required next evidence

1. Mechanically search the complete recovered stock FDT for both EFUSE compatible strings and record the exact node path and status property if present.
2. Compare the exact target MT6765 compiled DTB and recovered stock FDT EFUSE nodes, including compatible, reg, nvmem cells, and parent PMIC relationship.
3. If a target-compatible node exists, inspect the driver match table and binding requirements from the exact source revision.
4. Keep runtime binding unclaimed unless an actual device-side driver bind record is supplied.

## Gate

| Check | Result |
|---|---|
| CONFIG_MT6359_EFUSE in stock baseline | YES |
| Built-in NVMEM MT6359 EFUSE driver | CONFIRMED |
| Probe/init symbols linked | CONFIRMED |
| MT6359 and MT6357 EFUSE compatible strings in kernel rodata | CONFIRMED |
| Exact SM-T225 stock FDT matching EFUSE node | OPEN |
| Runtime driver binding / EFUSE reads | NOT TESTED |
| MT6359 battery/ACCDET modules approved for loading | NO |
| Device readiness | HOLD |

**Conclusion:** retain CONFIG_MT6359_EFUSE as captured pending exact DT-node reconciliation. Do not disable it merely because the main PMIC identity is MT6357. Equally, do not claim the driver binds to the target. No config edits, flashable artifacts, or device operations are authorized.
