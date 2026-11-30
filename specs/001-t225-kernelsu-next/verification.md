# Verification Report — T225 BEYE4 KernelSU Next

> This Spec Kit branch is based on `audit/build157-stock-avb-analysis`, the audit line used for run #175. It is not based on the older `work/t225-ksu-stock-abi-build` branch.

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
- Independent decompression produced byte-identical 32,583,696-byte ARM64 Image data with `ARMd` magic at offset 56.
- Zopfli-compressed kernel fits the recorded stock kernel component capacity: 15,842,433 bytes; remaining margin 378,051 bytes.
- AVB parser test suite: 21 tests passed.
- Three duplicate MT6359 module exports are recorded as present in the stock baseline too; the exact vendor module-load list was not available, so runtime impact remains unresolved.

## Local structural candidate made from run #175 kernel

A separate local analysis repack used the exact stock boot image and run #175 kernel payload. This was **not** created by the #175 CI workflow; that run's optional repack step was skipped.

- Candidate size: 33,554,432 bytes.
- Candidate SHA-256: `8086da3c3268fe24948f72e0fe3111130fabf331ed3a55c4f67c6917b51f4b89`.
- Ramdisk preserved byte-for-byte: 1,480,439 bytes, SHA-256 `13cc409d423b1f3033437d5a4d3e2776ed684f895c199a1efb9d0bfbbf029529`.
- Base-DTB container preserved byte-for-byte: 407,377 bytes, SHA-256 `3088df2ca4cd90a15bf5ab7e51dc70f80567411e7b1ca75c9970a64a9c456504`.
- 703-byte trailing metadata preserved; boot ID recomputed and read-back checked.
- Candidate payload including trailer ends at offset 17,355,280, within the stock descriptor image_size of 17,734,160 bytes (378,880 bytes remaining).
- Candidate salted digest does **not** match the stock AVB boot descriptor. The candidate is unsigned and analysis-only.

This closes structural packaging checks for that exact local candidate, not AVB authentication, bootloader acceptance, or runtime validation.

## Additional firmware-chain evidence from the offline package audit

- Stock `vbmeta.img` and `vbmeta_system.img` are internally consistent AVB 1.0 SHA256_RSA4096 objects; their embedded signatures verify against their embedded public keys. This is internal consistency, not proof of device root-of-trust acceptance.
- The stock `boot` and `recovery` salted hash descriptors match the extracted stock images.
- Root vbmeta delegates `prism` and `optics` through chained descriptors at rollback-index locations 1 and 2. Child vbmeta signatures and public-key hashes were reported to match the parent chain.
- PRISM and OPTICS hashtree comparison found one leaf mismatch at data block 0 in each image; all other leaf hashes matched. FEC areas are present, but FEC decoding has **not** been completed. Do not claim these two images are fully verified.
- Root descriptors for `bootloader`, `lk`, and `tee1` are not all freshly verified against the complete matching BL archive. Actual logical partition contents in `super.img` were not available for full hashtree verification.
- The complete five-file AP/BL/CP/CSC/HOME_CSC firmware set was not available together for a fresh complete package/member audit.

## PRISM / OPTICS FEC and hashtree verification — newly completed

The exact raw PRISM and OPTICS images from the user's `PRISM_OPTICS_AUDIT.7z` archive were extracted and independently rechecked using an AOSP-compatible Reed-Solomon/FEC implementation. The read-only helper is committed as `tools/verify_avb_fec_hashtree.py`; the detailed procedure and exact reproduction commands are in [PRISM / OPTICS FEC verification](../docs/PRISM_OPTICS_FEC_VERIFICATION.md).

For both partitions, 255 bytes in data block 0 were corrected in memory (one correction per affected RS codeword); 3,841 codewords were unchanged and none were uncorrectable. After correction, the entire reconstructed Merkle tree matched the stored tree byte-for-byte, and the calculated root matched the signed child-vbmeta descriptor. This resolves the prior single-leaf mismatch for these exact images.

This completes the PRISM and OPTICS data/hashtree/FEC checks, but does not complete the entire AVB chain: BL-side targets, super logical partitions, full archive inventories, device trust policy and recovery remain open.

## Important NOT RUN / BLOCKED

- Run #175's own `boot-repack-status.txt` states: `SKIPPED: no pinned stock boot/dtbo URLs supplied; no boot image was assembled.`
- The local structural candidate described above is separate from the CI run and does not change that workflow status.
- AVB parser unit tests validate parser behavior against test fixtures; they do not prove the device bootloader trusts a modified image.
- No device boot test, recovery test, or runtime KernelSU test exists.
- Full chained AVB/hashtree/FEC validation is not complete.
- The device's exact acceptance policy for a modified kernel is not established.

## Warnings / review

The kernel build log contains warnings in legacy vendor/MediaTek/GPU sources (including format and pointer-type warnings), as well as deprecation and unused-code warnings. The build completed, but a complete warning-by-warning comparison against an identical clean-stock build is not recorded. Do not make speculative driver changes without a controlled baseline comparison.

## Decision

**HOLD — NOT SAFE/APPROVED FOR DEVICE INSTALLATION.**

The kernel compile, stock-derived config, ABI and selected static checks are supported by run #175. A local structural candidate preserves the boot components and fits within the stock descriptor's image-size boundary, but its digest does not match the stock AVB descriptor. Full firmware-chain validation, an acceptable device trust path, a verified recovery route, and device-level validation remain unresolved.
