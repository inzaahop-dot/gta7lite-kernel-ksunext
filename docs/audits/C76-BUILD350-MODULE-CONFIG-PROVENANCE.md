# C76 — Build #350 module/config provenance cross-check

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Source artifact: Build #350, run `47676527213`, artifact ID `16000666249`  
Artifact SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`  
Scope: read-only comparison of the archived `kernel-config` with the nine module records from C75. No config was changed and no module was loaded.

## Result

**C76: PARTIAL PASS — eight of the nine generated module records have direct corresponding module-valued config entries in the archived Build #350 config. The `8250_of.ko` mapping is not established by the available config excerpt.**

This is a provenance cross-check, not a recommendation to change config. It does not establish that any generated module belongs in the stock vendor load set. C75 remains authoritative for the stock-set intersection: only `trace_mmstat.ko` overlaps the audited ten-module stock vendor inventory.

## Evidence identity

- Archived `kernel-config` size: 158,881 bytes
- `kernel-config` SHA-256: `25855213887385fc3de9d16776dce2f23db48bea82d28bea772b597a4b954750`
- The same config digest was recorded in C65 for the Build #310/#350 PMIC configuration parity check.
- Build #350 module metadata inventory: nine modules, detailed with per-module SHA-256 in [C75](C75-BUILD350-MODULE-SET-BOUNDARY.md).

## Direct module/config matches

| Module output | Archived config entry | Assessment |
|---|---|---|
| `sdhci.ko` | `CONFIG_MMC_SDHCI=m` | Direct module-valued match |
| `sdhci-pltfm.ko` | `CONFIG_MMC_SDHCI_PLTFM=m` | Direct module-valued match |
| `mt6359_battery.ko` | `CONFIG_BATTERY_MT6359=m` | Direct module-valued match; exact downstream Kconfig default provenance is in C71 |
| `dummy_hcd.ko` | `CONFIG_USB_DUMMY_HCD=m` | Direct module-valued match |
| `trace_mmstat.ko` | `CONFIG_MMSTAT_TRACER=m` | Direct module-valued match |
| `tcp_htcp.ko` | `CONFIG_TCP_CONG_HTCP=m` | Direct module-valued match |
| `tcp_westwood.ko` | `CONFIG_TCP_CONG_WESTWOOD=m` | Direct module-valued match |
| `mt6359-accdet.ko` | `CONFIG_SND_SOC_MT6359_ACCDET=m` | Direct module-valued match; exact downstream Kconfig default provenance is in C71 |
| `8250_of.ko` | No exact module-valued `8250_of` option found in the archived config text | Unresolved; do not infer a config mapping |

The config also contains `CONFIG_SERIAL_8250=y` and `CONFIG_SERIAL_8250_FSL=y`. Those built-in settings are recorded as context only; they do not, by themselves, prove which Kbuild rule emitted the separate `8250_of.ko` output. The exact downstream Kconfig/Makefile provenance for that output was not present in the inspected excerpt.

## Interpretation

- A module-valued config option explains why a module can appear in the compile output; it does not prove that the stock firmware loads it.
- Config presence does not establish that a driver matches the target's active hardware description.
- C71 shows why the two MT6359-named outputs can be produced by downstream `default m` settings even though the target's audited PMIC path is MT6357.
- C75 shows that eight of the nine generated outputs are outside the audited stock vendor module set. The one overlap, `trace_mmstat.ko`, is not automatically approved for replacement or loading; ABI, dependency, and runtime evidence remain separate gates.
- The unresolved `8250_of.ko` config mapping must remain unresolved until the exact Build #350 downstream source Kconfig and Makefile lines are available.

## Safe next evidence

A future source-only follow-up may inspect the exact Build #350 downstream Kconfig/Makefile provenance for `8250_of.ko` and `MMSTAT_TRACER`, then compare their target selection with the exact stock DTS and stock module metadata. No config edits should be inferred from this report alone.

## Final disposition

**Eight direct config/module matches: PASS. One module mapping (`8250_of.ko`): UNRESOLVED.**  
**Module packaging: NOT APPROVED. Runtime loading: NOT TESTED.**

**Overall project remains HOLD / NO-GO — DO NOT FLASH.**
