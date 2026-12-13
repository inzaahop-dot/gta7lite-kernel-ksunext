# Next-stage decision — SM-T225 BEYE4 offline audit

**Decision:** continue with read-only DTBO/VBMeta and firmware-metadata analysis only. Overall compatibility remains **HOLD**. Do not construct a boot image, flash package, or write any device partition.

## Required answers

1. **Is AP integrity confirmed? — PASS for internal TAR.MD5 consistency; authenticity remains unverified.**
   Main AP: 5,915,494,525 bytes, SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`. The final 125 bytes contain the 32-character footer, two spaces, exact `.tar` basename and newline. The aligned TAR prefix is 5,915,494,400 bytes; `head -c 5915494400 "$AP" | md5sum` returned `acc020a7f93f9e6f0d812e7a9b89bf39`, matching the footer. This does not prove a trusted Samsung origin or signature.

2. **Was boot fully decompressed? — PASS for the complete `boot.img.lz4` frame and its principal sections.**
   The AP member SHA is `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df`; `lz4 -t` and `lz4 -d` exited 0; output is 33,554,432 bytes, SHA-256 `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`. Header v2 section offsets were checked. Kernel gzip and ramdisk gzip tests passed. The kernel is ARM64 (`ARMd`) and reports release `4.19.191-28847731-abT225XXSBEYE4`. The embedded DTB container was extracted and hashed but not internally decoded; no boot image was repacked.

3. **Was the real stock kernel obtained? — YES, as a file extracted from the verified stock AP boot payload.**
   Header-sized `kernel.gz`: 15,842,433 bytes, SHA-256 `f31da5ca3c72b62b766f4896f0afcea5057c136501dd2544b57eb6b5cd1b973b`; `gzip -t` passed. Decompressed Image: 32,518,160 bytes, SHA-256 `a4be3803f1be533ad91e70be1be99a30c0f470bac2e0e6bc672e852ccb417eb5`. The embedded stock config was also recovered and gzip-validated. CI and stock release/architecture match; raw kernel hashes and sizes differ, so this is not a binary-equivalence or runtime-compatibility result.

4. **Can DTBO/VBMeta analysis continue? — YES, read-only.**
   The AP DTBO frame passed LZ4 validation and yielded one 37,357-byte FDT entry whose SHA-256 exactly matches the CI overlay artifact. The Android DT table declares `total_size=37,421`; 4,211 additional decompressed bytes remain uninterpreted. Both correctly extracted VBMeta files pass LZ4 validation and begin with `AVB0`. Continue by parsing the current AP's descriptors, signatures, keys/chains, rollback values and partition digests with a trusted AVB verifier. No signature/acceptance conclusion has yet been established.

5. **What remains BLOCKED?**
   - Independent AP authenticity/provenance from a trusted Samsung source.
   - Meaning of the DTBO bytes beyond the declared table size and internal decoding of the boot DTB container.
   - Full AVB descriptor, signature, chain, trusted-key, rollback-index and digest verification.
   - `super.img.lz4` internals and reconciliation of boot-header OS field `0x18000195` with actual system build properties.
   - Bootloader DTBO selection, modified-boot AVB acceptance, module/runtime behavior, and recovery/rollback on the target SM-T225.
   - Physical-device checks: the available shell host is TECNO LH7n, not SM-T225.

## Evidence and command scope

All firmware extraction commands used only the named main AP:
`/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`.
The separate `no recavery/AP.tar` was not used. AP members and derived files were written only under `/data/local/tmp/t225-offline-audit-20261213/`; the source AP SHA-256 was unchanged after extraction.

`BOOT_IMAGE_REPORT.md` records exact member/output sizes, SHA-256 values, LZ4/gzip/CPIO commands and boot section offsets. `KERNEL_COMPARISON.md` records stock-vs-CI image and normalized config comparisons. `COMPATIBILITY_MATRIX.md` and `RECOVERY_READINESS.md` preserve the overall HOLD and remaining gates. No kernel build, boot image creation, flash package, or device write occurred.

## C8 final static blocker update — 2026-12-13

This addendum preserves the earlier decision above and records the C8 re-check against the same main AP.

| Gate | C8 status | Evidence |
|---|---|---|
| Main AP identity | **PASS (internal consistency only)** | Rechecked size 5,915,494,525 and SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`; no external Samsung authenticity claim. |
| EXT4/property inspection | **BLOCKED** | Main-AP member `super.img.lz4` SHA `4c18da01183e0ce737d3cff103d8f622ae9baf5e74624f41b6430a2364c10f38`; decoded sparse super SHA `67e60c1bf2ed54cadf58593e6e4bf3d8048b091268ad5013c5605da6e9870c4c`. C7 verified LP metadata and ext4 magic; C8 found no accessible ext4 reader, so requested `build.prop` values were not obtained. |
| DTBO trailer | **BLOCKED** | Decoded DTBO SHA `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`; 4,211 nonzero bytes occur outside declared table `total_size`. AOSP docs define the standard table, not this vendor trailer. Signature not validated. |
| SKZ / EUR OPEN | **BLOCKED** | AP entry SHA `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` equals the recorded CI EUR overlay; generic AOSP documentation explains possible selection fields, but exact Samsung SKZ selection is unavailable. |
| Recovery | **BLOCKED** | Five AP component streams hash-match their main AP members and their previous full LZ4 decode passed. C93 records no tested exact-device restoration route. Loose recovery file differs from AP recovery output. |

The Android shell still reports host `TECNO LH7n`; no SM-T225 bootloader, verified-boot decision, recovery exercise, or runtime test was performed. C8 did not access `no recavery/AP.tar` or read `AVB-HEX-DUMP.txt`. No boot image, Odin archive, installer, or flash package was created; no build or device write occurred.

**C8 decision: EXT4 BLOCKED; DTBO trailer BLOCKED; SKZ/EUR BLOCKED; Recovery BLOCKED; Overall HOLD.** The next permissible work is read-only research/tooling to obtain property values and authoritative format/selection evidence. This decision is not authorization to package or install.
