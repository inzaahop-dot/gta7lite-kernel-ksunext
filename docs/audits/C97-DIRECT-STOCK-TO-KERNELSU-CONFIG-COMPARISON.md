# C97 — direct original stock to generated KernelSU config comparison

Date: 2026-12-07  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4, Android 14, MT6765, Linux 4.19.191  
Branch: `audit/c96-config-parity-reconciliation`  
Scope: read-only, direct normalized comparison of the checked-in original Samsung stock config and the preserved generated KernelSU config from Build #350. No source, Kconfig, workflow, build, or device changes.

## Executive result

**C97: PASS — direct comparison completed; seven differing options; zero duplicate entries in either input.**

The original stock config was downloaded from the C96 commit and its Git blob SHA-1 was independently recomputed from the exact file bytes. It matched the expected blob. The generated KernelSU config was read from the user's preserved Termux audit snapshot; its SHA-256 matches the previously recorded Build #350 generated KernelSU config digest.

The normalized parser compared every CONFIG option in both files, treating explicit `# CONFIG_X is not set` as `n`, and treating an option absent from a file as `<absent>`.

## Input identity

| Input | Identity | Result |
|---|---|---|
| Original stock config | Git blob SHA-1 `b1c9ccf88b12c75d20f5d65807d111806ec07c1d`; 158,701 bytes | PASS — exact expected blob |
| Generated KernelSU config | SHA-256 `25855213887385fc3de9d16776dce2f23db48bea82d28bea772b597a4b954750` | PASS — matches previously recorded Build #350 digest |

## Parser and comparison results

| Check | Result |
|---|---:|
| Stock CONFIG options parsed | 4,757 |
| KernelSU CONFIG options parsed | 4,762 |
| Duplicate stock entries | 0 |
| Duplicate KernelSU entries | 0 |
| Total differing options | 7 |

## Exact differences

| Option | Original stock | Generated KernelSU |
|---|---|---|
| `CONFIG_KSU` | `<absent>` | `y` |
| `CONFIG_KSU_ALLOWLIST_WORKAROUND` | `<absent>` | `n` |
| `CONFIG_KSU_DEBUG` | `<absent>` | `n` |
| `CONFIG_KSU_DISABLE_MANAGER` | `<absent>` | `n` |
| `CONFIG_KSU_DISABLE_POLICY` | `<absent>` | `n` |
| `CONFIG_KSU_MANUAL_HOOK` | `<absent>` | `y` |
| `CONFIG_TOOLS_SUPPORT_RELR` | `y` | `<absent>` |

This direct comparison reconciles the layered C96 account: six KernelSU-related option differences plus one original-stock RELR option difference.

## Interpretation and limits

- The six `CONFIG_KSU*` entries are the expected KernelSU integration delta in this generated config. This report does not independently establish the runtime safety or behavior of each option.
- `CONFIG_TOOLS_SUPPORT_RELR=y` in the checked-in stock config is absent from the generated KernelSU config. C82/C94/C95 explain the known `olddefconfig` tool-resolution behavior; C97 confirms that the difference is present in the direct final comparison.
- Absence is reported as `<absent>`, not silently equated with an explicit `n`. The comparison therefore preserves the distinction between missing and explicitly disabled symbols.
- The parser checked duplicate CONFIG entries and found none. It did not perform a complete semantic Kconfig evaluation.
- This is a comparison of the identified stock config file and the preserved Build #350 KernelSU config. It is not a new kernel build and does not modify the main build workflow.

## Disposition

- Direct original-stock → generated-KernelSU config comparison: **PASS — seven differences**.
- Duplicate CONFIG entries: **NONE FOUND**.
- Six KernelSU-related differences: **CONFIRMED**.
- RELR stock-to-generated delta: **CONFIRMED**.
- Full Kconfig semantic equivalence: **NOT CLAIMED**.
- Device boot, AVB acceptance, KernelSU runtime, modules, and peripherals: **NOT TESTED**.
- Installation/device testing: **NO-GO; C93 recovery gate remains open**.
- Project status: **HOLD — research and compile-only work**.

## Source reports

- [C81 — Build #350 config evidence reconciliation](C81-BUILD350-CONFIG-EVIDENCE-RECONCILIATION.md)
- [C82 — RELR config normalization resolution](C82-RELR-CONFIG-NORMALIZATION-RESOLUTION.md)
- [C93 — exact-device recovery-path evidence gate](C93-SM-T225-RECOVERY-PATH-EVIDENCE-GATE.md)
- [C94 — real-source RELR config comparison](C94-RELR-REAL-KBUILD-COMPARISON-AND-ARTIFACT-SCOPE.md)
- [C95 — RELR evidence confirmation](C95-RELR-REAL-KBUILD-EVIDENCE-CONFIRMATION.md)
- [C96 — layered stock-to-KernelSU config reconciliation](C96-ORIGINAL-STOCK-TO-KERNELSU-CONFIG-PARITY-RECONCILIATION.md)
