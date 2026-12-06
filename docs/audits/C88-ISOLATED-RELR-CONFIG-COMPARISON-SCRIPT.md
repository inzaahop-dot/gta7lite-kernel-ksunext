# C88 — isolated RELR configuration comparison script

**Status: IMPLEMENTED (script committed and fetched back); execution NOT YET RUN.**  
**Scope:** adds an opt-in audit helper. It is not wired into the production compile workflow and has not been run against the full Samsung source/toolchain in CI.

## Added file

`scripts/audit-relr-config-pair.sh`

The script implements the C87 two-arm design:

- Refuses a non-empty evidence output directory rather than overwriting prior evidence.
- Uses the same stock config, source tree, architecture, compiler, host compilers, and cross prefix for both arms.
- Creates separate output directories and copies the stock config independently into each.
- Arm A runs `olddefconfig` with the existing default Kbuild tool resolution.
- Arm B keeps the exact `LD` resolved in Arm A and changes only `NM` and `OBJCOPY` to the pinned `llvm-nm` and `llvm-objcopy`, while retaining the same `CC` selection.
- Records the resolved CC/LD/NM/OBJCOPY tuple and runs the exact source RELR capability helper against each resolved tuple.
- Saves both full generated configs, logs, input hashes, probe exit statuses, a complete symbol-by-symbol config diff, and evidence checksums.
- Classifies the result as PASS only when both stock-config inputs are identical, the only config delta is `CONFIG_TOOLS_SUPPORT_RELR`, Arm A has the expected disabled/probe-fail result, and Arm B has the enabled/probe-pass result. Other outcomes are recorded as INCONCLUSIVE rather than silently accepted.

## Required environment

The script requires explicit paths for the source tree, stock config, empty evidence output directory, AArch64 cross prefix, Clang/host compilers, and pinned LLVM NM/objcopy. It does not download tools, modify the source tree, edit the supplied stock config, run a kernel compile, package an image, or interact with a device.

## Validation boundary

The file was fetched back from GitHub after commit and inspected for its two isolated arms, `olddefconfig`-only behavior, non-empty-output refusal, and full-config-diff generation. It has **not** yet passed execution or shell syntax validation in the pinned runner environment. That validation remains required before relying on its output.

The script is deliberately not wired into the existing workflow in this change. This avoids changing the current build pipeline before the helper has been independently reviewed and exercised.

## Disposition

C88 makes the controlled test executable in principle, but it does not resolve RELR parity. The overall configuration gate remains PARTIAL and the project remains **HOLD — DO NOT FLASH**.
