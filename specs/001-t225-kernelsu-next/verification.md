# Verification Report — T225 BEYE4 KernelSU Next

> This Spec Kit branch is based on `audit/build157-stock-avb-analysis`, the 23-commit-ahead audit line used for run #175. It is not based on the older `work/t225-ksu-stock-abi-build` branch.

Date: 2026-11-30  
Workflow run: [#175](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46407776169)  
Run ID: 46407776169  
Run head branch: `audit/build157-stock-avb-analysis`  
Run head commit: `4a9e42bb0b9fedbe004e307c79efd1aed5186a85`  
Artifact: `t225-beye4-kernelsu-compile-only`  
Artifact ID: 15372198318  
Artifact SHA-256: `4882200feeeca2654667732ed3e32ae5ee185cf06614d79a8bc286de4e4a4d7b`  
Job: `compile-ksu-kernel` — completed successfully; 34 main steps completed successfully.

## Confirmed PASS

- Samsung OSRC base and T225 BEYE4 delta archive pins were checked by CI.
- Target: SM-T225 LTE / T225XXSBEYE4 / Linux 4.19.191.
- KernelSU Next source pin: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.
- Manager target: KernelSU Next Stable 3.4.2 build 33355, UAPI 5.
- Final `.config` is byte-for-byte identical to the stock-derived KernelSU config snapshot; SHA-256 `e7b01f27552be75f7955280b720816f3fc741ac397d64c9b3a41626b0200ec97`.
- Stock vendor `module_layout` CRC `0xa6405d15` matches the KSU-enabled build.
- CI reports UAPI 5 compatibility, unchanged public feature IDs, UAPI-6 preinit compiled out, and stock seccomp layout preserved.
- Compiled FDT is classified as a DTBO overlay; it is not substituted for the base DTB.
- `Image.gz`: 15,464,382 bytes; SHA-256 `3fb9b1bf17f2431dea8f52440b2f5e4a5d8e98c51448a3f1069836f4def273cf`.
- Independently decompressed `Image.gz` and the original gzip payload; both produce byte-identical 32,583,696-byte ARM64 Image data with `ARMd` magic at offset 56.
- Zopfli-compressed kernel fits the recorded stock kernel component capacity (15,842,433 bytes).
- AVB parser test suite: 21 tests passed.
- Three duplicate MT6359 module exports are recorded as present in the stock baseline too; the exact vendor module-load list was not available, so runtime impact remains unresolved.

## Additional firmware-chain evidence from the offline package audit

The separate AP/AVB audit records these checks:

- Stock `vbmeta.img` and `vbmeta_system.img` are internally consistent AVB 1.0 SHA256_RSA4096 objects; their embedded signatures verify against their embedded public keys.
- The stock `boot` and `recovery` salted hash descriptors match the extracted stock images.
- Root vbmeta delegates `prism` and `optics` through chained descriptors at rollback-index locations 1 and 2. Child vbmeta signatures and public-key hashes were reported to match the parent chain.
- The PRISM and OPTICS hashtree comparison found one leaf mismatch at data block 0 in each image; all other leaf hashes matched. FEC areas are present, but FEC decoding has **not** been completed. Do not claim these two images are fully verified.
- The root descriptors for `bootloader`, `lk`, and `tee1` are not all freshly verified against the complete matching BL archive. The actual logical partition contents in `super.img` were not available for full hashtree verification.
- The full five-file AP/BL/CP/CSC/HOME_CSC firmware archives were not available together for a fresh complete package/member audit.
- The separately recorded structural candidate is 33,554,432 bytes, SHA-256 `8086da3c3268fe24948f72e0fe3111130fabf331ed3a55c4f67c6917b51f4b89`. Its ramdisk, base-DTB container and 703-byte trailer were preserved, and its payload fits the stock descriptor size boundary. Its salted digest does **not** match the stock boot descriptor; this candidate is not authenticated or approved.

## Important NOT RUN / BLOCKED

- The run's own `boot-repack-status.txt` states: `SKIPPED: no pinned stock boot/dtbo URLs supplied; no boot image was assembled.`
- Therefore run #175 does not prove a candidate boot image was generated or structurally accepted.
- AVB parser unit tests validate parser behavior against test fixtures; they do not prove the device bootloader trusts a modified image.
- The artifact does not contain a device boot test, recovery test, or runtime KernelSU test.
- Full chained AVB/hashtree/FEC validation is not complete.
- The device's exact acceptance policy for a modified kernel is not established.

## Warnings / review

The kernel build log contains warnings in legacy vendor/MediaTek/GPU sources (including format and pointer-type warnings), as well as deprecation and unused-code warnings. The build completed, but this report does not claim every warning was compared against an identical clean-stock build. Review before release; do not make speculative driver changes without a controlled baseline comparison.

## Decision

**HOLD — NOT SAFE/APPROVED FOR DEVICE INSTALLATION.**

The kernel compile, stock-derived config, ABI and selected static checks are supported by run #175. The boot image and AVB trust path are not. No device action should be taken on the basis of this artifact. Continue with exact stock boot/DTBO and full AVB-chain analysis; if a trusted device-supported path cannot be established without bypassing verification, stop the modified-kernel release path.
