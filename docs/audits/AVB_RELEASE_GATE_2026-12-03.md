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

AOSP's generic AVB design distinguishes LOCKED and UNLOCKED states: in the generic UNLOCKED flow, the bootloader is not required to verify the OS signing key and must warn that verification is not occurring. That is an **unverified boot path**, not a repaired/authenticated AVB chain. Samsung's proprietary bootloader behavior on this exact SM-T225 build has not been independently demonstrated by the current evidence, so we will not assume that it accepts a particular modified image merely because the unlock state was previously reported.

If the goal is to retain verification while using a custom OS in a LOCKED state, a separate user-controlled trust chain would require device-specific evidence that this exact bootloader supports enrolling and validating a custom AVB public key. No such acceptance evidence is currently recorded.

### 2. Boot descriptor coverage / size

The latest controlled same-LLD comparison from build #289 records:
- KernelSU Image.gz: 15,869,505 bytes
- stock-config control Image.gz: 15,810,118 bytes
- delta: +59,387 bytes
- stock ramdisk: 1,480,439 bytes
- stock base-DTB container: 407,377 bytes
- boot page size: 2,048 bytes
- stock AVB boot descriptor coverage: 17,734,160 bytes

Using the previously verified stock boot-v2 layout, the KernelSU candidate exceeds the stock descriptor coverage by approximately 26,091 bytes after page alignment.

Reducing the image enough to fit inside the covered range would address only this layout/size constraint. It would **not** make the modified bytes match the stock signed digest.

## Safe engineering disposition

1. Preserve the stock vbmeta and stock firmware evidence as immutable baselines.
2. Keep the current CI output labelled compile-only.
3. Do not edit AVB flags, remove verification, or label a custom vbmeta as Samsung-signed.
4. Do not package a candidate as flashable while the trust-chain acceptance and complete partition inventory are unknown.
5. If an independently supported custom-key trust path is ever documented for this exact bootloader, review it as a separate project with read-only evidence first. Do not infer it from the unlocked state.
6. Re-run a complete AVB audit against the exact boot, vbmeta, and logical-partition images before making any release claim.

## Firmware evidence boundary

Prior reports verify selected stock inputs and the five root descriptors listed above. They do not establish that all logical partitions in the full firmware set are currently present and revalidated in this workspace. The earlier mounted `Ap.7z` inventory was an 11-image subset and did not contain `super.img` or the logical `system`, `vendor`, `product`, `odm`, and `system_ext` images. Earlier user statements about a separate full AP archive and extracted-super files are retained as provenance, but those bytes are not mounted for a fresh hash/hashtree verification in this run.

## References

- Android Verified Boot design and descriptor model: https://source.android.com/docs/security/features/verifiedboot
- AOSP avbtool / AVB format: https://android.googlesource.com/platform/external/avb/+/master/README.md
- Project size analysis and build #289 evidence: ../build-reports/IMAGE_SIZE_ANALYSIS_2026-12-02.md

**Final status: compile PASS; stock AVB authentication for modified boot FAIL; custom trust path UNPROVEN; flash readiness NO.**
