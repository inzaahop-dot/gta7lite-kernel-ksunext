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

**Disposition:** open. Do not silently normalize the stock config or infer that tool capability alone makes the config delta irrelevant. A source/config-level explanation and validation of the intended RELR path are still required.

## 2. Duplicate PMIC-related exports

The build reports three duplicate export warnings:

| Export | Built-in provider | Module provider | CRC |
|---|---|---|---|
| `tpd_get_boot_mode` | `vmlinux` | `mt6359_battery.ko` | `9a80b8a9` |
| `accdet_read_audio_res` | `vmlinux` | `mt6359-accdet.ko` | `3746acd8` |
| `accdet_late_init` | `vmlinux` | `mt6359-accdet.ko` | `80c9cb7b` |

For each name, the recorded CRC in the module matches the built-in provider CRC. This is useful ABI evidence, but matching CRCs do not remove the duplicate export itself or prove module-loader behavior on this kernel.

The generated `mt6359_battery.ko` and `mt6359-accdet.ko` are among the eight Build #346 modules not found in the audited stock vendor module set. They are not established as stock modules for this target. The warnings are repeated identically in Run #349.

**Disposition:** open. Treat the two MT6359 modules as non-release candidates until the exact target PMIC/board wiring and stock module expectations are reconciled. Do not add them to a device module load list based only on successful compilation.

## 3. PMIC selection and source-DTS ambiguity

The committed PMIC linker audit records this generated configuration:

- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_MTK_SND_SOC_CODEC="mt6357"`
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`

The source scan also finds MT6357 references in the MT6765 base DTS and MT6359 nodes in a separate `mt6359.dtsi`. The available static excerpt does not establish that the exact SM-T225 LTE board DT selects or consumes every MT6359 path. The build's presence of MT6359 modules is not proof that the tablet requires them.

**Disposition:** open. The correct resolution must be grounded in the exact stock SM-T225 board DT and matching stock driver/module inventory, not inferred from generic MT6765/MT8768 family source files.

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
| Duplicate export warning elimination | OPEN — three warnings remain |
| MT6359 modules proven stock-required | NOT ESTABLISHED |
| Exact SM-T225 PMIC/DT/module mapping | OPEN |
| Build #346 / Run #349 reproducibility | PASS for audited evidence and vmlinux hash |
| Device runtime / boot acceptance / AVB | NOT TESTED / BLOCKED |
| Overall project readiness | HOLD |

## Next safe work

The next useful static pass is a source-to-stock comparison of the exact SM-T225 board DTS and the stock module inventory, followed by a narrowly scoped explanation of the RELR config delta. Until those facts are established, retain the current compile-only artifacts as research evidence; do not treat the MT6359 modules as deployable.

**Conclusion: the remaining PMIC and RELR findings are not compile failures, but they are unresolved compatibility questions. Reproducible compilation does not close them.**
