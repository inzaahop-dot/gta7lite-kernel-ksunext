# C20 — RELR configuration semantics: capability bit versus emitted relocation format

Date: 2026-12-06  
Target: SM-T225 LTE / gta7lite / T225XXSBEYE4 / Linux 4.19.191  
Evidence: captured stock `/proc/config.gz`, Build #346 config-diff report, Build #346 RELR tool diagnostic  
Branch: `audit/c20-relr-config-semantics`  
Scope: distinguish the tool-capability Kconfig symbol from actual RELR relocation packing. Static review only.

## Executive result

**The observed delta is a tool-capability detection difference. Current evidence does not show that RELR relocation packing is enabled in either the stock or KernelSU configuration.**

The captured stock config contains:

- `CONFIG_TOOLS_SUPPORT_RELR=y`
- `CONFIG_HAVE_ARCH_PREL32_RELOCATIONS=y`

It does not contain `CONFIG_RELR` or `CONFIG_ARCH_HAS_RELR`.

The Build #346 full config comparison reports exactly seven differing/missing options: five KernelSU-related settings plus `CONFIG_TOOLS_SUPPORT_RELR`. It reports no `CONFIG_RELR` or `CONFIG_ARCH_HAS_RELR` entry. Since either symbol being present in only one config would appear in the full diff, the compared stock and KernelSU configs both lack those symbols.

Therefore the available evidence does **not** establish that the final kernel was linked with RELR-packed dynamic relocations. The only confirmed difference is the Kconfig tool-capability marker.

## Evidence chain

### 1. Stock config

The pinned stock config from the earlier project baseline was fetched and checked for every line containing `RELR` or `RELOC`. Relevant entries:

```
CONFIG_TOOLS_SUPPORT_RELR=y
CONFIG_HAVE_ARCH_PREL32_RELOCATIONS=y
# CONFIG_ARM64_RELOC_TEST is not set
```

No `CONFIG_RELR` or `CONFIG_ARCH_HAS_RELR` entry appears.

### 2. KernelSU config comparison

Build #346's `stock-vs-build-config-diff.txt` records seven differences:

- `CONFIG_KSU`
- `CONFIG_KSU_ALLOWLIST_WORKAROUND`
- `CONFIG_KSU_DEBUG`
- `CONFIG_KSU_DISABLE_MANAGER`
- `CONFIG_KSU_DISABLE_POLICY`
- `CONFIG_KSU_MANUAL_HOOK`
- `CONFIG_TOOLS_SUPPORT_RELR`

No actual RELR-packing symbol appears in the difference list. This establishes that the two compared configs differ on the capability marker, not on a recorded `CONFIG_RELR` option.

### 3. Why the marker differs

The Linux Kconfig definition calculates `TOOLS_SUPPORT_RELR` by running `scripts/tools-support-relr.sh` with the selected compiler, linker, `nm`, and `objcopy`. The Build #346 diagnostic shows the default tool set fails while the pinned LLVM `nm`/`objcopy` pair passes. The workflow's configuration calls do not explicitly pass the pinned LLVM `NM` and `OBJCOPY` variables, which is consistent with the capability marker being recomputed as absent.

This is the likely cause, but an isolated Kconfig A/B run is still needed to prove the exact environment-to-config transition.

## Distinction that matters

`CONFIG_TOOLS_SUPPORT_RELR` is a capability-test result. In kernel versions that implement RELR packing, a separate `CONFIG_RELR` option depends on architecture support and the tool-capability result, and controls whether the linker packs dynamic relocations in RELR format. The target configs reviewed here do not show `CONFIG_RELR` or `CONFIG_ARCH_HAS_RELR`.

Do not conflate the missing capability marker with proof that the kernel image's relocation format changed. Conversely, do not force the capability marker to `y` or add RELR packing flags: no target-source evidence justifies that change.

## Required closure test

A future static-only validation should use two isolated output directories and identical source/compiler/linker inputs:

1. Run `olddefconfig` with the workflow's current resolved default tool variables.
2. Run `olddefconfig` with the pinned LLVM `nm` and `objcopy` explicitly supplied.
3. Capture the resolved `CC`, `LD`, `NM`, and `OBJCOPY` paths for each run.
4. Compare the resulting complete configs.
5. Confirm that only `CONFIG_TOOLS_SUPPORT_RELR` changes, and inspect the target source tree for any direct consumer of the symbol or any RELR linker flag.

Until that test is done, classify this as a Kconfig tool-detection/config-parity issue, not a demonstrated kernel image or bootability defect.

## Gate update

| Item | Result |
|---|---|
| Stock `CONFIG_TOOLS_SUPPORT_RELR` | `y` |
| KernelSU build `CONFIG_TOOLS_SUPPORT_RELR` | absent |
| Stock `CONFIG_RELR` | absent |
| Build `CONFIG_RELR` | absent by full config diff |
| Stock `CONFIG_ARCH_HAS_RELR` | absent |
| Build `CONFIG_ARCH_HAS_RELR` | absent by full config diff |
| Actual RELR packing in final image | NOT ESTABLISHED; no config evidence that it is enabled |
| Likely reason for capability-marker delta | default `nm` probe fails; LLVM `nm`/`objcopy` probe passes |
| Isolated Kconfig A/B | OPEN |
| Device boot / runtime | NOT TESTED |
| Overall project readiness | HOLD |

**Conclusion: C18's RELR item should remain open as a configuration-parity question, but must not be described as proof of changed relocation packing. The current evidence isolates the discrepancy to tool-capability detection.**
