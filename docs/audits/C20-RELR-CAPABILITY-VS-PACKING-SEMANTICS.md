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

## Controlled A/B closure evidence

The required isolated comparison was subsequently completed by C94/C95 against the exact Samsung SM-T225 source and stock config.

- C94 run: [47701423085](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47701423085), real Kbuild `olddefconfig` two-arm comparison, conclusion success.
- C95 run: [47702859757, attempt 2](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47702859757), successful evidence-slimming confirmation.
- C95 artifact ID: `16010053967`, size 84,030 bytes.
- C95 artifact SHA-256: `007c6006bb3d092d548fdd23f6baba874c41019d6cf2c2d33c56a9e027f2b5ae`.

Both arms used the same verified Samsung source archives, stock config, pinned Clang 11.0.1, LLD 11.0.1, host compiler tuple, architecture, and cross prefix. Only the resolved `NM` and `OBJCOPY` changed.

| Result | Arm A: existing resolved tools | Arm B: pinned LLVM tools |
|---|---|---|
| NM | `aarch64-linux-gnu-nm` | `llvm-nm` |
| OBJCOPY | `aarch64-linux-gnu-objcopy` | `llvm-objcopy` |
| RELR probe | exit 1 | exit 0 |
| `CONFIG_TOOLS_SUPPORT_RELR` | disabled (`n`, hidden bool omitted) | `y` |

The C94/C95 helper records:
- `IDENTICAL_STOCK_CONFIG_INPUTS=TRUE`
- `ONLY_RELR_OPTION_DIFFERS=TRUE`
- `EXPECTED_TOOL_CAPABILITY_TRANSITION=TRUE`
- `TOTAL_CONFIG_DIFFERENCES=1`
- `RESULT=PASS`

A direct .config comparison also confirms that only `CONFIG_TOOLS_SUPPORT_RELR=y` is added in Arm B. The source probe log identifies the GNU `objcopy` input-format failure in Arm A.

**This closes the cause of the config-marker discrepancy.** It does not justify changing the production tool tuple or force-enabling the option in the current kernel branch without a separate reason.

## Interpretation boundary

The target stock and KernelSU config comparisons still show no `CONFIG_RELR` or `CONFIG_ARCH_HAS_RELR` setting. The two-arm test changes only the capability marker; it does not enable RELR packing. No full kernel build was performed with Arm B, and no dynamic relocation table from a target image was inspected.

Therefore:
- the earlier seven-option config delta is explained by tool capability detection;
- actual RELR packing is not evidenced as enabled in either compared target config;
- there is no evidence that the KSU candidate changed relocation packing;
- the C94/C95 experiment is not a bootability, AVB, or runtime test.

## Gate update

| Item | Result |
|---|---|
| Stock `CONFIG_TOOLS_SUPPORT_RELR` | `y` |
| Initial generated KernelSU build marker | absent (`n`) |
| Stock `CONFIG_RELR` | absent |
| KernelSU build `CONFIG_RELR` | absent by full config diff |
| Stock `CONFIG_ARCH_HAS_RELR` | absent |
| KernelSU build `CONFIG_ARCH_HAS_RELR` | absent by full config diff |
| C94/C95 controlled olddefconfig A/B | **PASS** — only capability marker changes |
| Root cause of marker discrepancy | **CLOSED** — GNU NM/OBJCOPY probe fails; LLVM pair passes |
| Actual RELR packing in final image | Not enabled by the compared configs; no separate relocation-table inspection |
| Full build with LLVM tool pair | Not performed; not required to explain the marker delta |
| Device boot / runtime | NOT TESTED |
| Overall project readiness | HOLD |

**Conclusion:** the RELR capability-marker discrepancy is resolved and should not remain an open kernel defect. It does not establish a need to change the production kernel toolchain or config. Overall project status remains **HOLD / NO-GO for installation or device testing** because AVB trust, exact-device recovery, boot, KernelSU runtime, and peripheral validation remain unresolved.
