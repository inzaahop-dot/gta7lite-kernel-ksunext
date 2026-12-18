# C72 — T225 BEYE4 repeated compile-only verification (run #381)

**Date:** 2026-12-18
**Workflow run:** https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/50321472672
**Source commit:** 2f7cbe55bbed7d2117a4ea3afdd632e0c7dfa046
**Build branch:** work/t225-beye4-lld-validation
**Artifact ID:** 17243369461
**Artifact size:** 63,006,606 bytes
**Artifact SHA-256:** d2b280d9501f8d5eee606e13f27a0cacc790cbb88f8dc0acacfbbf8f0e44f537
**Disposition:** Repeat compile-only run PASS; device-use status remains HOLD / NO-GO.

## 1. Workflow

The sole job compile-ksu-kernel completed successfully. All 42 steps succeeded, including the stock-config ABI control build, config parity check, KernelSU Next compile, matched compatibility-only control, Module.symvers CRC comparison, final linked KernelSU symbol audit, artifact upload, and evidence archival.

## 2. Artifact integrity

The artifact was downloaded and inspected locally. Its SHA-256 exactly matches the GitHub artifact digest. ZIP integrity test passed with no compressed-data errors. The archive contains 226 files.

## 3. Repeated static checks

- Kernel release audit passes: 4.19.191-28847731-abT225XXSBEYE4.
- Image.gz is 15,872,001 bytes and decompresses successfully; ARM64 image header audit is included.
- Stock baseline and compatibility-control compressed images are each 15,810,502 bytes.
- Config parity: eight KSU-prefixed options differ; unexpected non-KSU changes: zero.
- Module.symvers: 12,601 exports in both stock-config and KernelSU builds; zero missing stock symbols, zero shared CRC mismatches, zero KernelSU-only symbols, and zero conflicting duplicate names.
- Final linked ELF: 283 defined ksu_* symbols and zero undefined ksu_* symbols.
- Syscall-table hook init/exit and selected handler symbols are present.
- Nine AArch64 modules are listed and carry the target BEYE4 vermagic.
- ARM64 source audit confirms kernel_init() calls mark_readonly() after free_initmem(), and mark_rodata_ro() maps .rodata as PAGE_KERNEL_RO. This is source-level evidence, not live page-table measurement.

## 4. Artifact scope

The manifest identifies the output as compile-only and explicitly states that no boot image or flashable package was created and no device operation was performed. A filename scan found no boot.img, recovery image, vbmeta image, Odin archive, or flashable package in the artifact.

## 5. Conclusion

Run #381 independently repeats the successful compile-only result from run #380 on the same corrected source commit. This strengthens build reproducibility evidence but does not establish runtime initialization, manager handshake, syscall behavior, 32-bit compat behavior, module loading, peripheral functionality, suspend/resume, boot stability, AVB acceptance, or a tested recovery route.

**Result: repeated compile-only PASS. Overall project status remains HOLD / NO-GO. Do not treat the artifact as installable firmware.**
