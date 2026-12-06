# C13 — SM-T225 KernelSU integration and target-config static audit

Date: 2026-12-06
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4, Android 14, MT6765, Linux 4.19.191
Branch: `work/t225-beye4-lld-validation`
Scope: review of committed build/static-audit evidence and stock configuration. No source mutation, device write, boot attempt, or installation procedure.

## Executive result

**STATIC INTEGRATION EVIDENCE: PASS WITH LIMITATIONS. DEVICE/RUNTIME STATUS: NOT TESTED.**

The current project evidence supports that the compile pipeline links KernelSU-related code into an AArch64 Linux 4.19.191 kernel for the intended release string. A dedicated stock-config control and module ABI comparison were documented in Build #333; Build #346 remains the latest repeat-confirmed compile-only baseline.

This is not a fresh independent source-tree rebuild or a device test. The complete kernel source tree and current generated configuration were not exposed as individual files on the inspected branch path during this review; therefore this report relies on the committed detailed audit and the checked-in stock config snapshot. No claim is made that every KernelSU source file or every effective Kconfig dependency was independently re-derived in this pass.

## Target identity and stock configuration

The checked-in stock configuration snapshot `T225-stock-config.txt` identifies Linux/arm64 4.19.191 and contains:

- `CONFIG_ARM64=y`
- `CONFIG_64BIT=y`
- `CONFIG_MMU=y`
- `CONFIG_ARCH_MEDIATEK=y`
- `CONFIG_MACH_MT6765=y`
- `CONFIG_NR_CPUS=8`
- `CONFIG_ARM64_PAGE_SHIFT=12`
- `CONFIG_KPROBES=y`
- `CONFIG_KRETPROBES=y`
- `CONFIG_UPROBES=y`
- `CONFIG_MODULES=y`
- `CONFIG_MODVERSIONS=y`

The snapshot also records `CONFIG_MTK_PLATFORM="mt6765"` and `CONFIG_ARCH_MTK_PROJECT="ot8"` in the matching target configuration evidence.

These values are consistent with the recorded SM-T225 target identity. They establish configuration-level target alignment, not hardware compatibility of a modified image.

## KernelSU integration evidence from Build #333

The committed Build #333 static audit reports:

- Final linked `vmlinux` is ELF64, little-endian, AArch64 EXEC.
- 260 defined `ksu_*` symbols and zero undefined `ksu_*` symbols.
- Seven selected manual-hook symbols are visible in the final linked ELF.
- Kernel release string matches `4.19.191-28847731-abT225XXSBEYE4`.
- Stock-config control has `CONFIG_KSU` disabled and `CONFIG_KSU_MANUAL_HOOK` disabled.
- Normalized stock-control vs KernelSU config comparison reports exactly six KSU-related option changes and zero unexpected non-KSU changes.
- Stock and KernelSU `Module.symvers` comparisons report 12,601 stock exports, zero missing exports, zero shared CRC mismatches, zero conflicting duplicate names, and zero KSU-only exports.
- The stock and KernelSU `module_layout` symtypes files are byte-identical.
- Nine generated ARM64 modules passed static ELF/vermagic checks.

The detailed source report explicitly limits these conclusions: the stock control uses workflow-prepared source adjustments and is not a pristine, independent Samsung source rebuild. Static symbol presence and ABI compatibility do not prove KernelSU initialization, manager communication, runtime module loading, or successful operation on the tablet.

## Build #346 baseline

The current README identifies Build #346 as the latest confirmed compile-only result. The README records:

- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`
- Kernel image SHA-256: `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9`
- Builds #345 and #346 have matching primary kernel and Device Tree outputs.
- The artifact is explicitly compile-only and not an installation image.

No unchanged rebuild is warranted solely to obtain another successful CI result.

## Configuration caveats and unresolved compatibility

1. The Build #333 audit records one additional difference against the tablet's captured `/proc/config.gz`: `CONFIG_TOOLS_SUPPORT_RELR` is enabled in the captured stock config but absent from the CI config. This is separate from the normalized six-option KSU parity comparison and should remain visible as an unresolved configuration delta until its relevance is established.
2. Nine generated modules overlap the audited ten-module stock vendor set only at `trace_mmstat.ko`. They are not a replacement stock vendor module bundle. No module substitution or loading should be inferred.
3. Build #333 records the DTBO structural checks as offline-only; C10 later records 45/45 external fixups resolved and offline `fdtoverlay` application successful. Neither establishes runtime overlay selection or hardware behavior.
4. The C10 SIM modem EINT consumer / interrupt-parent interpretation remains unresolved. Do not infer a device-tree fix from compiler warnings alone.
5. The C11/C12 AVB findings remain independent release blockers: the stock boot descriptor mismatch for the modified boot candidate is not resolved by KernelSU ELF or ABI checks; the complete Samsung trust chain and bootloader acceptance remain unestablished.

## Updated matrix

| Check | Result | Boundary |
|---|---|---|
| Target architecture / SoC config | PASS in stock config snapshot | Not device validation |
| Kernel release string | PASS in recorded build evidence | Not boot validation |
| KernelSU symbols in linked ELF | PASS in Build #333 audit | Static presence only |
| Undefined KSU symbols | 0 in Build #333 audit | Not runtime initialization |
| Stock module ABI comparison | PASS in Build #333 audit | Workflow-prepared control, not pristine Samsung rebuild |
| Generated module vermagic | PASS, 9 modules | Runtime loading not tested |
| Captured-device config delta | OPEN: `CONFIG_TOOLS_SUPPORT_RELR` | Relevance not established |
| Stock vendor module-set parity | OPEN / mismatch | Only one common module in audited sets |
| DTBO application / peripheral semantics | PARTIAL / OPEN | Offline structural checks only |
| AVB candidate acceptance | BLOCKED / UNKNOWN | See C11 and C12 |
| Exact-device boot and KernelSU runtime | NOT TESTED | No installation readiness claim |

## Next safe work

- Preserve Build #346 as the compile-only baseline; do not rebuild unchanged.
- Keep the `CONFIG_TOOLS_SUPPORT_RELR` delta and vendor module-set mismatch explicit in future reports.
- If a new source change is proposed, require a narrowly scoped static review and compile-only comparison, and record its exact commit and artifact hashes.
- Continue treating physical boot, KernelSU runtime, module loading, recovery, and peripheral validation as separate unverified gates.

**Final status: TARGET CONFIG ALIGNMENT AND KERNELSU STATIC LINK EVIDENCE RECORDED; CONFIG/MODULE/PERIPHERAL CAVEATS OPEN; AVB AND DEVICE BOOT GATES NOT CLEARED; HOLD.**
