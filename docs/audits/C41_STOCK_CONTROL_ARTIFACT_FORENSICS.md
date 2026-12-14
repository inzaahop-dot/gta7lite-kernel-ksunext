# C41 — Stock-control artifact forensics and RWE evidence recovery

**Target:** Samsung SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / ARM64 / Linux 4.19.191  
**Scope:** Read-only inspection of an existing GitHub Actions artifact. No source changes, no rebuild, and no device operation.  
**Disposition:** Additional stock-control and ARM64 permission-source evidence recovered; direct stock-vs-KernelSU PHDR comparison remains unavailable.

## 1. Artifact provenance

GitHub Actions artifact:
- Name: `t225-beye4-kernelsu-compile-only`
- Artifact ID: `15949722992`
- Workflow run: `47557314652`
- Branch: `work/t225-beye4-lld-validation`
- Commit: `c06c6b0cdb7e674641ae8568dfd4807dc3ea9e41`
- Created: 2026-12-05T19:38:15Z
- Size: 35,268,956 bytes
- GitHub artifact SHA-256: `8a6fea101789a64d6d55780658d3037e2367b63823e0d532561bbcce013b7416`

The downloaded ZIP was independently hashed and matched the GitHub artifact digest exactly.

## 2. Contents recovered

The archive contains:
- `vmlinux-program-headers.txt` for the KernelSU-enabled build.
- `Image-stock-baseline.gz` for the stock-config ABI control.
- `vmlinux-stock-baseline-section-headers.txt`.
- `stock-baseline-build.log`.
- `stock-baseline-config-audit.txt`.
- `arm64-memory-audit/source-audit.txt`.
- `arm64-memory-audit/runtime-ro-check.txt`.
- ARM64 linker and page-table source snapshots.

It does **not** contain a stock-control `vmlinux` or `vmlinux-stock-baseline-program-headers.txt`. Thus the missing PHDR comparator was not recovered.

## 3. RWE finding and source-level permission evidence

The KernelSU `vmlinux-program-headers.txt` still reports the first LOAD segment as `RWE`, mapped to `.head.text` and `.text`.

The recovered `runtime-ro-check.txt` records these source-level checks as PASS:
- `kernel_init()` calls `mark_readonly()` after `free_initmem()`.
- ARM64 `mark_rodata_ro()` remaps `.rodata` with `PAGE_KERNEL_RO`.
- `rodata_enabled` defaults to true under strict kernel RWX.

This is meaningful source evidence that the kernel has a post-init read-only transition for rodata. It is **not** a runtime memory-permission measurement, and it does not prove that every byte in the RWE ELF LOAD segment becomes non-writable or executable-only after boot. The check is not a tablet runtime test.

## 4. Stock-control limitations

The archive includes a stock-config ABI control build log and a stock baseline compressed Image, but not its ELF program headers. The stock-control audit explicitly describes the control as using a workflow-prepared source tree with Kconfig namespace normalization and a MediaTek clock-table lifetime adjustment; it is not a byte-for-byte pristine Samsung build.

The stock baseline section-header listing cannot substitute for program headers. It cannot establish whether the stock-control ELF also had an RWE LOAD segment.

## 5. Evidence matrix

| Claim | Result |
|---|---|
| KernelSU RWE LOAD segment exists | CONFIRMED |
| Matching archived stock-control Image exists | CONFIRMED |
| Stock-control section-header listing exists | CONFIRMED |
| Stock-control PHDR listing / ELF exists in this artifact | NOT PRESENT |
| ARM64 source has post-init rodata read-only transition | PASS, source-level |
| Actual tablet runtime page permissions measured | NO |
| RWE is a KernelSU-introduced regression | UNKNOWN |
| RWE is harmless in all runtime mappings | NOT ESTABLISHED |

## 6. C41 decision

C41 recovers useful evidence that C16's inspected run folder did not preserve: the source-level ARM64 read-only transition audit and the stock-control compressed Image. This narrows the uncertainty around rodata handling, but does not close the ELF regression comparison.

No linker flags, linker scripts, kernel source, build workflow, or device state are changed.

**C41: PASS for artifact provenance/hash verification and source-level rodata permission audit; PARTIAL for RWE investigation.**

**Overall project: HOLD / NO-GO for installation.** No boot-image installation, flashing, partition modification, verification bypass, or device-side experiment is proposed or authorized.

## 7. Next evidence target

The next useful step is to inspect other retained compile artifacts and workflow logs for a stock-control `vmlinux` or explicit stock PHDR output. If none exists, the RWE regression comparison remains UNKNOWN; repeated report-only passes cannot resolve it.
