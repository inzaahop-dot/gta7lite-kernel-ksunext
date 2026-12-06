# C83 — Build #350 module outputs versus original stock config

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Source artifact: Build #350, run `47676527213`, artifact ID `16000666249`  
Artifact ZIP SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`  
Stock config: `T225-stock-config.txt`, Git blob `b1c9ccf88b12c75d20f5d65807d111806ec07c1d` from `work/t225-beye4-lld-validation`  
Scope: read-only comparison of the nine C76 module-valued options against the original checked-in stock config. No config edits, device access, module loading, or packaging.

## Result

**C83: PASS — all nine Build #350 module outputs correspond to options already set to `m` in the original checked-in stock config. The nine outputs are not newly introduced by KernelSU. This does not mean all nine belong in the stock vendor load list or are bound to active target hardware.**

This audit closes a provenance distinction left implicit in C75/C76: “not present in the audited vendor module archive” is not the same as “not selected by the stock kernel config.” Both facts can be true.

## Exact stock-config comparison

The original stock config was fetched from the exact Build #350 head branch. Its Git blob SHA is recorded above. The nine config mappings are taken from C76 and were checked against this stock config:

| Build #350 module | Config option | Original stock config |
|---|---|---|
| `sdhci.ko` | `CONFIG_MMC_SDHCI` | `m` |
| `sdhci-pltfm.ko` | `CONFIG_MMC_SDHCI_PLTFM` | `m` |
| `mt6359_battery.ko` | `CONFIG_BATTERY_MT6359` | `m` |
| `8250_of.ko` | `CONFIG_SERIAL_OF_PLATFORM` | `m` |
| `dummy_hcd.ko` | `CONFIG_USB_DUMMY_HCD` | `m` |
| `trace_mmstat.ko` | `CONFIG_MMSTAT_TRACER` | `m` |
| `tcp_htcp.ko` | `CONFIG_TCP_CONG_HTCP` | `m` |
| `tcp_westwood.ko` | `CONFIG_TCP_CONG_WESTWOOD` | `m` |
| `mt6359-accdet.ko` | `CONFIG_SND_SOC_MT6359_ACCDET` | `m` |

**Result: 9/9 stock config options are module-valued.** C76 provides the exact source Kconfig/Makefile provenance for each output; C71 explains the downstream MT6359 default-m behavior.

## Three different inventories — do not conflate

1. **Stock kernel configuration:** all nine options are selected as modules in the checked-in stock config.
2. **Build artifact module outputs:** Build #350 contains nine corresponding compiled module files, all with AArch64 ELF metadata and the expected target vermagic.
3. **Audited stock vendor module archive/load inventory:** C75 records ten vendor modules; only `trace_mmstat.ko` overlaps the nine Build #350 outputs.

These inventories answer different questions. A config value of `m` requests a module build; it does not prove that the stock firmware packages that module in its vendor module directory, lists it in a load file, or binds it to an enabled target DT node.

## Relationship to KernelSU

C81/C82 establish that the generated stock-control and KernelSU configs were both normalized by `olddefconfig` with the same tool capability environment. Within those generated configs, the only six differences are KSU-related. C82 separately identifies the RELR capability loss against the original checked-in stock config.

The nine module-valued options listed above are already `m` in the original stock config. Therefore their presence in Build #350 should not be attributed to KernelSU. The MT6359 module outputs likewise originate from the stock config/Kconfig defaults, not from the KernelSU patch.

## Corrected interpretation of C75/C77/C79

- C75's one-of-nine intersection with the audited vendor module set remains correct.
- C77/C79's hardware-relevance findings remain correct: the target DTB evidence identifies MT6357 PMIC nodes and MediaTek MSDC host nodes, while several generic/MT6359 outputs have no matching target compatible evidence.
- The fact that the stock config selects an option as `m` does not override a missing target DT binding or missing vendor load-list membership.
- Conversely, a module's absence from the audited vendor archive does not prove the stock kernel build never generated it.

No module should be removed from config, loaded, packaged, or replaced based on this report alone.

## Final disposition

**C83: PASS — 9/9 Build #350 module outputs trace to module-valued options in the original stock config.**  
**KernelSU attribution for these nine outputs: NOT SUPPORTED; the options pre-exist in stock config.**  
**Vendor module packaging: NOT APPROVED. Runtime loading: NOT TESTED.**  
**Overall project: HOLD / NO-GO — DO NOT FLASH.**
