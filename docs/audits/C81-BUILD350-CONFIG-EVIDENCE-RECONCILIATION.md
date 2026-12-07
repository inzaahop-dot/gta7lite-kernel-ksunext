# C81 — Build #350 configuration evidence reconciliation

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Source artifact: Build #350, run `47676527213`, artifact ID `16000666249`  
Artifact ZIP SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089eeeb6927`  
Scope: read-only reinspection of the exact archived config snapshots and module inventory. No source/config changes, device access, module loading, or packaging.

## Result

**C81: PARTIAL PASS — the three archived config snapshots agree on the KernelSU-enabled config, and the stock-baseline-to-KernelSU snapshot comparison shows exactly six KSU-related changes. However, the separate `stock-vs-build-config-diff.txt` reports a RELR difference that cannot be reproduced from the two archived config snapshots. That audit discrepancy must remain open until its stock /proc config input is independently recovered and hash-pinned.**

## Artifact identity

| Member | SHA-256 |
|---|---|
| `kernel-config` | `25855213887385fc3de9d16776dce2f23db48bea82d28bea772b597a4b954750` |
| `kernel-config-ksu` | `25855213887385fc3de9d16776dce2f23db48bea82d28bea772b597a4b954750` |
| `kernel-config-stock-baseline` | `5aa92a479cea291076e5cb550b055e0b41f00bb14b9cadd3e379550c9cc9e1e3` |
| `stock-vs-build-config-diff.txt` | `59aac3c541044cf8c51e89d99d432cfdde565a91d236edd0682ca460d104dfd3` |
| `stock-vs-kernelsu-config-parity.txt` | `e6fc7d9f15f206c1b9fde2db9dbba2d03c0ff12f209ef4c1da83acacdab5a259` |
| `modules-list.txt` | `8b6c55b8ce737835f81139cf91fa4fa15a55e8b326e51141b9af6bc6031945fe` |
| `module-preflight-summary.txt` | `f7067f05be86435528f509149a6b64340a46aad1f657aa8b161d09e53d2afa74` |

The downloaded ZIP was independently re-hashed during the C96 follow-up. Its SHA-256 is `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089eeeb6927`. The value above is the digest of the downloaded artifact bytes.

## 1. Three config snapshots

A parser compared every enabled and explicitly disabled `CONFIG_*` entry in:
- `kernel-config-stock-baseline`
- `kernel-config`
- `kernel-config-ksu`

Counts:
- Stock baseline: 4,757 unique options.
- KernelSU config: 4,762 unique options.
- `kernel-config` and `kernel-config-ksu` are byte-identical by SHA-256.

Exactly six differences are present between the stock baseline and KernelSU config:

| Option | Stock baseline | KernelSU |
|---|---|---|
| `CONFIG_KSU` | `n` | `y` |
| `CONFIG_KSU_ALLOWLIST_WORKAROUND` | absent | `n` |
| `CONFIG_KSU_DEBUG` | absent | `n` |
| `CONFIG_KSU_DISABLE_MANAGER` | absent | `n` |
| `CONFIG_KSU_DISABLE_POLICY` | absent | `n` |
| `CONFIG_KSU_MANUAL_HOOK` | absent | `y` |

No other option differs in these three archived snapshots. This reproduces the narrow six-option parity result recorded in `stock-vs-kernelsu-config-parity.txt`.

## 2. RELR discrepancy in the separate stock-vs-build report

The separate `stock-vs-build-config-diff.txt` states:

`CONFIG_TOOLS_SUPPORT_RELR: stock=y | build=<missing>`

However, the exact archived `kernel-config-stock-baseline`, `kernel-config`, and `kernel-config-ksu` files contain no `CONFIG_TOOLS_SUPPORT_RELR` entry (enabled or explicitly disabled). A direct comparison of the three archived snapshots therefore does not reproduce this claimed difference.

This is not evidence that the option is irrelevant or that the build is correct/incorrect. It means the separate comparison report used a stock config input or normalization path that is not represented by the archived baseline config member, or otherwise has a provenance mismatch. The report's original stock `/proc/config.gz` input and extraction/normalization transcript are needed to resolve it.

Do not silently remove or rewrite the RELR finding. Preserve it as an unresolved evidence discrepancy until the original input is available.

## 3. Module inventory boundary

The archive lists nine generated modules:
- `sdhci.ko`
- `sdhci-pltfm.ko`
- `mt6359_battery.ko`
- `8250_of.ko`
- `dummy_hcd.ko`
- `trace_mmstat.ko`
- `tcp_htcp.ko`
- `tcp_westwood.ko`
- `mt6359-accdet.ko`

The module preflight says all nine are AArch64 and have vermagic `4.19.191-28847731-abT225XXSBEYE4`, with `CONFIG_MODULES=y` and `CONFIG_MODVERSIONS=y`. It explicitly does not claim runtime loading. Their presence is explained by the archived config selecting them as modules; it does not establish that they belong in a target vendor module bundle. C75/C79 remain the controlling hardware-relevance and stock-set boundary audits.

## Required follow-up

1. Recover and hash-pin the exact stock `/proc/config.gz` input used to generate `stock-vs-build-config-diff.txt`.
2. Re-run the comparison with an explicitly documented normalization rule for absent versus `n` options.
3. Reconcile the RELR result against the archived source Kconfig and build configuration.
4. Keep module runtime, AVB, recovery, and device compatibility gates independent.

## Final disposition

**C81: PARTIAL PASS — six-option KSU parity is reproducible from archived config snapshots; the separate RELR discrepancy remains unresolved.**  
**No config changes recommended by this report. Module packaging: NOT APPROVED. Runtime loading: NOT TESTED.**  
**Overall project: HOLD / NO-GO — DO NOT FLASH.**
