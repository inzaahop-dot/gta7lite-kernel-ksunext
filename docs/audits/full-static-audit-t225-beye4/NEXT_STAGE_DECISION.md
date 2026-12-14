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

## C9 final target compatibility update — 2026-12-13

C9 performed the read-only pass requested above: the five ext4 partitions were read directly, the AVB chain was checked with an independent parser, the build DTBO was compared with the AP payload, and the build ABI was checked against Samsung's own vendor modules. The overall decision is unchanged: **HOLD**.

| Gate | C9 status | Evidence |
|---|---|---|
| AP identity / internal integrity | **PASS (internal), BLOCKED (authenticity)** | Size 5,915,494,525; SHA-256 `a235b591…eb2b8f`; footer MD5 `acc020a7…9bf39` equals the tar-body MD5. No trusted external reference. |
| Target OS / product identity | **PASS** | Ext4 readback: SM-T225 / gta7lite / gta7litexx, Android 14, `UP1A.231005.007.T225XXSBEYE4`, patch 2025-05-01, vendor API 31, `ro.board.platform=mt6765`. |
| `super` / LP / ext4 | **PASS** | LP metadata v10, 2 slots, five readonly linear extents; ext4 block count × 4,096 equals each AVB image size. |
| DTBO payload | **PASS** | Repository-built `mt8768t_gta7lite_eur_open_00.dtb` is byte-identical (SHA-256 `6356171b…b3e31`) to the AP's sole DTBO entry. |
| DTBO trailer / selection | **BLOCKED** | 4,211-byte `SignerVer02` trailer mapped; RSA checks with both embedded RSA-2048 certs failed; entry `id`/`rev`/`custom[]` all zero; no Samsung selection rule. |
| Kernel config parity | **PASS** | Device stock config differs from the CI config only by the six `CONFIG_KSU*` options; zero unexpected changes. |
| Kernel ABI (static) | **PASS (static), NOT TESTED (runtime)** | CI `Module.symvers` 12,601 symbols, 0 CRC mismatches; Samsung vendor modules (661 `__versions` entries) show 0 CRC mismatches and `module_layout=0xa6405d15`. |
| AVB internal consistency | **PASS** | Both header hashes MATCH; both RSA-4096 signatures verify with the embedded key `052e62fb…1f5ea6`; boot/recovery salted hashes MATCH; five dm-verity roots MATCH. |
| AVB OEM trust | **BLOCKED** | No Samsung OEM certificate/chain and no device verified-boot record; embedded key proves internal consistency only. |
| Descriptors absent from AP | **NOT TESTED** | `bootloader`, `lk`, `tee1`, `prism`, `optics` images are not in this AP. |
| Recovery image | **PASS (integrity), BLOCKED (route)** | Stock recovery 38,797,312 bytes, AVB hash MATCH, same kernel as boot; no restore exercise on SM-T225. |
| Runtime / modified-boot acceptance | **BLOCKED / NOT TESTED** | No boot image, no target device, no bootloader acceptance evidence. |

**Closed in C9:** EXT4/property readback, DTBO payload identity, config parity reconfirmation, static module ABI (vendor-module anchored), and AVB internal consistency.

**Still blocking:** AP origin authenticity, DTBO trailer signature and SKZ/EUR selection, Samsung AVB trust anchor, descriptors for `bootloader`/`lk`/`tee1`/`prism`/`optics`, modified-boot acceptance, recovery exercise, and runtime.

**Safest next step:** remain read-only. The highest-value additions are a read-only record from a real SM-T225 (Download-mode product/CSC/warranty fields or authorized `getprop`/boot log), a second independent source for the same BEYE4 AP to cross-check its SHA-256, and hash checks of matching BL/CP/CSC packages if restore readiness is required. No flash, unlock, AVB bypass, boot image or installer is authorized by this decision.

## C10 final target compatibility update — 2026-12-13

C10 completed the read-only static evidence pass: full `.ko` inventory, boot/recovery boundary maps, LP metadata vs boot-slot reconciliation, DTBO trailer structural map, AVB evidence precision, kernel build audit, restore provenance, repository hygiene, and the consolidated matrix/final report.

| Gate | C10 status | Basis |
|---|---|---|
| AP identity / internal integrity | **PASS** | Size 5,915,494,525; SHA-256 `a235b591…eb2b8f`; footer MD5 equals tar-body MD5. |
| AP authenticity | **BLOCKED** | No trusted Samsung reference. |
| Target OS / product identity | **PASS** | Ext4 readback (SM-T225 / gta7lite / Android 14 / MT6765). |
| CSC identity | **PARTIAL** | Historical C10 wording attributed SKZ to AP naming; C13.1 corrects this: the AP basename does not contain SKZ. The C10 package hashes had not been re-verified at that stage. |
| LP metadata / slot layout | **PASS (LP), PARTIAL (slot)** | LP structure PASS; slot status A-only is a static inference only. |
| DTBO payload identity | **PASS** | Byte-identical to CI overlay. |
| DTBO trailer signature | **BLOCKED** | Structural map only; no signature validation. |
| DTBO selection | **BLOCKED** | No rule found; entry id/rev/custom all zero. |
| Kernel config parity | **PASS** | Exactly six KSU options, zero non-KSU changes. |
| Kernel build reproducibility | **PASS** (recorded runs) | #346/#349 identical vmlinux/Image.gz/Module.symvers; C10 did not re-run CI. |
| Kernel ABI (static) | **PASS** | 10 AP vendor modules, 983 `__versions` entries, 0 CRC mismatches, `module_layout=0xa6405d15`. |
| AVB internal consistency | **PASS** | Header hashes MATCH, RSA-4096 signatures Verified OK, boot/recovery salted hashes MATCH, five dm-verity roots MATCH. |
| AVB OEM trust anchor | **BLOCKED** | Embedded key only. |
| Boot/recovery image boundaries | **PASS** | Full region maps produced. |
| Recovery provenance | **PARTIAL** | Stock recovery present and AVB-covered; BL/CP/CSC not verified. |
| Restore readiness | **BLOCKED** | No restore exercised. |
| Modified boot acceptance | **BLOCKED** | No signed custom boot. |
| Runtime / KernelSU manager / module loading | **NOT TESTED** | No target device. |

**Overall: HOLD.** `READY TO FLASH` is not assigned.

Key C10 artifacts: `C10_ABI_COMPLETE_REPORT.md`, `C10_BOOT_RECOVERY_BOUNDARY_REPORT.md`, `C10_SLOT_LAYOUT_REPORT.md`, `C10_DTBO_TRAILER_REPORT.md`, `C10_AVB_EVIDENCE_REPORT.md`, `C10_KERNEL_BUILD_REPORT.md`, `C10_RESTORE_READINESS_REPORT.md`, `C10_REPOSITORY_AUDIT.md`, and `C10_FINAL_REPORT.md` in `docs/audits/`.

## C11 final update — 2026-12-14

C11 completed the read-only evidence/provenance documentation pass: recovery boundary size correction, firmware provenance, CSC consistency, SignerVer02 research, AVB trust requirements, device evidence checklist, build quality review and the consolidated C11 final report.

| Gate | C11 status | Basis |
|---|---|---|
| Recovery boundary sizes | **PASS (corrected)** | Full decoded recovery 38,797,312 B vs AVB image_size 29,616,656 B; trailing 9,180,656 B outside AVB coverage (see C11_RECOVERY_BOUNDARY_CORRECTION.md) |
| AP provenance | **PARTIAL** | AP components verified; external authenticity BLOCKED |
| CSC identity | **PARTIAL** | Naming-level only; BL/CP/CSC not re-verified |
| DTBO trailer / selection | **BLOCKED** | Spec search unavailable; signature unvalidated |
| AVB internal consistency | **PASS** | Header hashes, RSA-4096 (embedded key), salted hashes, five dm-verity roots MATCH |
| AVB trust anchor | **BLOCKED** | No Samsung OEM cert/chain or device record |
| Device evidence | **BLOCKED** | No SM-T225 connected (host is TECNO LH7n) |
| Build quality | **PARTIAL** | Static audit done; duplicate exports and a RWE LOAD segment recorded |

**Overall: HOLD.** `READY TO FLASH` is not assigned.

## C12-F live-device compatibility update — 2026-12-14

C12-F compared the supplied confirmed diagnostic record from a real SM-T225 (the tablet is not the TECNO LH7n shell host; the tablet was not accessed in the C12 session and no root/bypass was attempted) with the C10/C11 static audit and the recorded KernelSU Next build. New reports: `C12_LIVE_DEVICE_REPORT.md`, `C12_BUILD_COMPATIBILITY_REPORT.md`, `C12_REMAINING_BLOCKERS.md` in `docs/audits/`.

| Gate | C12-F status | Basis |
|---|---|---|
| Live identity vs static (model/device/product/build/fingerprint/kernel/arch/platform) | **PASS** | Exact matches with C9/C10 ext4 readback and stock/CI release string (string/value level) |
| Android/API | **PARTIAL** | Android 14 matches; supplied API 34 is system-side, C10 vendor API 31 is a separate property; live vendor API not supplied (UNKNOWN), no contradiction |
| CSC identity / package mapping | **PARTIAL** | Live SKZ was reported, but the prior claim that it matched the AP basename was incorrect: the basename has no SKZ token. Parent-directory and CSC archive/PIT labels do not establish package-to-live-CSC mapping. |
| Live partition names vs AP/LP/AVB | **PARTIAL** | Purpose matches for boot/recovery/dtbo/vbmeta/vbmeta_system/super/userdata and dm logical partitions; `vbmeta_vendor` (p41) purpose/content/chain UNKNOWN; live `system` mounted state UNKNOWN |
| Live partition contents / sizes | **UNKNOWN / BLOCKED** | No live size/hash obtainable (`/sys/class/block/*/size` denied); presence does not prove AP-identical contents |
| PIT geometry | **PARTIAL** | Secondary recorded PIT IDs/capacities align with live nodes for several partitions, but the primary PIT geometry report is absent on this branch and earlier parser scopes state the real PIT was not parsed there |
| Slot layout | **PARTIAL** | Live unsuffixed names + dedicated recovery support the C10 A-only inference; no live slot property supplied |
| Verified boot live state | **PARTIAL** | `orange` + `flash.locked=0` reported (values PASS), unlocked interpretation PARTIAL under standard nomenclature; `avb_version=1.2` compatible-only; Samsung acceptance policy UNKNOWN |
| Live config / loaded modules | **BLOCKED** | `/proc/config.gz` unavailable, `/proc/modules` denied (no root, no bypass). Not an incompatibility finding |
| Kernel release match | **PASS (string only)** | Does not prove boot compatibility of the KernelSU Next build |
| Static ABI / config parity / DTBO payload identity | **PASS (static)** | Unchanged from C10/C11; runtime loading NOT TESTED |
| AVB OEM trust / modified-boot acceptance | **BLOCKED** | Orange/flash.locked values do not prove acceptance; no OEM key/chain or device key-hash record |
| DTBO trailer signature / selection | **BLOCKED** | Unchanged; live dtbo presence resolves neither |
| Recovery/restore route | **BLOCKED** | Live recovery partition exists (purpose PASS, content UNKNOWN); no restore exercised |
| Runtime / KernelSU manager / module loading | **NOT TESTED** | Boot completed=1 reported for the running system only |

**Overall: HOLD.** `READY TO FLASH` is not assigned. The live record strengthens identity and naming-level correspondence but closes no critical blocker: AP authenticity, BL/CP/CSC packages, live contents/PIT primary evidence, `vbmeta_vendor`, AVB trust, DTBO signature/selection, modified-boot acceptance, recovery route and all runtime tests remain open (see `C12_REMAINING_BLOCKERS.md`).

## C13 final update — 2026-12-14

C13 performed the deep static compatibility & firmware trust audit using only existing files and recorded reports. New reports: `C13_VBMETA_VENDOR_REPORT.md`, `C13_PIT_PARTITION_AUDIT.md`, `C13_SIGNERVER02_RESEARCH_REPORT.md`, `C13_FIRMWARE_PROVENANCE_REPORT.md`, `C13_AVB_TRUST_CHAIN_REPORT.md`, `C13_KERNELSU_BUILD_QUALITY_REPORT.md`, `C13_RESTORE_READINESS_REPORT.md`, `C13_FINAL_REPORT.md` in `docs/audits/`.

| Gate | C13 status | Basis |
|---|---|---|
| VBMETA vendor | **UNKNOWN** | C12 live record reports node p41; PIT ID 41 is reported in secondary records; AP inventory lacks a separate `vbmeta_vendor.img` member and analysed vbmeta files have no descriptor by that name. Actual partition payload, signature and chain relationship remain UNKNOWN. |
| PIT primary re-verification | **PARTIAL** | C13 reports extraction/hash of the CSC PIT stream (7,932 B; SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`); C13.1 reproduction is BLOCKED. The count of 56 entries is reported only, not a complete independent parse. |
| SignerVer02 public spec | **UNKNOWN** | Public search was unavailable; whether a public specification exists is not determined. Failed RSA candidates do not prove corruption or invalidity under an unknown scheme. |
| DTBO signature / selection | **BLOCKED** | Unchanged from C10/C11; RSA candidates failed, no selection rule |
| AP authenticity | **UNKNOWN** | No authoritative Samsung source/checksum establishes origin. C13 local SHA-256 does not prove authenticity. |
| BL/CP/CSC local hashes | **PARTIAL** | C13 history confirms local hashing was launched for AP, BL, CP, CSC and HOME_CSC; recorded values are reported C13 measurements. C13.1 independent reproduction is **BLOCKED**: source files are unavailable and raw stdout was not archived. These hashes do not prove Samsung authenticity or package-level restore suitability. |
| CSC identity / mapping | **PARTIAL** | The supplied live record reports CSC SKZ. The AP basename does not contain SKZ; SKZ occurs in the parent-directory name, while CSC archive/PIT names contain OXM/EUR OPEN labels. Their mapping is not proven. |
| AVB internal consistency | **PASS** | Unchanged from C10/C11 (header hashes, RSA-4096 embedded key, salted hashes, five dm-verity roots) |
| AVB OEM trust anchor | **BLOCKED** | Unchanged from C10/C11 |
| KernelSU Next build quality | **PARTIAL** | Pin/UAPI-5 patch/toolchain/output hashes/config parity/symbol CRC PASS; 3 duplicate exports and 1 RWE LOAD segment recorded; runtime NOT TESTED |
| Restore readiness | **BLOCKED** | Unchanged from C10/C11/C12; no restore exercise |

**Overall: HOLD.** `READY TO FLASH` is not assigned.

## C13.1 correction — 2026-12-14

C13 execution history confirms that local hashing was launched for AP/BL/CP/CSC/HOME_CSC; recorded sizes and hashes are retained as reported C13 measurements. C13.1 independent reproduction is **BLOCKED** because `/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/` is unavailable here and raw C13 stdout is not archived. Samsung authenticity is **UNKNOWN**: local hashes do not establish provenance.

The AP basename is `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5` and contains no `SKZ`. `SKZ` is in the parent directory label and in the supplied live CSC property; CSC archive/PIT names use `OXM`/`EUR_OPEN` tokens. No package-to-live-CSC mapping is asserted. The PIT's 56-entry count remains a reported value; complete independent geometry parsing is still outstanding. Search unavailability is not proof that SignerVer02 lacks a public specification. Final decision remains **HOLD**.


## C20 update — 2026-12-14

C19 identified incomplete AArch32 stat-family sucompat path rewriting in the original manual-hook integration. A separate experimental branch `work/t225-beye4-arm32-stat-compat-hooks` adds hooks to `compat_sys_newstat`, `compat_sys_newlstat`, `sys_stat64`, `sys_lstat64`, and `sys_fstatat64`, retaining the existing native `newfstatat` and `fstat64` return-side hooks.

Evidence:
- C104 expanded transformation audit run 49323570166: SUCCESS; ten diffs validated; artifact SHA-256 `fa781e867f6ed9f5ef7cfb4fd1a1b5b89bcb5920554a2b47fb2807615f64cf42`.
- Compile-only run 49323500503: integration step passed; kernel compile step still in progress at the time of this update.

Do not treat the AArch32 extension as build-validated until the compile run completes. Do not treat compilation as runtime or boot proof. Firmware authenticity, AVB OEM trust, DTBO SignerVer02/region selection, restore path, manager handshake, and device runtime remain open. Overall status: HOLD; no READY TO FLASH.
