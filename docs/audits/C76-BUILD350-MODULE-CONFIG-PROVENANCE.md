# C76 — Build #350 module/config provenance cross-check

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Source artifact: Build #350, run `47676527213`, artifact ID `16000666249`  
Artifact SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`  
Scope: read-only comparison of the archived `kernel-config` with the nine module records from C75. No config was changed and no module was loaded.

## Result

**C76: PASS — all nine generated module records have direct module-valued config entries in the archived Build #350 config. The previously unresolved `8250_of.ko` mapping is now traced to `CONFIG_SERIAL_OF_PLATFORM=m` and its exact Kconfig/Makefile rules.**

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
| `8250_of.ko` | `CONFIG_SERIAL_OF_PLATFORM=m` | Direct module-valued match; exact source Kconfig/Makefile mapping verified below |

The config also contains `CONFIG_SERIAL_8250=y` and `CONFIG_SERIAL_8250_FSL=y`. These are supporting 8250 settings; the module-valued `CONFIG_SERIAL_OF_PLATFORM=m` is the direct control for `8250_of.ko`.

## Exact source mapping for the previously unresolved outputs

The source repository `gta7lite/android_kernel_samsung_ot8` at commit `4497b6897b9d97053bcd99c2551ef2356cb69278` supplies the exact relevant lines:

- `drivers/tty/serial/8250/Kconfig` (SHA-1 Git blob `f005eaf8bc57aab704adffc21258f8ee5e8cabbf`) defines `config SERIAL_OF_PLATFORM` as a tristate and depends on `SERIAL_8250 && OF`.
- `drivers/tty/serial/8250/Makefile` (SHA-1 Git blob `18751bc63a848ec6c806415eefd3c4088df06c3e`) maps `obj-$(CONFIG_SERIAL_OF_PLATFORM) += 8250_of.o`.
- `kernel/trace/Kconfig` (SHA-1 Git blob `920967ca5655820fc65f18120555355ebac6f9ed`) defines `config MMSTAT_TRACER` as a tristate with `default m`.
- `kernel/trace/Makefile` (SHA-1 Git blob `4be626cf82653884cab5721cb39679f3784c4c9f`) maps `obj-$(CONFIG_MMSTAT_TRACER) += trace_mmstat.o`.

The archived Build #350 config contains `CONFIG_SERIAL_OF_PLATFORM=m` (line 2641) and `CONFIG_MMSTAT_TRACER=m` (line 5855). Thus both module outputs now have a direct config-to-object mapping. The source commit and file hashes are recorded so the source evidence is reproducible.

## Interpretation

- A module-valued config option explains why a module can appear in the compile output; it does not prove that the stock firmware loads it.
- Config presence does not establish that a driver matches the target's active hardware description.
- C71 shows why the two MT6359-named outputs can be produced by downstream `default m` settings even though the target's audited PMIC path is MT6357.
- C75 shows that eight of the nine generated outputs are outside the audited stock vendor module set. The one overlap, `trace_mmstat.ko`, is not automatically approved for replacement or loading; ABI, dependency, and runtime evidence remain separate gates.
- The `8250_of.ko` mapping is now resolved at the pinned source commit; the remaining boundary is hardware relevance and runtime behavior, neither of which follows from config selection alone.

## Safe next evidence

No config edits should be inferred from this report alone. The next meaningful module work is to assess the hardware relevance of non-stock compile outputs against target device-tree and stock module-load evidence, without turning compile outputs into a proposed module bundle.

## Final disposition

**Nine direct config/module matches: PASS.**  
**Module packaging: NOT APPROVED. Runtime loading: NOT TESTED.**

**Overall project remains HOLD / NO-GO — DO NOT FLASH.**
