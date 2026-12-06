# C85 — RELR Kbuild tool resolution and configuration-path audit

**Status: PASS (root-cause identification); remediation NOT applied.**  
**Scope:** static inspection of the exact source revision and the existing compile-only GitHub Actions workflow. No kernel source, config, or workflow was changed. No build was triggered.

## Question

Why does the checked-in SM-T225 stock configuration contain `CONFIG_TOOLS_SUPPORT_RELR=y`, while the generated stock-control and KernelSU configurations omit it, even though the workflow's separate LLVM RELR probe passes?

## Evidence inspected

### Exact kernel source

Repository: `gta7lite/android_kernel_samsung_ot8`  
Requested source ref: `4497b689`

| File | Git blob SHA |
|---|---|
| `Makefile` | `eec035e516b81afed5b04d145e5b22ec26352c2e` |
| `scripts/Kconfig.include` | `79455ad6b3863c3b4d5a495f8644a2150b3eef0b` |
| `scripts/tools-support-relr.sh` | `45e8aa360b45745e7134a24c32e0c4343a6c3303` |

### Workflow

File: `.github/workflows/t225-beye4-kernelsu-compile-test.yml`  
Branch inspected: `work/t225-beye4-lld-validation`  
Blob SHA: `972bace0c40b4be2e4166f67f4c98e801d2b2622`

The workflow's five visible `olddefconfig` invocations are at lines 1163, 1185, 1371, 1378 and 1398. They pass `CC=clang`, `CLANG_TRIPLE`, and the AArch64 `CROSS_COMPILE` prefix, but do not pass `LLVM=1`, `NM=...llvm-nm`, or `OBJCOPY=...llvm-objcopy`.

The separate step at lines 1202–1244 is explicitly named “Diagnose RELR tool capability without changing build configuration”. It first resolves the default Kbuild tools, then separately invokes `scripts/tools-support-relr.sh` with pinned LLVM `NM` and `OBJCOPY`. This is a diagnostic invocation only; its environment is not propagated to earlier or later `olddefconfig` calls.

## Source-level explanation

The exact source Makefile selects tool defaults conditionally:
- When `LLVM` is non-empty, it selects `LD=ld.lld`, `NM=llvm-nm`, and `OBJCOPY=llvm-objcopy`.
- Otherwise, the cross-prefixed GNU tools are selected, including `$(CROSS_COMPILE)nm` and `$(CROSS_COMPILE)objcopy`.

Passing `CC=clang` alone does not set `LLVM` and therefore does not select the LLVM `NM`/`OBJCOPY` pair. This matches the workflow's diagnostic design: the “default” probe resolves the regular Kbuild tools, while the second probe explicitly overrides `NM` and `OBJCOPY` with LLVM tools.

The RELR helper itself uses all four environment variables `CC`, `LD`, `NM`, and `OBJCOPY`. Its GNU-NM check treats stderr output as failure, and it then runs objcopy. Therefore, a successful probe with the LLVM pair demonstrates that this specific helper accepts that pair; it does not demonstrate that the regular config-generation invocation used it.

## Finding

The C82 discrepancy has a concrete, source-supported explanation: **the workflow tests the LLVM RELR tools in an isolated diagnostic step but does not select the LLVM tool mode or explicitly pass the LLVM `NM`/`OBJCOPY` pair to the `olddefconfig` invocations.** The generated configuration therefore reflects the default cross-binutils resolution, not the separate LLVM probe.

This is consistent with the C82 artifact observation:
- default-tool probe: `DEFAULT_PROBE_EXIT=1`
- explicit LLVM-tool probe: `LLVM_PROBE_EXIT=0`
- diagnostic result: `LLVM_TOOLS_PASS_DEFAULT_TOOLS_FAIL`

## Boundaries and next validation

This audit identifies the mechanism; it does **not** establish that the RELR option is safe or necessary to change, nor that changing Kbuild tool selection is behavior-neutral. No recommendation to alter the config or workflow is made here.

A separate, reviewable config-only validation should compare two fresh output directories from the same exact source and stock config:
1. existing tool resolution;
2. the exact same CC and LD with only NM and OBJCOPY overridden to the pinned LLVM tools. The existing workflow's successful LLVM probe reuses the already-resolved default LD, so changing LD as well would confound the comparison.

It should capture the resolved tool paths, `olddefconfig` logs, full config diffs, and the RELR helper result for each path. The result must remain a config/toolchain audit, not a deployment artifact. Until that controlled comparison is completed, config parity remains **PARTIAL**.

## Safety / release gate

C85 does not change the overall project status. No AVB acceptance, verified exact-device recovery/rollback, or runtime compatibility evidence is established. This report is not installation approval.
