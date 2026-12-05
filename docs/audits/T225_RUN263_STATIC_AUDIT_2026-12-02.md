# SM-T225 BEYE4 — run #263 boot and firmware static audit

Date: 2026-12-02  
Target: Samsung Galaxy Tab A7 Lite LTE / SM-T225 / gta7lite / T225XXSBEYE4 / CSC SKZ  
Scope: offline, read-only validation. No tablet partitions, bootloader settings, or device state were changed.

## Executive result

**Kernel image and supplied vendor-module ABI: PASS. Boot candidate: STRUCTURAL ONLY. Overall release: HOLD — DO NOT FLASH.**

This audit uses the current successful GitHub Actions run #263, the previously supplied stock boot/AP subset, the four Samsung firmware archives in `Download.7z`, and the supplied stock vendor-module ABI ZIP.

## 1. Run #263 kernel artifact

- Workflow run: [#263](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46844380080)
- Run ID: `46844380080`
- Commit: `e65986a5599ccc1f348e999a0cde72930d18a8f4`
- Artifact: `t225-beye4-kernelsu-compile-only`, ID `15588538167`
- Artifact ZIP size: 18,810,337 bytes
- Artifact ZIP SHA-256: `eaa743242509d34c8a8da85eccd503f03f6ef2d2312459a4fad49f7f92700d0c`
- `Image.gz`: 15,211,702 bytes; SHA-256 `117f12f50b9c6272becbac81531049f9e4be5b93e71be518f0ac6976edd5b42e`
- Decompressed ARM64 Image: 32,583,696 bytes; ARM64 magic `ARMd`; release `4.19.191-28847731-abT225XXSBEYE4`.
- Stock-config vs KernelSU `Module.symvers`: 12,601 exports on each side; zero missing symbols, zero CRC mismatches, zero duplicate conflicting names.
- Config parity: six KernelSU-related option changes only; zero unexpected non-KSU changes.

The workflow is still correctly named and scoped as compile-only. The boot candidate below was assembled separately from its artifact.

## 2. Stock module ABI — independently rechecked against actual .ko files

Input archive: `t225-stock-modules-abi.zip`, 2,026,359 bytes; SHA-256 `b35da74ec5a3bbcd41e6ead385197d369499f27c45230572ab01607e6090ec31`.

The supplied `modules.load` lists ten modules, and all ten are present. All ten report the exact target vermagic:

`4.19.191-28847731-abT225XXSBEYE4 SMP preempt mod_unload modversions aarch64`

Results against run #263's `Module.symvers` and the supplied modules' exported CRCs:

| Check | Result |
|---|---:|
| Modules checked | 10 |
| Total imported symbol versions | 983 |
| Kernel-provided imports checked | 909 |
| Kernel CRC mismatches | 0 |
| Vendor-module imports checked | 74 |
| Vendor CRC mismatches | 0 |
| Unresolved imports within supplied module set | 0 |
| `module_layout` CRC | `0xa6405d15` in all 10 modules |

This closes the earlier uncertainty for the ten supplied modules. It does not prove runtime module loading and does not cover modules absent from the supplied archive.

A reproducible verifier was added at `tools/audit_stock_vendor_module_abi.py`.

## 3. Run #263 structural boot candidate

The exact pinned stock boot image was decompressed from the supplied `boot.img.lz4` and rechecked:

- Stock boot: 33,554,432 bytes; SHA-256 `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`.
- Stock vbmeta: SHA-256 `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852`.
- Format: Android boot v2, page size 2048, header size 1660.
- Stock ramdisk: 1,480,439 bytes; SHA-256 `13cc409d423b1f3033437d5a4d3e2776ed684f895c199a1efb9d0bfbbf029529`.
- Stock base-DTB container: 407,377 bytes; SHA-256 `3088df2ca4cd90a15bf5ab7e51dc70f80567411e7b1ca75c9970a64a9c456504`.
- Preserved trailing stock metadata: 703 bytes.

Candidate assembled from run #263 `Image.gz`:

- Size: 33,554,432 bytes.
- SHA-256: `3b380f85ad9e48b0f12eb0ea0b3e709d23e4ad5b07c9489a00d48f8f360fdc89`.
- Kernel offset: 2,048; ramdisk offset: 15,214,592; base-DTB offset: 16,695,296.
- Payload plus preserved trailer ends at 17,103,376.
- The stock AVB boot descriptor covers 17,734,160 bytes; candidate layout fits with 630,784 bytes remaining.
- Ramdisk, base-DTB container, and 703-byte trailer were preserved byte-for-byte; Android boot ID was recomputed and read back.
- Stale stock AVB footer and embedded vbmeta were removed. The candidate is unsigned.

AVB result:

- Stock vbmeta signature verifies against its embedded public key; the stock boot salted hash matches its descriptor.
- Candidate salted digest: `fe5e30db0ae4fb6615aefcaee4d69b908479b93cc879117dc906ab394b22e9a1`.
- Expected stock boot descriptor digest: `ac9f7fe0f1ff49ec2646c81b5ce19e035cda9ab5d09fe2f5b5afc43052b9f634`.
- Candidate digest does not match the stock descriptor.

**Conclusion:** the new candidate is structurally consistent and fits the descriptor's declared image-size range, but it is not Samsung-authenticated. This audit does not establish whether the exact unlocked BEYE4 bootloader will accept it.

## 4. Firmware archive and root AVB target checks

`Download.7z` SHA-256: `e7faa0898e3c7612a2fc4c9323d5cd56d81f39b80927cd3d2440a93c29f87399`.

The contained BL, CP, CSC, and HOME_CSC TAR.MD5 archives were parsed. Each appended TAR.MD5 checksum was independently recomputed and matched:

| Archive | TAR.MD5 result |
|---|---|
| BL T225XXSBEYE4 | PASS |
| CP T225XXSBEYE4 | PASS |
| CSC OXM T225OXMBEYE4 | PASS |
| HOME_CSC OXM T225OXMBEYE4 | PASS |

Fresh salted SHA-256 checks against every root vbmeta hash descriptor passed:

| Descriptor | Matched source |
|---|---|
| `boot` | extracted stock `boot.img` |
| `bootloader` | first 256,000 bytes of decompressed BL `preloader.img` |
| `lk` | first 1,784,656 bytes of decompressed BL `lk-verified.img` |
| `recovery` | extracted stock `recovery.img` |
| `tee1` | first 781,536 bytes of decompressed AP `tee-verified.img` |

The AP-derived `Ap.7z` subset (50,304,346 bytes; SHA-256 `54311facc2e30f6dc08414d507e9cb73bc12f011b750f4ac0fcdbc9360d791d8`) contains eleven extracted images, all decompressed. Their boot, DTBO, recovery, vbmeta, and vbmeta_system hashes match the previously pinned BEYE4 inputs.

### PRISM / OPTICS provenance

The `prism.img.lz4` and `optics.img.lz4` members in CSC and HOME_CSC are byte-identical to their counterparts in the other archive. After LZ4 decompression and Android sparse-to-raw conversion, the raw hashes match the exact inputs already verified in `docs/PRISM_OPTICS_FEC_VERIFICATION.md`:

- PRISM raw SHA-256: `ae4846183be4aa9550e1e2150d5891729394e301e6f489d59e4602e59ac66843`.
- OPTICS raw SHA-256: `dd72607968e947875438b600eec12dcc48d117d9884199c419fc840de6db6545`.

The existing AOSP-compatible FEC audit for those exact hashes reports full reconstructed hashtree matches and signed-root matches for both images. This supersedes the older statements in this audit history that FEC was not yet decoded.

## 5. Remaining hard blockers

1. **Full AP archive and `super.img` are still missing.** `Ap.7z` is an eleven-image subset, not the complete AP TAR.MD5. The logical-partition hashtrees for `odm`, `product`, `system`, `system_ext`, and `vendor` cannot be checked against actual `super.img` contents.
2. **Exact BEYE4 unlocked-bootloader acceptance remains unverified.** Orange/unlocked state alone is not proof that this modified boot candidate will be accepted.
3. **Recovery/restore path has not been tested.** TWRP was reported in prior project history, but no verified end-to-end restoration test is recorded.
4. **No device runtime test exists.** Boot, storage, display, touch, charging, thermal, suspend/resume, radio, and KernelSU Manager interaction remain untested.
5. **Compiler-warning review remains open.** Existing MediaTek/GPU warnings need a complete comparison against the same clean-stock baseline.

## Final decision

**HOLD — DO NOT FLASH.**

Run #263's kernel and the ten supplied stock modules now have strong static ABI evidence. The latest candidate is structurally repacked and fits the stock descriptor's image-size boundary, and all currently available root hash targets plus PRISM/OPTICS FEC evidence pass. However, the candidate is not authenticated by the stock AVB descriptor, the full AP/`super.img` evidence is absent, exact bootloader acceptance is unknown, and no recovery/runtime test has been performed.

No flashable Odin package has been created or approved.


## 6. Samsung source-tree provenance audit — run #14

A separate source-only GitHub Actions audit completed successfully: [run #14](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46826242873), commit `13125eaa1388078c80b9b347423a5f43e7313fc5`. Artifact: `t225-beye4-source-tree-audit`, ID `15578112600`, SHA-256 `ed8575691ea1bc0b8535dff937cd71b4621b69cdc41ae993f89579cf4907102f`.

The workflow verified the pinned Samsung OSRC base archive SHA-256 `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806` and T225 BEYE4 delta archive SHA-256 `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`, assembled the T220 base plus T225 delta, and confirmed the expected LTE target files including `gta7lite_defconfig` and `mt8768t_gta7lite_eur_open_00.dts` are present. These are mirror integrity pins, not Samsung-authenticated signatures. The audit is provenance/structure only; it performs no kernel build or device operation.

**Build-script caution:** the upstream Samsung `build_kernel.sh` shown in the source archive invokes `gta7litewifi_defconfig`, while the T225 LTE build instructions specify `gta7lite_defconfig`. The run #263 workflow does not use that script's Wi-Fi defconfig; it starts from the captured T225 BEYE4 running-kernel `.config`, enables only the two KernelSU options, and validates the expected LTE DTB. Do not substitute the upstream helper script for the controlled LTE workflow.

The source-only audit artifact was independently downloaded and inspected. Its manifest explicitly states that no KernelSU changes, kernel build, package, signing, publishing, or device operation was performed.


### Additional supplied archive inventory recheck

The mounted inputs also include `cfg.7z` (34,375,703 bytes) in addition to `Ap.7z` (50,304,346 bytes). Both were independently enumerated with libarchive. They contain the same eleven filenames — `boot.img.lz4`, `dtbo.img.lz4`, `gz-verified.img.lz4`, `recovery.img.lz4`, `scp-verified.img.lz4`, `spmfw-verified.img.lz4`, `sspm-verified.img.lz4`, `tee-verified.img.lz4`, `tzar.img.lz4`, `vbmeta.img.lz4`, and `vbmeta_system.img.lz4` — and every corresponding member is byte-identical between the two archives. Neither contains `super.img` or `super.img.lz4`. The four TAR.MD5 members in `Download.7z` are BL, CP, CSC, and HOME_CSC; no AP TAR.MD5 is present. This confirms the current blocker is a missing AP/super payload in the supplied archive set, not an unexamined file inside either AP-derived subset.


## 7. Superseding correction — full AP and super files were previously supplied (2026-12-02)

This section supersedes the statements above that the user had not supplied the full AP or any super files. Those statements described only the subset currently mounted in this audit workspace and were too broad.

Prior conversation records confirm that the user supplied the full Samsung AP TAR.MD5 for this exact build:

- Filename: `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`
- Reported size: approximately 4.13 GB (a later conversation described it as approximately 6 GB; exact byte size should be taken from the archive itself).
- Recorded SHA-256: `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`.

The user also previously stated that a separate `download.zip` contained the AP material and all files extracted from `super`. That archive's exact member inventory and hashes are not currently present in the mounted workspace, and its prior contents have not yet been independently re-opened in this session.

The current mounted `Ap.7z` and `cfg.7z` are only the same eleven-image AP subset; they must not be mistaken for the full AP TAR.MD5. The current `Download.7z` contains BL, CP, CSC, and HOME_CSC, not the AP. This limited mounted set does not negate the previously supplied full AP and `download.zip`.

**Correct status:** full AP supply is historically confirmed by the prior conversation and its SHA-256 record. The AP archive's full member inventory and the contents/hashes of the extracted logical partitions still require direct byte-level revalidation. The five logical partition hashtrees (`odm`, `product`, `system`, `system_ext`, `vendor`) are not marked PASS until their exact image bytes are re-opened and compared to the signed AVB descriptors.

No re-upload is requested. Continue from the existing supplied archive records and recover/materialize those prior attachments where available.
