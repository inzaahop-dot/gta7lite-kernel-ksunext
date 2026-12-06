# C26 — MT6357 EFUSE dependency-chain audit

## Scope

Continue C25 by checking the exact recovered stock FDT's PMIC/EFUSE hierarchy and the source evidence available in Build #350. The goal is to distinguish confirmed structural dependencies from driver internals that are not present in the retained source excerpts.

Read-only audit only. No config, DTS, kernel source, build workflow, artifact, or device state was changed.

## Exact input

Build #350 artifact: `t225-build350.zip`, entry `mt6765-base.dtb`.

- Size: 407,313 bytes
- SHA-256: `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`
- Hash matches the recovered stock base FDT recorded in C8.

The FDT header, structure block, and strings block were parsed and validated before extracting node properties.

## Exact stock FDT hierarchy

The relevant path is:

```text
/pwrap@1000d000
  compatible = "mediatek,mt6765-pwrap", "syscon"
  reg = <0x0 0x1000d000 0x0 0x1000>
  clocks = <0x24 0x25 0x2 0x26 0x7c>

/pwrap@1000d000/main_pmic
  compatible = "mediatek,mt6357"

/pwrap@1000d000/main_pmic/pmic_efuse
  compatible = "mediatek,mt6357-efuse"
  #address-cells = <1>
  #size-cells = <1>
  phandle = <0x28>
```

The `pmic_efuse` child has no explicit `reg`, `status`, `clocks`, `power-domains`, `nvmem-cells`, or `nvmem-cell-names` property in the recovered stock FDT. Its parent is the PMIC node, itself nested below the MT6765 PMIC-wrapper node.

The separate SoC devinfo EFUSE node is `/efuse@11c50000`, compatible `mediatek,devinfo`; it is not the PMIC EFUSE node and must not be conflated with it.

## What the retained source/build evidence establishes

1. C24 and Build #350 establish `CONFIG_MT6359_EFUSE=y` in the captured stock and KernelSU configs.
2. Build #350 `modules.builtin` lists `kernel/drivers/nvmem/nvmem-mt6359-efuse.ko`; this driver is linked into the kernel, not shipped as a separate loadable module.
3. Build #350 `System.map` includes the driver's probe/read/init symbols. The kernel read-only data includes both `mediatek,mt6359-efuse` and `mediatek,mt6357-efuse` compatible strings.
4. The retained target DTS source audit shows the target MT6765 DTS includes `mediatek/mt6357.dtsi`; that source contains a `mediatek,mt6357-efuse` node definition. The exact stock FDT independently confirms the MT6357 compatible.
5. The PMIC wrapper node has a register range and clock references in the stock FDT. The EFUSE node is structurally nested under the PMIC, which is nested under that wrapper.
6. The retained audit excerpts do not include the full `drivers/nvmem/mt6359-efuse.c` implementation, its Kconfig/Makefile context, or the complete MT6357 PMIC MFD/regmap source path. Therefore they do not prove which regmap/provider calls the driver uses, how its register offsets are addressed, or whether the parent MFD creates the required child device successfully.

## Dependency assessment

| Link | Evidence | Status |
|---|---|---|
| Stock FDT identifies PMIC as MT6357 | Exact compatible at `main_pmic` | CONFIRMED |
| Stock FDT identifies PMIC EFUSE as MT6357 | Exact compatible at `pmic_efuse` | CONFIRMED |
| PMIC is nested below MT6765 PWRAP | Exact node hierarchy | CONFIRMED |
| PWRAP has a register range and clock references | Exact FDT properties | CONFIRMED |
| EFUSE child has its own `reg` range | No `reg` property found | NOT PRESENT |
| EFUSE child advertises NVMEM cells | No `nvmem-cells` properties found on node | NOT PRESENT |
| Driver obtains registers through parent regmap / MFD | Full driver and parent source not retained in available excerpts | UNVERIFIED |
| PMIC MFD successfully instantiates EFUSE child | Requires source/runtime evidence beyond the FDT hierarchy | UNVERIFIED |
| Driver probes and reads EFUSE on device | No runtime logs or sysfs/NVMEM evidence | NOT TESTED |

The absence of a child `reg` property is not automatically an error: a PMIC subfunction may access parent registers through a shared regmap rather than a standalone MMIO range. That interpretation is plausible for this hierarchy but cannot be asserted without inspecting the exact driver and parent MFD implementation.

Likewise, absence of an explicit `status` property does not mark the node disabled under normal OF conventions; it is not proof that the corresponding platform device was instantiated or that probe succeeded.

## Decision

- Preserve the captured stock configuration. C26 does not justify changing `CONFIG_MT6359_EFUSE`.
- Do not disable or rename the built-in driver based on its object filename. The exact target compatible is MT6357 and the linked driver's match strings include MT6357.
- Do not infer that the separate MT6359 battery or ACCDET modules are needed; C23's duplicate-export and stock-module findings remain independent.
- Do not add a `reg` property or NVMEM cells to the DT. The available evidence does not justify inventing binding data.
- Keep the device/release gate **HOLD**.

## Remaining source-level work

To close the static dependency chain, retrieve and inspect the exact pinned Samsung OSRC source files:
- `drivers/nvmem/mt6359-efuse.c` (or the exact file path reported by the pinned source tree)
- its Kconfig and Makefile entry
- the MT6357 PMIC MFD core and child-cell definitions
- the MT6765 PWRAP driver and its regmap registration
- the matching MT6357 PMIC binding/documentation, if present in that source revision

The inspection must establish the driver's `of_match_table`, probe prerequisites, regmap acquisition method, register/cell layout, and how the PMIC MFD creates the EFUSE child. A successful static match is not a runtime probe result.

## Conclusion

C26 confirms the exact stock DT hierarchy and the MT6357 EFUSE compatible. It also confirms the EFUSE node is a PMIC child without its own MMIO `reg` property, so the likely register-access path must be resolved from the PMIC MFD/regmap source. The current retained source excerpts are insufficient to close that final link. No device operation or runtime claim is made.
