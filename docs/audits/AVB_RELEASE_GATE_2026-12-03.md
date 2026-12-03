# SM-T225 BEYE4 AVB release gate — 2026-12-03

## Decision

**HOLD — no flashable or authenticated KernelSU boot image is approved.**

The successful CI build #289 proves compilation and static kernel checks only. It does not prove that the Samsung bootloader will accept a modified boot image.

Run #289:
- https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47130050870
- Artifact ID: 15737832507
- Artifact manifest explicitly says: compile-only; no boot image or flashable package created; no device operation performed.

## Facts already verified

The earlier firmware audit recorded that the five root hash descriptors in the supplied stock vbmeta matched the corresponding supplied stock inputs:
- boot
- bootloader
- lk
- recovery
- tee1

That is a verification of the **stock** firmware inputs. It does not authenticate a modified KernelSU boot image.

The prior stock boot-v2 reconstruction preserved the stock ramdisk, base-DTB container, and trailer byte-for-byte, and passed structural/read-back checks. Its candidate SHA-256 was:
`3b380f85ad9e48b0f12eb0ea0b3e709d23e4ad5b07c9489a00d48f8f360fdc89`.

However, its salted digest did not equal the digest in the stock AVB boot descriptor. It was unsigned and not an approved image.

## Two independent blockers

### 1. AVB authentication

AVB hash descriptors bind covered image bytes to digest values recorded in signed vbmeta metadata. Changing the kernel changes the covered boot-image bytes and therefore invalidates the stock digest.

The stock Samsung signing key is not available in this project. Recomputing a digest is not a signature, and editing a vbmeta descriptor cannot recreate Samsung's signature. No procedure in this project will claim or simulate an OEM-authenticated image.

AOSP's generic AVB design distinguishes LOCKED and UNLOCKED states: in the generic UNLOCKED flow, the bootloader is not required to verify the OS signing key and must warn that verification is not occurring. That is an **unverified boot path**, not a repaired/authenticated AVB chain. A same-model community project published on 2026-08-28 describes an Android 14 GSI/TWRP setup for SM-T225 and includes a `vbmeta_disabled.tar` asset; this is a useful precedent for an unlocked, verification-disabled custom environment, not evidence of a custom-key verified chain or acceptance of our exact T225XXSBEYE4 KernelSU image. See https://github.com/Sistema2D/SM-T225 and https://github.com/Sistema2D/SM-T225/releases/tag/v1.0.0.

If the goal is to retain verification while using a custom OS in a LOCKED state, a separate user-controlled trust chain would require device-specific evidence that this exact bootloader supports enrolling and validating a custom AVB public key. No such acceptance evidence is currently recorded.

### 2. Boot descriptor coverage / image layout

The latest controlled same-LLD comparison from build #289 records:
- KernelSU Image.gz: 15,869,505 bytes
- stock-config control Image.gz: 15,810,118 bytes
- delta: +59,387 bytes
- stock ramdisk: 1,480,439 bytes
- stock base-DTB container: 407,377 bytes
- boot page size: 2,048 bytes
- stock AVB boot descriptor coverage: 17,734,160 bytes

Using the previously verified stock boot-v2 layout and the latest #289 Image.gz, the KernelSU candidate's kernel+ramdisk+DTB data ends at byte 17,760,256. This is exactly 26,096 bytes beyond the stock descriptor's 17,734,160-byte hash coverage.

**Capacity reconciliation from the already supplied `cfg.7z`:** the audited stock BEYE4 `boot.img` is 33,554,432 bytes (32 MiB). The candidate's page-aligned data end at 17,760,256 bytes is 15,794,176 bytes below that stock payload length. The exact PIT entry has not been freshly parsed, so 32 MiB is treated as a strong minimum-capacity bound implied by the firmware payload, not a newly verified exact PIT size. The 26,096-byte difference is only the descriptor hash-coverage boundary; it is not evidence of a physical partition overflow. The digest mismatch inside the covered range remains the independent blocker in a LOCKED verification flow.

Reducing the image to fit inside the descriptor range would avoid leaving a tail outside that hash descriptor, but it would **not** make the changed bytes match Samsung's signed digest or authenticate the image.

## Safe engineering disposition

1. Preserve the stock vbmeta and stock firmware evidence as immutable baselines.
2. Keep the current CI output labelled compile-only.
3. Treat the 26,091-byte figure as a hash-coverage gap, not a proven physical partition overflow or a proven boot rejection condition.
4. Do not edit AVB flags, remove verification, or label a custom vbmeta as Samsung-signed.
5. Do not package a candidate as flashable while the trust-chain acceptance and complete partition inventory are unknown.
6. If an independently supported custom-key trust path is ever documented for this exact bootloader, review it as a separate project with read-only evidence first. Do not infer it from the unlocked state.
7. Re-run a complete AVB audit against the exact boot, vbmeta, and logical-partition images before making any release claim.

## Firmware evidence boundary

Prior reports verify selected stock inputs and the five root descriptors listed above. They do not establish that all logical partitions in the full firmware set are currently present and revalidated in this workspace. The earlier mounted `Ap.7z` inventory was an 11-image subset and did not contain `super.img` or the logical `system`, `vendor`, `product`, `odm`, and `system_ext` images. Earlier user statements about a separate full AP archive and extracted-super files are retained as provenance, but those bytes are not mounted for a fresh hash/hashtree verification in this run.

## References

- Android Verified Boot design and descriptor model: https://source.android.com/docs/security/features/verifiedboot
- AOSP avbtool / AVB format: https://android.googlesource.com/platform/external/avb/+/master/README.md
- Project size analysis and build #289 evidence: ../build-reports/IMAGE_SIZE_ANALYSIS_2026-12-02.md

**Final status: compile PASS; stock AVB authentication for modified boot FAIL; custom trust path UNPROVEN; flash readiness NO.**

## Follow-up research — custom-key support and unlocked-state semantics

Research checked on 2026-12-03:

- AOSP AVB's generic bootflow says that, in the UNLOCKED state, the bootloader is not required to verify the OS signing key or enforce rollback-index checks. AOSP also requires an explicit warning that verification is not occurring. This describes the generic AVB contract; it does not prove that Samsung's proprietary boot chain on T225XXSBEYE4 follows that exact behavior for every covered partition.
- AOSP documents the `avb_custom_key` enrollment interface as a **Pixel 2 and later device-specific example**. It is not a universal AVB partition or a generic MediaTek feature. No T225XXSBEYE4 evidence has been found showing a corresponding custom-key partition, supported enrollment interface, or locked-state acceptance of a user key.
- The `avbroot` project explicitly requires modern A/B OTA support and a bootloader that accepts a custom public key, normally through `fastboot flash avb_custom_key`. This project does not establish those prerequisites for SM-T225. Its tooling is therefore not a validated route for this tablet.
- A community guide for SM-T227U describes a different carrier variant and firmware path. It is not evidence for the user's SM-T225 LTE / T225XXSBEYE4 bootloader and is not adopted as a procedure.

### What can and cannot be concluded

1. AOSP specifies generic UNLOCKED behavior, and the same-model community GSI project provides a practical third-party precedent for a verification-disabled SM-T225 setup. Neither demonstrates acceptance of our exact KernelSU image on T225XXSBEYE4.
2. A custom-key, locked-state verified boot path is **not demonstrated** for this model/build. Do not assume Pixel's `avb_custom_key` behavior transfers to Samsung.
3. No AVB flags, vbmeta images, rollback metadata, or bootloader settings were changed.
4. The remaining safe next step is read-only collection of the tablet's actual boot-state properties and partition metadata when the device is available, then compare them with the stock firmware's verified AVB descriptors. This is evidence collection only, not a flash test.

References:
- AOSP AVB recommended bootflow and unlocked-state semantics: https://android.googlesource.com/platform/external/avb/+/android17-release/README.md
- AOSP AVB device-specific custom-key example (Pixel 2 and later): https://android.googlesource.com/platform/external/avb/+/e1d19cd97c2b619f94f2f4f3404ac82e2c0297bd/
- avbroot prerequisites (modern A/B and custom-key-capable bootloader): https://github.com/chenxiaolong/avbroot

**Follow-up status: no supported custom-key enrollment path established for SM-T225; no AVB or device state changed.**


## Follow-up correction — descriptor coverage is not partition capacity

The earlier wording that described the ~26,091-byte overrun as a size blocker was too strong. The figure is the amount by which the candidate's page-aligned kernel+ramdisk+DTB data extends beyond the stock boot hash descriptor's recorded `image_size`. That is a **hash coverage boundary**, not a measurement of the physical boot partition's capacity.

A descriptor does not automatically impose a physical maximum equal to its `image_size`; bytes beyond that range are simply not covered by that descriptor. Whether a bootloader accepts the full image depends on partition bounds, boot image parsing, and its verification policy. The stock digest mismatch remains a separate and decisive issue for a LOCKED verification path.

Consequently, do not remove KernelSU features merely to save 26 KB. The stock 32-MiB boot-image payload leaves substantial room for the current candidate. Exact partition metadata and the tablet's current boot-state properties can still be collected read-only, but the AVB authentication and exact-image acceptance questions remain distinct. No kernel options were changed as part of this correction.


## Read-only device evidence collector

Added `tools/t225-readonly-boot-evidence.sh` for the next evidence pass on the tablet.

The script only reads:
- a small allowlist of boot-related Android properties via `getprop`;
- the names and symlink targets of selected entries in `/dev/block/by-name`;
- corresponding sysfs partition sector counts in `/sys/class/block/*/size`.

It does not read partition contents, write block devices, alter AVB properties, invoke Odin/Heimdall/fastboot, reboot, or change device settings. It is designed to be run as an ordinary shell user; inaccessible properties or sysfs entries are reported as unavailable rather than bypassed.

When the tablet is available, run it from a shell with:

```sh
sh tools/t225-readonly-boot-evidence.sh
```

The output will help establish whether the actual boot/vbmeta partitions have enough capacity and what boot-state properties are exposed on this exact device. It still cannot prove Samsung bootloader acceptance of a modified image; that remains a separate unresolved trust-policy question. No device action has been performed by adding this script.


## Capacity reconciliation using the previously supplied cfg.7z baseline

The earlier project report `docs/build-reports/SM-T225-offline-validation-matrix.md` records the stock BEYE4 boot-image audit from the user's `cfg.7z` upload:

- Stock `boot.img` raw payload length: **33,554,432 bytes (32 MiB)**.
- Header v2, page size 2,048 bytes.
- Stock ramdisk: 1,480,439 bytes.
- Embedded base-DTB table: 407,377 bytes.
- Primary vbmeta's `boot` descriptor covers 17,734,160 bytes.
- The supplied `vbmeta.img` is 7,424 bytes as a firmware image file; that is not its physical partition capacity.

Using the latest #289 KernelSU kernel payload (15,869,505 bytes), unchanged stock ramdisk and base-DTB table, and Android boot-v2 page alignment:

- The kernel+ramdisk+base-DTB data reaches byte **17,760,256**.
- This is **26,096 bytes** beyond the stock descriptor's 17,734,160-byte hash coverage.
- It is still **15,794,176 bytes below** the 33,554,432-byte stock boot-image payload length.

### Corrected physical-capacity interpretation

The exact physical `boot` PIT entry has not been re-parsed in the current evidence set. However, the supplied stock firmware's 32-MiB `boot.img` is the payload intended for the device's boot partition, so it establishes a strong lower bound of at least 32 MiB for a partition that accepts that unmodified stock payload. The current KernelSU payload layout is materially smaller than that lower bound. Therefore, the earlier 26-KiB descriptor overrun is **not evidence of a physical boot-partition overflow** and is not a reason to remove KernelSU features.

The remaining independent issue is AVB authentication: the modified kernel changes bytes covered by the stock signed boot descriptor, so the existing OEM descriptor digest no longer matches. The 32-MiB size reconciliation does not repair that digest and does not prove that Samsung's unlocked bootloader accepts the modified image.

The exact physical capacity of the `vbmeta` partition is still not established by the 7,424-byte `vbmeta.img` file length. Since the release path does not require editing or replacing stock vbmeta, that unknown is not a reason to alter vbmeta. Preserve the stock image and do not manufacture a claimed Samsung signature.

**Updated disposition:** boot-image capacity is no longer treated as a blocker based on the 26-KiB hash-coverage difference; stock AVB digest mismatch and device-specific bootloader acceptance remain unresolved. No device action has been performed.


## Same-model community boot-path evidence — 2026-12-03

A device-specific public reference was found after the earlier statement that no SM-T225 custom-boot precedent was known:

- Repository: https://github.com/Sistema2D/SM-T225
- Release: `v1.0.0`, published 2026-08-28: https://github.com/Sistema2D/SM-T225/releases/tag/v1.0.0
- The README explicitly targets Galaxy Tab A7 Lite LTE `SM-T225 / gta7lite`, Android 14, MT6765, and describes a LineageOS 21 GSI setup using Magisk modules and a TWRP recovery.
- Its release assets include `TWRP_v2.2_gta7lite.tar`, `Magisk-v30.7.apk`, and `vbmeta_disabled.tar`. The README lists the SHA-256 for the disabled-vbmeta package as `5d1a74d12c22018452fde93b15c69712cfd1e49fa051d7e69771f2567557f185`.
- The project warns that unlocking wipes the tablet and permanently trips the Knox fuse.

### What this evidence changes

It is a same-model community precedent for a custom recovery / GSI environment on SM-T225. It makes the generic claim that the model has no custom-boot ecosystem too strong; that claim is withdrawn.

It does **not** establish that the user's exact T225XXSBEYE4 bootloader accepts this project's KernelSU image, nor that the third-party release was tested on the same firmware revision or bootloader state. Its inclusion of a `vbmeta_disabled.tar` is important: the described path uses disabled verification rather than a Samsung-signed modified boot chain or a demonstrated user-enrolled AVB key. It is not evidence that verified boot has been repaired.

### Updated risk classification

1. **Stock 32-MiB boot-image capacity:** the #289 candidate data fits comfortably within the stock payload lower bound, as calculated above.
2. **Unlocked / verification-disabled custom environment:** a public same-model precedent exists, but the third-party artifacts are not adopted or recommended by this project and are not an acceptance test for our kernel.
3. **Cryptographically verified custom boot:** still unproven. No Samsung signing key or device-confirmed user-key enrollment path is available.
4. **Our KernelSU image:** compile/static checks pass; no complete candidate has been authenticated or boot-tested on the target.

The project will keep the release gate **HOLD**. This research updates the evidence classification only; no third-party package was downloaded, no vbmeta was altered, and no device operation occurred.


## Correction — the exact PIT file is already in the supplied Download.7z

The earlier stock archive inventory `docs/build-reports/run-46710910687-stock-vendor-archive-inventory.md` lists `GTA7LITE_EUR_OPEN.pit` inside the CSC TAR.MD5 member of the user's previously supplied `Download.7z`. The PIT is therefore not missing and must not be requested again.

A read-only parser has been added at `tools/samsung-pit-audit.py`. It can parse a raw PIT or inspect `Download.7z` and extract the PIT from the CSC TAR.MD5 using 7z. Dedicated CI run #5 passed parser syntax and synthetic V1/V2 table tests:
https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47143449528

**The actual user PIT has not yet been parsed.** The current evidence records its presence in the uploaded archive, but not the BOOT/VBMETA entries. Thus the exact PIT capacities remain pending a parse of that exact binary. The 32-MiB stock boot.img payload already provides the independent lower-bound reasoning recorded above; it should not be confused with the exact PIT entry size.

No PIT was flashed, no device was connected, and no partition or bootloader state was changed.


## Latest compile validation — build #298 (2026-12-03)

Build #298 supersedes #289 as the latest successful compile/static-validation run:
- Run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47138496179
- Run ID: `47138496179`; conclusion: success.
- Commit: `1753275ede85f48eb23198503b1e61fe2156daa2`.
- Artifact ID: `15745864108`; artifact size: 35,262,067 bytes.
- Artifact name: `t225-beye4-kernelsu-compile-only`.
- Artifact manifest explicitly states compile-only; no boot image or flashable package was created; no device operation occurred.

Build #298 evidence:
- KernelSU `Image.gz`: 15,867,906 bytes; SHA-256 `09a956bd43f33ad8368520254b1319fe05952cc5238ffd9d00a2a9effba471a7`.
- Decompressed ARM64 Image: 32,649,232 bytes; gzip integrity, ARM64 magic, and exact stock kernel release all PASS.
- Same-LLD stock-config control: 15,809,932 bytes; compressed KernelSU delta: +57,974 bytes; decompressed delta: +196,608 bytes.
- LLD 11.0.1 selected for the final link.
- Stock and KernelSU configs differ in exactly six KernelSU-related options; zero unexpected non-KSU config differences.
- Stock and KernelSU `Module.symvers` are ABI-identical: 12,601 exports, no missing symbols, no CRC mismatches.
- `module_layout` symbol-type files are byte-identical.
- Nine archived ARM64 modules pass static architecture and vermagic checks; no runtime module loading is claimed.
- DTBO overlay audit passes (61 root fragments, 9 nested local-fixup fragment records).
- Three known duplicate-export warnings remain: `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`.

The build also includes the reviewed MediaTek clock-table lifetime correction: seven clock descriptor arrays previously marked init-only are retained as resident data because their platform-driver probe paths consume them after init memory may be freed. This is a source-lifetime correction, not a runtime test.

The #298 kernel payload still fits well within the previously verified 32-MiB stock boot-image payload lower bound. With the unchanged stock ramdisk and base-DTB container, page-aligned kernel+ramdisk+DTB end remains 17,760,256 bytes. This does not change the AVB conclusion: the modified bytes covered by the stock signed boot descriptor do not match Samsung's digest, and no Samsung-specific unlocked acceptance or custom-key trust path has been demonstrated.

**Updated release status: build/ABI/static preflight PASS at #298; AVB authentication for a modified boot image FAIL against stock metadata; device boot acceptance UNPROVEN; flash readiness NO.**


## PIT parser interpretation safeguard — Heimdall source review (2026-12-03)

The parser's synthetic V1/V2 tests validate record decoding and arithmetic, but they do not prove which capacity convention this Samsung Loke/bootloader revision uses.

Heimdall's own `libpit.h` describes `blockSizeOrOffset` as a field that different Loke versions on different devices interpret differently. The source also labels the older `fileOffset` and `fileSize` fields obsolete. Consequently:
- Do not infer a definitive physical capacity from the raw `blockSizeOrOffset` field based only on whether values are shared or differ.
- For a V1-style table, `blockSizeOrOffset × blockCount` is a candidate capacity only after confirming the common block-size interpretation.
- For a V2-style table, `blockCount × 512` remains an explicit sector-unit hypothesis until independently reconciled against the stock firmware payloads and known partition metadata.
- Preserve the raw fields, partition IDs, and filenames in the evidence report. Cross-check the BOOT record against the already verified 32-MiB stock boot.img payload and the RECOVERY record against the previously recorded 75,776 × 512-byte recovery entry before accepting the derived unit convention.
- PIT records describe the partition map; they do not establish AVB validity or bootloader acceptance.

Source reviewed: https://github.com/Benjamin-Dobell/Heimdall/blob/master/libpit/source/libpit.h (field comment: different Loke versions interpret this value differently) and https://github.com/Benjamin-Dobell/Heimdall/blob/master/libpit/source/libpit.cpp (28-byte header and 132-byte record unpacking).

The original user Library archive `Download.7z` (350,847,597 bytes) and `Ap.7z` (50,304,346 bytes) have now been re-materialized into the working-file area under `/mnt/data/t225-original-archives/`. The PIT member is therefore accessible again without another upload. The actual PIT decode and checksum verification are still pending; no BOOT/VBMETA values are asserted by this note.
