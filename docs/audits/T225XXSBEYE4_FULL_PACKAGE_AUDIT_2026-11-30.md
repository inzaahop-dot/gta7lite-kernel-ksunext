# SM-T225 / T225XXSBEYE4 — Full firmware-set audit (available evidence)

Date: 2026-11-30
Device target: Samsung Galaxy Tab A7 Lite LTE, SM-T225
Firmware family: T225XXSBEYE4 / CSC OXM (SKZ lineage)
Audit mode: offline, read-only. No device writes, signing, unlock changes, or flashing.

## Executive decision

**HOLD — NOT READY TO FLASH.**

The available AP subset, AVB metadata, PRISM/OPTICS images, and KernelSU Next build #175 evidence have been inspected. Several cryptographic and structural checks pass. The complete five-file firmware set is not present in the current accessible files, the logical partitions in `super.img` have not been verified, FEC decoding for PRISM/OPTICS has not been completed, and the modified boot is not authenticated by the stock AVB boot descriptor.

This report distinguishes checks actually performed from earlier report records and missing evidence.

## 1. Firmware identity

The filenames correspond to the public OXM package naming for `T225XXSBEYE4` and include the expected AP, BL, CP, CSC and HOME_CSC members. Public firmware metadata lists SKZ among OXM regional codes, Android 14, May 1 2025 security patch, and bootloader binary B(11). This confirms naming/version consistency only; it does not authenticate the bytes of local archives.

Expected package members:
- `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`
- `BL_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5`
- `CP_T225XXSBEYE4_CP30255425_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5`
- `CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5`
- `HOME_CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5`

**Limitation:** the full AP/BL/CP/CSC/HOME_CSC TAR.MD5 archives were not available in the working files. Earlier work supplied an AP-derived subset and extracted members, but the original full archives are not present for a fresh archive checksum/member-by-member audit.

## 2. Stock AP images and root AVB

Previously extracted AP image identities:

| Image | Bytes | SHA-256 | Status |
|---|---:|---|---|
| boot.img | 33,554,432 | `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` | Rechecked |
| dtbo.img | 41,632 | `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` | Rechecked |
| recovery.img | 38,797,312 | `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45` | Earlier AP-subset check passed; file not currently re-materialized |
| vbmeta.img | 7,424 | `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852` | Rechecked |
| vbmeta_system.img | 3,648 | `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b` | Rechecked after LZ4 decompression |

Results:
- `vbmeta.img` and `vbmeta_system.img` parse as AVB 1.0 `SHA256_RSA4096`.
- Both embedded header/auxiliary digests and RSA signatures verify against their embedded public keys.
- Both carry public-key SHA-256 `d60ae16551d9c692036be2cec52ba15b9406ce4ca32b5a785eaf35ac595820a0`.
- Root vbmeta rollback index = 0, flags = 0. `vbmeta_system` rollback index = 0, flags = 0.
- The stock boot image has an `AVBf` footer and embedded `AVB0` vbmeta. Its embedded RSA signature verifies.
- The root `boot` hash descriptor covers 17,734,160 bytes. `SHA256(salt || boot[0:17,734,160])` matches exactly.
- The root and `vbmeta_system` hashtree descriptors for `odm`, `product`, `system`, `system_ext`, and `vendor` are field-for-field identical. Their descriptor tree/FEC ranges are internally ordered and bounded relative to their declared offsets.

**Important limitation:** valid signatures under the public key embedded in vbmeta prove internal cryptographic consistency. They do not prove the device's hardware root of trust accepts modified images or establish the exact Samsung bootloader policy.

## 3. PRISM and OPTICS child AVB chain

The current audit inputs include sparse and raw forms of both images. Child vbmeta data was extracted using each image's AVB footer.

| Check | PRISM | OPTICS |
|---|---:|---:|
| Raw image size | 369,098,752 | 20,971,520 |
| Footer | AVBf v1.0 | AVBf v1.0 |
| Original data image size | 363,188,224 | 20,557,824 |
| Embedded vbmeta size | 2,176 | 2,176 |
| Child signature | SHA256_RSA4096 valid | SHA256_RSA4096 valid |
| Child public-key SHA-256 | `d60ae165...595820a0` | `d60ae165...595820a0` |
| Parent chain key match | Yes | Yes |
| Parent rollback location | 1 | 2 |
| Child rollback index | 0 | 0 |

The child signatures and keys agree with the parent chain descriptors. Both child vbmeta images contain one hashtree descriptor with the expected partition name and geometry.

### Hashtree data comparison

An independent leaf-to-root comparison was run against the stored hashtrees:
- PRISM: 88,669 data blocks; exactly one leaf hash mismatch, data block 0. All other 88,668 leaf hashes match. At each higher tree level, only the first hash node differs as a consequence. The root calculated from the stored top tree block matches the signed descriptor root digest.
- OPTICS: 5,019 data blocks; exactly one leaf hash mismatch, data block 0. All other 5,018 leaf hashes match. At the higher tree level, only the first hash node differs. The root calculated from the stored top tree block matches the signed descriptor root digest.
- Sparse-to-raw content equivalence was checked previously; the first blocks are present in RAW sparse chunks, and the conversion did not account for the mismatch.

Both images contain FEC areas (`fec_num_roots=2`; PRISM 2,899,968 bytes, OPTICS 163,840 bytes). **FEC decoding has NOT been completed.** Presence of FEC bytes is not proof of successful correction.

Correction to a prior chat message: a previous reply claimed that FEC had restored 255 bytes in each image and that every block then passed. That claim was not supported by a confirmed FEC decoder run and must be treated as invalid. No such successful FEC result is certified by this audit.

## 4. Other root-vbmeta hash targets

| Partition target | Status | Evidence |
|---|---|---|
| boot | PASS | Exact salted digest match against stock boot |
| recovery | PASS in earlier AP-subset report | Earlier report records exact salted digest match; raw image not currently rechecked in this session |
| tee1 | PASS | `tee-verified.img` is 2 MiB; first 781,536 bytes match root descriptor digest exactly |
| lk | PARTIAL / earlier result only | Earlier extraction work reported a candidate match; original BL archive and member inventory are not currently present for fresh verification |
| bootloader | NOT VERIFIED | Root descriptor expects 256,000 bytes; available prior BL candidate notes did not establish a matching member |

## 5. Logical partitions in super.img

Root vbmeta and vbmeta_system contain hashtree descriptors for `odm`, `product`, `system`, `system_ext`, and `vendor`. Metadata agreement and geometry were checked. The actual `super.img` / logical partition contents were not supplied in the current accessible files, so no complete data/tree verification was possible for these partitions.

## 6. KernelSU Next build #175

GitHub Actions artifact downloaded and independently checked:
- Artifact ID: `15372198318`
- ZIP SHA-256: `4882200feeeca2654667732ed3e32ae5ee185cf06614d79a8bc286de4e4a4d7b`
- `Image.gz`: 15,464,382 bytes; SHA-256 `3fb9b1bf17f2431dea8f52440b2f5e4a5d8e98c51448a3f1069836f4def273cf`
- Decompressed kernel: 32,583,696 bytes; ARM64 magic `ARMd`; text offset `0x80000`.
- The selected gzip and the original gzip decompress to byte-identical kernel images.
- Stock kernel compressed capacity: 15,842,433 bytes; selected gzip is 378,051 bytes smaller.
- Final build config is byte-identical to the pinned stock-derived KernelSU config snapshot.
- `CONFIG_KSU=y`, `CONFIG_KSU_MANUAL_HOOK=y`, `CONFIG_KPROBES=y`, `CONFIG_KRETPROBES=y`; Manager target KernelSU Next Stable 3.4.2 build 33355, UAPI 5.
- `module_layout` CRC matches expected stock vendor CRC `0xa6405d15`; stock-config vs KSU-config `module_layout.symtypes` diff is empty.
- Build artifact's 21 AVB parser tests pass.
- Compiled DTBO overlay is 37,357 bytes and matches the unique overlay entry in the exact stock DTBO image. It is an overlay, not a replacement for the base DTB container inside boot.
- Three PMIC duplicate-export warnings remain: `tpd_get_boot_mode`, `accdet_late_init`, `accdet_read_audio_res`. They also existed in the clean stock baseline; target config selects MT6357 built-ins and MT6359 variants are optional modules. The stock vendor module-load list was not available, so whether those optional modules are requested is unresolved.
- CI artifact is compile-only; its `boot-repack-status.txt` says repack was skipped. A separate local structural candidate was recorded in the earlier report, but it is not AVB-authenticated.

## 7. Modified boot candidate

The local structural candidate recorded for build #175:
- Size 33,554,432 bytes.
- SHA-256 `8086da3c3268fe24948f72e0fe3111130fabf331ed3a55c4f67c6917b51f4b89`.
- Preserves the stock ramdisk (1,480,439 bytes), base-DTB container (407,377 bytes), and trailing metadata (703 bytes) byte-for-byte.
- Payload fits the original boot descriptor image-size boundary; this is only a layout/capacity check.
- Candidate salted digest does not match the stock `boot` hash descriptor. The stock OEM signature cannot authenticate the modified kernel. The candidate is structural analysis only, not a flashable image.

## 8. Missing evidence to complete the whole package audit

The following are required for a true full-package pass:
1. Exact full AP archive or, at minimum, `super.img` plus all AVB-referenced AP members. Needed to verify actual `system`, `vendor`, `product`, `system_ext`, `odm` hashtrees and confirm complete AP member inventory.
2. Exact full BL archive. Needed to freshly verify `bootloader`, `lk`, and all bootloader-side files against root vbmeta descriptors and check the archive MD5/member inventory.
3. Exact CP archive. Needed to verify the modem firmware archive and its member integrity; CP is not covered by the listed root AVB descriptors.
4. Exact CSC and HOME_CSC archives. Needed to compare full archive integrity, member inventory, CSC configuration payloads and whether both archives are consistent. The previously extracted PRISM/OPTICS images from CSC and HOME_CSC were byte-identical, but that does not replace full-archive verification.
5. A confirmed FEC decoder run for PRISM/OPTICS.
6. Device-specific evidence for Samsung BEYE4 unlocked-bootloader acceptance and a tested recovery route; static offline analysis cannot prove runtime behavior.

## Final release gate

**HOLD — DO NOT FLASH.** The stock metadata and many extracted images are internally consistent, but this is not a full archive audit and the modified KernelSU boot is not authenticated by stock AVB. No firmware package has been assembled or approved for installation.


## 9. Supplemental source archive received — 2026-11-30

A user-uploaded `Download.7z` was opened and its four contained TAR.MD5 files were read and their TAR member tables parsed. The 7z archive is 350,847,597 bytes; SHA-256:

`e7faa0898e3c7612a2fc4c9323d5cd56d81f39b80927cd3d2440a93c29f87399`

Archive inventory (compressed TAR.MD5 member sizes):

| Member | Bytes | TAR members confirmed |
|---|---:|---|
| `BL_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 2,150,510 | `preloader.img.lz4`, `lk-verified.img.lz4`, `param.bin.lz4`, `up_param.bin.lz4`, `efuse.img.lz4`, `vbmeta.img.lz4`, `grd_fw.img.lz4` |
| `CP_T225XXSBEYE4_CP30255425_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 30,341,228 | `md1img.img.lz4` |
| `CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 212,060,262 | `GTA7LITE_EUR_OPEN.pit`, `cache.img.lz4`, `omr.img.lz4`, `prism.img.lz4`, `optics.img.lz4`, metadata |
| `HOME_CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 212,029,547 | `cache.img.lz4`, `prism.img.lz4`, `optics.img.lz4`, metadata |

The 7z archive opens successfully and all four nested TAR member tables parse. This is not a full cryptographic verification of the Samsung TAR.MD5 appended checksums or of the LZ4 payload contents. The CSC/HOME_CSC PRISM and OPTICS payloads are present; their AVB/FEC analysis remains subject to the findings in section 3.

**Correction to sections 1, 4 and 8:** full BL, CP, CSC and HOME_CSC TAR.MD5 archives are now available in the newly uploaded source archive. The AP TAR.MD5 archive is still absent. The previously noted BL `lk` and `bootloader` targets can now be rechecked against the actual BL archive; no new pass is claimed until that check is performed.

**Current package completeness:** 4 of 5 expected Samsung firmware archives present; AP is missing. **Release decision remains HOLD — NOT READY TO FLASH.**


### 9.1 BL archive payload recheck

The seven BL LZ4 members were decompressed successfully with an LZ4 frame decoder. The decompressed `vbmeta.img` is 7,424 bytes and its SHA-256 is `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852`, matching the previously audited root vbmeta image. The `lk-verified.img` payload is 2,097,152 bytes; its first 1,784,656 bytes produce the exact root descriptor salted digest `53f077d41d12438725740f8df033884eff13f31b35e9fee37cdec0f43519d76f`. **The LK root descriptor is now freshly verified against this uploaded BL archive.** No BL member has yet been established as the 256,000-byte `bootloader` descriptor target; that target remains unverified.


## 10. AP subset archive received and inspected — 2026-11-30

User supplied `Ap.7z` (50,304,346 bytes), SHA-256:

`54311facc2e30f6dc08414d507e9cb73bc12f011b750f4ac0fcdbc9360d791d8`

The archive opened successfully. All 11 entries were fully read and extracted; their LZ4 frames all decompressed successfully. Inventory:

| AP member | Decompressed bytes | SHA-256 |
|---|---:|---|
| `boot.img` | 33,554,432 | `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` |
| `dtbo.img` | 41,632 | `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` |
| `gz-verified.img` | 1,120,416 | `eddabaa2eae2ca1809dda07a03cf2cfcc91a2ee22bf1ea9c3ebef8adc68ec29f` |
| `recovery.img` | 38,797,312 | `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45` |
| `scp-verified.img` | 675,680 | `b1d752180a05fb595f5e8d85370d1a995db36d63a2c8ef8a7767c455638f42ea` |
| `spmfw-verified.img` | 64,592 | `68b4c3ad22a8936c982ef20d4ca41d9383091b6da60e63c32f386b47ea2bf13b` |
| `sspm-verified.img` | 436,496 | `507fb088d946bf8e690836866ad0cd5ca17b615ac49fc33f5c78361dcc527327` |
| `tee-verified.img` | 2,097,152 | `7a8738e711ff06155d73b955510d6bf3b27c68843cd6167f2261fd308b080890` |
| `tzar.img` | 2,457,632 | `a4010a4010815e857a7a5fdb43aa8ac906c0ebd9d5a102843e44737662b3d88c` |
| `vbmeta.img` | 7,424 | `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852` |
| `vbmeta_system.img` | 3,648 | `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b` |

Fresh comparison against the previously recorded stock-image hashes passes for `boot`, `dtbo`, `recovery`, `vbmeta`, and `vbmeta_system`. The freshly decompressed `tee-verified.img` also matches the root vbmeta `tee1` salted hash descriptor over its declared 781,536-byte image range. This confirms those AP members against the existing audit values.

**Scope limitation:** this is an AP image subset, not the complete AP firmware archive. It contains no `super.img.lz4`, no `vendor_boot`/other logical-partition payload, and no AP TAR.MD5 wrapper. Consequently, the five logical-partition hashtrees (`odm`, `product`, `system`, `system_ext`, `vendor`) still cannot be validated from this archive. It also does not replace full original AP archive integrity/member-inventory verification.

### Updated package state

- AP: selected 11-image subset supplied and decompressed; full AP archive / `super.img` absent.
- BL, CP, CSC, HOME_CSC: full TAR.MD5 archives were present inside the previously supplied `Download.7z`.
- PRISM/OPTICS FEC: still not decoded; first leaf mismatch remains unresolved.
- Modified KernelSU boot candidate: still does not match the stock AVB boot descriptor and has not been runtime-tested.

**Release decision remains HOLD — NOT READY TO FLASH.** The AP subset resolves several missing image inputs and permits further checks, but does not close the super-partition, FEC, AVB acceptance, or device-runtime gates.


## 11. Superseding static recheck — 2026-12-02

This section supersedes earlier statements in this file about missing BL/CP/CSC/HOME_CSC checks, incomplete PRISM/OPTICS FEC, and unverified root hash targets. The full AP TAR.MD5 and `super.img` remain unavailable.

### 11.1 Firmware archives and root hash descriptors

The supplied `Download.7z` contains BL, CP, CSC, and HOME_CSC TAR.MD5 files. Their appended MD5 strings were recomputed over each TAR payload and all four matched. The BL, CP, CSC, and HOME_CSC TAR member tables parse successfully.

The supplied BL members were decompressed. Fresh salted SHA-256 comparisons against root vbmeta now pass for all five root hash descriptors:
- `boot`: stock `boot.img`
- `bootloader`: first 256,000 bytes of decompressed `preloader.img`
- `lk`: first 1,784,656 bytes of decompressed `lk-verified.img`
- `recovery`: stock `recovery.img`
- `tee1`: first 781,536 bytes of decompressed `tee-verified.img`

The AP-derived `Ap.7z` subset was freshly decompressed; its boot, DTBO, recovery, vbmeta, and vbmeta_system hashes match the pinned BEYE4 values.

### 11.2 PRISM / OPTICS provenance and FEC

The PRISM and OPTICS LZ4 members from CSC and HOME_CSC are byte-identical across the two archives. LZ4 decompression followed by Android sparse-to-raw conversion reproduces the exact raw image hashes already covered by `docs/PRISM_OPTICS_FEC_VERIFICATION.md`:
- PRISM: `ae4846183be4aa9550e1e2150d5891729394e301e6f489d59e4602e59ac66843`
- OPTICS: `dd72607968e947875438b600eec12dcc48d117d9884199c419fc840de6db6545`

The existing AOSP-compatible FEC audit for these exact inputs reports 255 corrected bytes in data block 0, no uncorrectable codewords, complete reconstructed hashtree matches, and signed-root matches for both images. This supersedes the older section 3 and section 10 statements that FEC decoding was incomplete.

### 11.3 Actual stock vendor-module ABI against run #263

The supplied `t225-stock-modules-abi.zip` contains ten modules listed in `modules.load`. All ten vermagic strings match `4.19.191-28847731-abT225XXSBEYE4`.

Compared with run #263's `Module.symvers` and vendor exports in the supplied module set:
- 983 symbol-version imports checked across ten modules.
- 909 kernel imports: zero CRC mismatches.
- 74 vendor-module imports: zero CRC mismatches.
- Zero unresolved imports within the supplied set.
- `module_layout` CRC `0xa6405d15` in all ten modules.

A reproducible verifier is committed at `tools/audit_stock_vendor_module_abi.py`. This check covers the supplied module set only; it is not a runtime module-load test.

### 11.4 Run #263 boot candidate

Run #263 artifact `15588538167` supplies `Image.gz` (15,211,702 bytes; SHA-256 `117f12f50b9c6272becbac81531049f9e4be5b93e71be518f0ac6976edd5b42e`). A separate structural candidate was assembled from this kernel and the exact pinned stock boot.

Candidate SHA-256: `3b380f85ad9e48b0f12eb0ea0b3e709d23e4ad5b07c9489a00d48f8f360fdc89`.

The Android boot v2 header, ARM64 gzip payload, preserved stock ramdisk, base-DTB container, 703-byte trailer, and recomputed boot ID all pass read-back checks. Candidate payload ends at 17,103,376, within the stock descriptor image-size range of 17,734,160 bytes. The candidate salted digest does not match the stock boot descriptor; the stock AVB footer and embedded vbmeta are absent. It is an unsigned structural analysis artifact only.

### 11.5 Remaining blockers and decision

- Full AP TAR.MD5 is still absent. The available `Ap.7z` is an eleven-image subset, not the complete AP archive.
- `super.img` and actual logical-partition contents for `odm`, `product`, `system`, `system_ext`, and `vendor` remain unavailable; their hashtrees are not fully verified.
- Exact BEYE4 unlocked-bootloader acceptance of a modified boot remains unverified.
- A verified end-to-end recovery/restore path and all device runtime tests remain unperformed.
- Compiler-warning review remains open.

**Decision remains HOLD — DO NOT FLASH.** The current boot candidate is not authenticated by the stock AVB descriptor, and static validation does not establish device acceptance or bootability.



## 11. Superseding correction — full AP and extracted super files previously supplied (2026-12-02)

The earlier statements that the user had not supplied the full AP or super files described only the limited subset mounted in the then-current workspace. They do not accurately describe the user's prior uploads.

Prior conversation records confirm the full AP TAR.MD5 was supplied:

- `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`
- Recorded SHA-256: `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`
- Previously described as approximately 4.13 GB (another message rounded it to approximately 6 GB; the actual archive size must be read from its file metadata).

The user also reported that a separate `download.zip` contained the AP material and all files extracted from `super`. Its complete member list and exact hashes are not currently available in the mounted workspace, so this report does not claim that those extracted logical partitions have now been independently revalidated.

The current `Ap.7z`/ `cfg.7z` attachments are an eleven-image subset and `Download.7z` contains BL/CP/CSC/HOME_CSC; none of those current files should be treated as evidence that the full AP was never supplied. The previous full-AP upload and SHA-256 record remain valid provenance until contradicted by a byte-level recheck.

**Corrected status:** full AP supply is confirmed by prior conversation records; direct revalidation of the full AP member inventory and the extracted `super` logical-partition bytes is pending because those earlier attachments are not currently mounted here. No re-upload is requested. The five AVB logical partition hashtrees remain unverified in this current session until those exact bytes are recovered and checked.


## 12. Recovered Library subset inventory recheck (2026-12-05)

The two currently available Library archives `Ap.7z` and `cfg.7z` were materialized and independently listed with a 7-Zip-capable libarchive reader.

| Archive | Bytes | SHA-256 |
|---|---:|---|
| `Ap.7z` | 50,304,346 | `54311facc2e30f6dc08414d507e9cb73bc12f011b750f4ac0fcdbc9360d791d8` |
| `cfg.7z` | 34,375,703 | `c62e97b586366d3eacf7b54540257fbec7c7def8f704e987f6f602bd8a2563e6` |

Both archives contain exactly the same eleven members, with the same uncompressed member sizes and byte-identical decompressed contents (SHA-256 compared file-by-file):

- `boot.img.lz4`
- `dtbo.img.lz4`
- `gz-verified.img.lz4`
- `recovery.img.lz4`
- `scp-verified.img.lz4`
- `spmfw-verified.img.lz4`
- `sspm-verified.img.lz4`
- `tee-verified.img.lz4`
- `tzar.img.lz4`
- `vbmeta.img.lz4`
- `vbmeta_system.img.lz4`

Neither archive contains `super.img`, `system.img`, `vendor.img`, `product.img`, `odm.img`, or `system_ext.img`. This confirms that these two available archives are duplicate-content eleven-image subsets, not a complete AP TAR.MD5 and not the extracted logical-partition set.

This does **not** invalidate the prior provenance record that the user supplied a full AP TAR.MD5 and a separate `download.zip` containing extracted super files. Those earlier uploads are not currently mounted in this workspace; their exact bytes still need to be recovered before the remaining logical-partition AVB hashtree audit can be completed.


- A recursive Library inventory on 2026-12-05 found no currently accessible file named as the full `AP_T225XXSBEYE4...tar.md5` or `download.zip`. The accessible archives are `Download.7z`, `Ap.7z`, and `cfg.7z`; prior conversation provenance for the older full AP and extracted-super upload remains preserved, but those original bytes are not currently retrievable from this Library listing.

No device communication or partition writes occurred.
