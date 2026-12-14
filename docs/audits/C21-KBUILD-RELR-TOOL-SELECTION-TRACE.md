# C21 — Kbuild RELR probe tool-selection trace

Date: 2026-12-06  
Target: SM-T225 LTE / gta7lite / T225XXSBEYE4 / Linux 4.19.191  
Workflow: `.github/workflows/t225-beye4-kernelsu-compile-test.yml`  
Historical confirmation: Build #311, Build #313, Build #346  
Scope: trace the actual Kbuild tool-selection inputs and recorded resolved values. No build configuration or kernel source changes.

## Executive result

**The default RELR probe is using GNU cross-binutils for `NM` and `OBJCOPY`, while the pinned LLVM equivalents are available but only used by the separate diagnostic invocation.**

This is no longer just an inference from the cross-prefix: the archived Build #346 diagnostic records the resolved paths:

```
CC=.../toolchain/bin/clang
LD=.../toolchain/bin/ld.lld
NM=.../toolchain/bin/aarch64-linux-gnu-nm
OBJCOPY=.../toolchain/bin/aarch64-linux-gnu-objcopy
```

The pinned-tool diagnostic invocation explicitly overrides only `NM` and `OBJCOPY` to `toolchain/bin/llvm-nm` and `toolchain/bin/llvm-objcopy`, and that invocation passes.

## Workflow trace

### 1. Toolchain setup

The workflow:

- Adds `$GITHUB_WORKSPACE/toolchain/bin` to `PATH`.
- Defines `CROSS_COMPILE=$GITHUB_WORKSPACE/toolchain/bin/aarch64-linux-gnu-`.
- Uses pinned AOSP Clang as `CC`.
- Uses pinned `ld.lld` as `LD` through `MAKEFLAGS=LD=...`.
- Ensures `aarch64-linux-gnu-nm` and `aarch64-linux-gnu-objcopy` exist in `toolchain/bin`; when absent, it symlinks them to the runner's `command -v aarch64-linux-gnu-...` binaries.

The workflow does not set `NM=llvm-nm` or `OBJCOPY=llvm-objcopy` for the production `olddefconfig` commands.

### 2. Kconfig invocation

The main configure step passes `CROSS_COMPILE`, `CC`, `HOSTCC`, `HOSTCXX`, and `CLANG_TRIPLE` to `make olddefconfig`. It does not pass `NM` or `OBJCOPY`.

Kbuild's default tool derivation therefore resolves these from the cross-prefix, matching the actual Build #346 diagnostic output.

### 3. RELR diagnostic

The diagnostic step asks Kbuild to print its resolved `CC`, `LD`, `NM`, and `OBJCOPY`, then runs the same probe twice:

- Default: use the resolved variables unchanged.
- LLVM comparison: hold compiler and linker constant, but explicitly set `NM=llvm-nm` and `OBJCOPY=llvm-objcopy`.

Build #346 result:

- Default probe exit: 1.
- LLVM `nm`/`objcopy` probe exit: 0.
- Result: `LLVM_TOOLS_PASS_DEFAULT_TOOLS_FAIL`.

This is consistent with the historical Build #311 and #313 reports and confirms the tool-selection explanation for the probe result.

## Interpretation

The exact path-selection cause is established. The likely Kconfig consequence is that `CONFIG_TOOLS_SUPPORT_RELR` is recomputed absent during `olddefconfig` because the default GNU `nm` path fails the probe.

This does not establish that the target kernel is using RELR-packed relocations. The stock and generated configurations do not show `CONFIG_RELR` or `CONFIG_ARCH_HAS_RELR`; the difference is the capability-test symbol only.

## Recommended follow-up (not applied)

A future controlled validation may explicitly pass the pinned LLVM `NM` and `OBJCOPY` to an isolated `olddefconfig` output directory and compare the complete resulting config against the default-tool output. Keep this as a separate test first; do not change the production build tool selection or force the config symbol until the isolated result and full source-consumer audit are reviewed.

## Gate

| Check | Result |
|---|---|
| Actual default `NM` path | GNU cross `aarch64-linux-gnu-nm` |
| Actual default `OBJCOPY` path | GNU cross `aarch64-linux-gnu-objcopy` |
| Pinned LLVM alternatives | Present and explicitly tested |
| Default probe | FAIL |
| LLVM probe | PASS |
| Tool-selection root cause | CONFIRMED |
| Isolated Kconfig A/B | PASS — C94/C95 controlled olddefconfig comparison |
| Actual RELR packing | NOT ESTABLISHED |
| Device boot/runtime | NOT TESTED |
| Overall project | HOLD |

## Follow-up closure — C94/C95

The isolated two-arm olddefconfig comparison was completed in C94/C95:
- C94 run [47701423085](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47701423085): success.
- C95 run [47702859757, attempt 2](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47702859757): success.
- Artifact ID `16010053967`, 84,030 bytes, SHA-256 `007c6006bb3d092d548fdd23f6baba874c41019d6cf2c2d33c56a9e027f2b5ae`.
- Both arms held source/config/CC/LD/host tuple/architecture/cross prefix constant and changed only NM/OBJCOPY.
- GNU cross tools: RELR probe exit 1, capability bool disabled.
- LLVM tools: RELR probe exit 0, capability bool enabled.
- Exactly one normalized Kconfig difference: `CONFIG_TOOLS_SUPPORT_RELR`.

The isolated A/B test closes the cause of the marker discrepancy. It does not show RELR packing enabled: the target configs still lack `CONFIG_RELR` and `CONFIG_ARCH_HAS_RELR`, and no full kernel build with Arm B was performed.

**Updated conclusion: Kbuild RELR tool-selection cause CONFIRMED; isolated Kconfig A/B PASS; actual RELR packing not enabled by the compared configs. No production toolchain change is justified. Overall device readiness remains HOLD.**
