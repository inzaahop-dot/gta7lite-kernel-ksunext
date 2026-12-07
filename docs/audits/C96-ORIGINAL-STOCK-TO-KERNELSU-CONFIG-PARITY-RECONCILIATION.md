# C96 — original stock to KernelSU config parity reconciliation

Date: 2026-12-07  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4  
Scope: read-only reconciliation of C81–C82 archived configuration evidence with the controlled real-source C94/C95 RELR experiment. No Kconfig, workflow, source, or device changes.

## Executive result

**C96: PASS for evidence reconciliation; full stock-config parity is NOT PASS.**

The available evidence now supports a consistent, layered explanation:

1. The checked-in original stock config contains `CONFIG_TOOLS_SUPPORT_RELR=y`.
2. The workflow's generated stock-control config loses that option during `olddefconfig` because the default GNU `NM/OBJCOPY` pair fails the source's RELR capability probe.
3. The generated KernelSU config uses the same failing tool resolution, so it has the same RELR-disabled state as the generated stock-control config.
4. C94/C95 independently reproduced this cause against the Samsung source: holding CC and LD fixed, changing only NM/OBJCOPY from GNU cross tools to LLVM tools changes the RELR probe from fail to pass and changes exactly one config option.
5. C81's six KSU-related differences are the comparison between the two already-normalized generated configs. They do not include the separate original-stock-to-generated-stock RELR delta.

Therefore, the evidence describes **one non-KSU RELR delta plus six KSU-related config deltas** along the original-stock → generated-stock-control → generated-KernelSU path. This is a reconciliation of the reports, not a new byte-for-byte comparison of the original stock file against the final KernelSU `.config`.

## Evidence anchors

| Evidence | Exact identifier | Finding |
|---|---|---|
| Original checked-in stock config | Git blob `b1c9ccf88b12c75d20f5d65807d111806ec07c1d` | Contains `CONFIG_TOOLS_SUPPORT_RELR=y` |
| Build #350 config archive | Run `47676527213`, artifact `16000666249`; downloaded ZIP SHA-256 `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089eeeb6927` | `kernel-config` and `kernel-config-ksu` are byte-identical; SHA-256 `25855213887385fc3de9d16776dce2f23db48bea82d28bea772b597a4b954750` |
| Build #350 stock baseline config | SHA-256 `5aa92a479cea291076e5cb550b055e0b41f00bb14b9cadd3e379550c9cc9e1e3` | Generated baseline used for the six-option comparison |
| C81 config reconciliation | [C81](C81-BUILD350-CONFIG-EVIDENCE-RECONCILIATION.md) | Six KSU-related differences between generated stock baseline and generated KSU config |
| C82 normalization explanation | [C82](C82-RELR-CONFIG-NORMALIZATION-RESOLUTION.md) | Original stock RELR=y is lost during generated stock-control `olddefconfig` |
| C94 controlled experiment | [C94](C94-RELR-REAL-KBUILD-COMPARISON-AND-ARTIFACT-SCOPE.md) | Real Samsung-source two-arm `olddefconfig` experiment; only RELR option differs |
| C95 artifact confirmation | [C95](C95-RELR-REAL-KBUILD-EVIDENCE-CONFIRMATION.md) | Successful run attempt 2 and inspected evidence artifact |

## Reconciled comparison layers

### Layer A — original stock config to generated stock-control config

C82 identifies one known difference: `CONFIG_TOOLS_SUPPORT_RELR` is `y` in the checked-in original stock config but is disabled/omitted after `olddefconfig` with the default GNU cross `nm/objcopy` tools.

The Kconfig source evaluates RELR support using CC, LD, NM, and OBJCOPY. The workflow pins Clang and LLD but does not select LLVM NM/OBJCOPY for this configuration step. The capability probe therefore receives the GNU cross pair and fails.

### Layer B — generated stock-control config to generated KernelSU config

C81 compares the archived generated baseline and KernelSU configs. It records exactly six KSU-related differences:

| Option | Generated stock baseline | Generated KernelSU |
|---|---|---|
| `CONFIG_KSU` | `n` | `y` |
| `CONFIG_KSU_ALLOWLIST_WORKAROUND` | absent | `n` |
| `CONFIG_KSU_DEBUG` | absent | `n` |
| `CONFIG_KSU_DISABLE_MANAGER` | absent | `n` |
| `CONFIG_KSU_DISABLE_POLICY` | absent | `n` |
| `CONFIG_KSU_MANUAL_HOOK` | absent | `y` |

The two generated config snapshots are byte-identical to each other where C81 reports the KSU config pair; the six differences are relative to the generated stock baseline. RELR is already normalized away in both generated snapshots.

### Layer C — controlled cause confirmation

C94/C95 ran two isolated real-source arms with the same Samsung source, stock config input, Clang 11.0.1, LLD 11.0.1, host compiler, architecture, and cross prefix. Only NM and OBJCOPY changed.

| Result | Arm A: existing GNU tools | Arm B: LLVM tools |
|---|---|---|
| RELR probe | exit 1 | exit 0 |
| RELR config | disabled | `y` |
| Config differences | `CONFIG_TOOLS_SUPPORT_RELR` only | `CONFIG_TOOLS_SUPPORT_RELR` only |

The helper recorded identical stock inputs, one config difference, the expected tool-capability transition, and `RESULT=PASS`. The successful artifact is 84,030 bytes, SHA-256 `007c6006bb3d092d548fdd23f6baba874c41019d6cf2c2d33c56a9e027f2b5ae`.

## What is and is not proven

**Proven within the recorded scope**
- The RELR discrepancy is caused by tool resolution during `olddefconfig`, not by KernelSU-specific Kconfig changes.
- The six-option C81 comparison is a generated-stock-control versus generated-KernelSU comparison.
- C94/C95's controlled experiment changes only the RELR option when NM/OBJCOPY are changed.

**Not proven**
- A full direct diff of the exact original stock config against the final KernelSU config artifact, with all absent/disabled normalization details independently re-parsed in one report.
- That enabling RELR is required or safe for this exact device's runtime.
- That the main build workflow should be changed to select LLVM NM/OBJCOPY.
- That a kernel built with the alternate tool tuple boots, passes AVB, initializes KernelSU, or works with tablet peripherals.

## Disposition

- Original stock → generated stock-control RELR parity: **KNOWN DELTA**.
- Generated stock-control → generated KernelSU KSU-option delta: **SIX OPTIONS, as recorded by C81**.
- RELR root-cause experiment: **PASS, scoped to olddefconfig**.
- Full original-stock-to-final-KernelSU byte-level parity: **NOT YET DIRECTLY RECOMPUTED**.
- Workflow/config repair: **NOT AUTHORIZED BY THIS AUDIT**.
- Device installation / boot: **NO-GO**.
- Project status: **HOLD**.

## Next safe work

If the exact original stock config and final generated KernelSU config are both available as raw, hash-pinned files, a future read-only parser can emit a complete normalized option-by-option diff. Until then, preserve the layered comparison above and do not claim that the final config is fully stock-equivalent. No unchanged kernel rebuild is justified by this documentation-only reconciliation.
