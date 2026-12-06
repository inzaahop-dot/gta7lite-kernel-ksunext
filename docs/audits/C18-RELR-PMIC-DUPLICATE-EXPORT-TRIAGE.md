# C18 — Remaining static configuration and PMIC/module risk triage

Date: 2026-12-06  
Target: SM-T225 LTE / gta7lite / T225XXSBEYE4 / Linux 4.19.191  
Baseline: Build #346 (run `47662096402`), independently reproduced at Run #349 (run `47666649017`)  
Scope: read-only triage of unresolved RELR config/tool capability, duplicate PMIC exports, and PMIC selection evidence.

## Executive result

**NO NEW BUILD OR DEVICE CHANGE REQUIRED. THREE STATIC ITEMS REMAIN OPEN.**

The Build #346 and Run #349 evidence files for these topics are identical. The issues are therefore reproducible observations, not a one-off report discrepancy.

## 1. RELR config and toolchain capability

The stock-vs-build config diff records:

- Stock captured `CONFIG_TOOLS_SUPPORT_RELR=y`
- KernelSU build config: `CONFIG_TOOLS_SUPPORT_RELR` absent

The diagnostic `relr-toolchain-diagnostic.txt` records:

- Pinned LLVM tool probe exit: 0
- Default tool probe exit: 1
- Result: `LLVM_TOOLS_PASS_DEFAULT_TOOLS_FAIL`

This proves the pinned LLVM tool set passes the RELR capability probe while the default tool set does not. It does **not** prove that the final kernel image is incompatible, nor does it explain why the stock config option is absent in the generated build config. The final linked output and exact stock config evidence are reproducible, but the semantic disposition of this config delta is still missing.

**Disposition:** open as a config-parity item, but not established as an actual relocation-format or boot blocker. C19 identifies the likely default GNU `nm` probe false negative; C20 confirms neither compared config records `CONFIG_RELR` or `CONFIG_ARCH_HAS_RELR`. The isolated Kconfig A/B and source-consumer check remain outstanding. See [C19](C19-RELR-KCONFIG-TOOL-DETECTION-ROOT-CAUSE.md) and [C20](C20-RELR-CAPABILITY-VS-PACKING-SEMANTICS.md).

## 2. Duplicate PMIC-related exports

The build reports three duplicate export warnings:

| Export | Built-in provider | Module provider | CRC |
|---|---|---|---|
| `tpd_get_boot_mode` | `vmlinux` | `mt6359_battery.ko` | `9a80b8a9` |
| `accdet_read_audio_res` | `vmlinux` | `mt6359-accdet.ko` | `3746acd8` |
| `accdet_late_init` | `vmlinux` | `mt6359-accdet.ko` | `80c9cb7b` |

For each name, the recorded CRC in the module matches the built-in provider CRC. The matching CRCs show MODVERSIONS signature agreement, but they do not make duplicate export names acceptable to the Samsung module loader. The earlier C7 audit traced the loader behavior in Samsung source and records that a module re-exporting a name already present in the kernel export namespace is rejected.

The earlier C7 audit inspected the matching BEYE4 vendor `/vendor/lib/modules` inventory and `modules.load`: neither MT6359 module appears in either list. It also found no explicit normal-boot init reference to either module in the inspected scripts. This does not exclude every alternate service or binary request, but it means no stock normal-boot request is established by the available evidence. The warnings are repeated identically in Run #349.

**Disposition:** the duplicate-export module-load hazard is real if either MT6359 module is requested, because the Samsung loader rejects duplicate export names. However, the audited stock vendor manifest and module directory do not include them, and no normal-boot init reference was found. Keep the captured stock Kconfig unchanged; do not add these modules to any vendor package or load list. Preserve the warnings in the report. The possibility of an alternate runtime request remains unproven.

## 3. PMIC selection and source-DTS ambiguity

The committed PMIC linker audit records this generated configuration:

- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_MTK_SND_SOC_CODEC="mt6357"`
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`

The C8 recovered stock FDT audit records the actual merged platform tree's PMIC subtree as `compatible = "mediatek,mt6357"`, with MT6357 battery/charger/ACCDET-related compatible strings. The exact TabA7_Lite source include chain also selects `mediatek/TabA7_Lite/AX3565-OT8-common.dtsi`, which includes `ot8-battery.dtsi` and `ot8-audio.dtsi`; the inspected board common file does not include the separate generic `mediatek/mt6359.dtsi`. The presence of generic MT6359 source and build modules is therefore not evidence that the SM-T225 LTE target needs MT6359 modules.

**Disposition:** MT6357 is the PMIC family supported by the recovered stock FDT evidence. MT6359 modules are not in the audited stock vendor module set or load manifest and should remain excluded from deployment. The exact source-to-all-runtime-service mapping remains limited by the inspected paths, but no evidence justifies changing the stock PMIC config.

## 4. What is already stable across the two CI runs

C17 established identical `vmlinux` SHA-256 across Build #346 and Run #349. C18 additionally relies on the identical content of:

- `relr-toolchain-diagnostic.txt`
- `stock-vs-build-config-diff.txt`
- `duplicate-export-warnings.txt`
- `duplicate-export-provider-audit.txt`
- `pmic-linker-dependency-audit.txt`
- `linker-pmic-source-audit.txt`

Thus the concerns are stable across the two compile-only runs.

## Gate update

| Gate | Result |
|---|---|
| RELR LLVM tool support | PASS |
| Default tool RELR probe | FAIL |
| Stock/build RELR config parity | OPEN — stock y, build absent |
| Duplicate export CRC equality | PASS — three matching CRCs |
| Duplicate export warning elimination | OPEN — three warnings remain; do not deploy the duplicate modules |
| MT6359 modules proven stock-required | NO — absent from audited stock vendor modules/load manifest |
| Stock FDT PMIC family | MT6357 evidenced; MT6359 modules not established as required |
| Build #346 / Run #349 reproducibility | PASS for audited evidence and vmlinux hash |
| Device runtime / boot acceptance / AVB | NOT TESTED / BLOCKED |
| Overall project readiness | HOLD |

## Next safe work

The next useful static pass is a source-to-stock comparison of the exact SM-T225 board DTS and the stock module inventory, followed by a narrowly scoped explanation of the RELR config delta. Until those facts are established, retain the current compile-only artifacts as research evidence; do not treat the MT6359 modules as deployable.

**Conclusion: the remaining PMIC and RELR findings are not compile failures, but they are unresolved compatibility questions. Reproducible compilation does not close them.**
