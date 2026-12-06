# C12 — SM-T225 AVB follow-up: super partitions and chained images

Date: 2026-12-06
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4
Branch: `work/t225-beye4-lld-validation`
Scope: read-only offline AVB verification using user-supplied stock images and sparse archives. No device writes, image modification, verification bypass, or boot attempt.

## Executive result

**HOLD — stock metadata signatures and five logical-partition hashtrees verify, but the complete chained-image integrity and device boot acceptance remain unproven.**

This follow-up supersedes the C11 statement that the supplied archives did not include super/logical-partition images: the user subsequently supplied `super.img`, extracted logical images, `vbmeta.img`, `vbmeta_system.img`, `prism.img`, and `optics.img`. The new results materially improve the evidence, but do not clear the release gate.

## Verified results

### Root and system vbmeta

- `vbmeta.img`: AVB 1.0; embedded-key SHA256_RSA4096 vbmeta structure signature verifies successfully with official Android `avbtool 1.4.0`.
- `vbmeta_system.img`: AVB 1.0; embedded-key SHA256_RSA4096 vbmeta structure signature verifies successfully.
- Root `vbmeta.img` contains chain partition descriptors for `prism` (rollback index location 1) and `optics` (location 2). Both descriptors report the same public-key SHA-1 fingerprint: `052e62fb1f01fab89b226b38cd8960296a1f5ea6`.
- The root `verify_image` run stops at the `prism` chain descriptor because the expected chain-partition arguments were not supplied in that invocation. A subsequent `--follow_chain_partitions` run verifies the root structure and prism's embedded vbmeta signature, then fails the prism hashtree check. This is not a root signature failure.
- Direct verification of `prism.img` and `optics.img` verifies each image's embedded SHA256_RSA4096 vbmeta structure signature. Their hashtree checks do not pass against the reconstructed sparse images.

Embedded-key signature verification establishes internal cryptographic consistency with the key embedded in each image; it does not independently authenticate that key as a Samsung-trusted root.

### Logical partitions under vbmeta_system

Using the actual extracted images and official `avbtool verify_image --image vbmeta_system.img`, all five SHA-256 hashtree descriptors passed:

| Partition | Descriptor image size (bytes) | Result |
|---|---:|---|
| odm | 4,194,304 | PASS |
| product | 1,356,644,352 | PASS |
| system | 3,534,381,056 | PASS |
| system_ext | 269,991,936 | PASS |
| vendor | 626,642,944 | PASS |

All five descriptors use dm-verity version 1, 4096-byte data and hash blocks, SHA-256, FEC with 2 roots, and flags 0. The descriptor image sizes also match the corresponding ext4 block counts multiplied by 4096.

This is a full successful avbtool hashtree verification for these five supplied logical images, not merely a comparison of whole-tree SHA-256 values.

### Sparse chain images: prism and optics

Both images are Android sparse images. They were converted with `simg2img` and then checked chunk-by-chunk against the original sparse inputs.

- Every RAW chunk in `prism` matched byte-for-byte in the converted raw image.
- Every RAW chunk in `optics` matched byte-for-byte in the converted raw image.
- The AVB hashtree/FEC byte ranges are present in RAW chunks in both sparse files.
- However, both sparse images contain DONT_CARE chunks within the AVB descriptor's original data-image range:
  - `prism`: four DONT_CARE chunks, including a large omitted extent.
  - `optics`: three DONT_CARE chunks, including an extent covering most of its original data range.

The reconstructed raw files therefore contain zero-filled substitutes for omitted extents. The sparse archive does not provide the original bytes for those extents. Since they overlap the data range covered by the AVB hashtree, the reconstructed image is not a complete source from which to establish the original hashtree result.

**Interpretation:** RAW chunk equality rules out a conversion mismatch in the stored RAW chunks. It does not recover omitted DONT_CARE data or prove that the original complete partition hashtree is valid or invalid. The hashtree mismatch on reconstructed `prism` and `optics` is therefore inconclusive for the original on-device contents.

## Source and artifact identifiers

- `super.img` SHA-256: `67e60c1bf2ed54cadf58593e6e4bf3d8048b091268ad5013c5605da6e9870c4c`; size 5,850,821,896 bytes; Android Sparse Image v1.0.
- Extracted logical images were supplied from this super image and separately copied to the AVB verification workspace.
- `vbmeta.img` SHA-256: `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852`; size 7,424 bytes.
- `vbmeta_system.img` SHA-256: `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b`; size 3,648 bytes.
- Sparse `prism.img` SHA-256: `8a58133f6759cfee5c7db20a3626392f00d18021a76fb58936abcbfa7fc07835`.
- Sparse `optics.img` SHA-256: `dd4f6ad7067d46a956cdfdceaa8f87540d3f75fc3778658627931487b518b0f8`.
- Converted raw `prism` SHA-256: `ae4846183be4aa9550e1e2150d5891729394e301e6f489d59e4602e59ac66843`.
- Converted raw `optics` SHA-256: `dd72607968e947875438b600eec12dcc48d117d9884199c419fc840de6db6545`.
- Tool: official Android Verified Boot `avbtool 1.4.0`; verification ran locally against the supplied files.

## Updated evidence matrix

| Evidence item | Current status |
|---|---|
| Root vbmeta embedded-key signature | PASS |
| System vbmeta embedded-key signature | PASS |
| odm/product/system/system_ext/vendor hashtrees | PASS, 5/5 |
| prism embedded vbmeta signature | PASS |
| optics embedded vbmeta signature | PASS |
| prism complete original hashtree | INCONCLUSIVE: sparse DONT_CARE data extents |
| optics complete original hashtree | INCONCLUSIVE: sparse DONT_CARE data extents |
| Root-to-chain key fingerprint consistency | Reported matching fingerprints; independent Samsung trust anchor not established |
| Complete Samsung AVB trust chain | NOT ESTABLISHED |
| Modified boot descriptor / signing acceptance | BLOCKED by prior C11 stock-descriptor mismatch and absent proven signing/enrollment route |
| Exact-device bootloader acceptance | UNKNOWN |
| Recovery and runtime behavior | NOT TESTED |

## Corrections to C11

C11's statement that the supplied archive set did not include `super.img` or extracted logical partition images is superseded by the later user-supplied material documented here. The five logical images are now verified against `vbmeta_system.img` and pass.

C11's statement that system/vendor hashtree descriptors were not verified is likewise superseded for the five partitions listed above.

The absence of a separately supplied `vbmeta_vendor.img` remains a fact about the supplied AP subset only; it is not evidence that the firmware is incomplete or that such a partition can be ignored.

The C11 findings about the stock boot descriptor mismatch, missing authenticated Samsung trust anchor, unknown bootloader acceptance policy, and untested recovery/runtime remain in force.

## Remaining blockers and next safe work

1. Obtain a complete, unmodified source for the original `prism` and `optics` partition data, or authoritative full partition dumps, before attempting to interpret their hashtree mismatches. Do not synthesize DONT_CARE contents or treat zero-filled reconstruction as original data.
2. Keep the prior modified-boot descriptor mismatch as a blocking finding unless new exact, reproducible evidence supersedes it.
3. Do not infer Samsung trust from self-signature verification or matching key fingerprints alone.
4. Do not create a flashable package, disable/bypass AVB, or attempt a boot test as part of this audit.

**Final status: ROOT/SYSTEM VBMETA SIGNATURES VERIFIED; FIVE LOGICAL HASHTREES VERIFIED; PRISM/OPTICS SIGNATURES VERIFIED BUT HASHTREES INCONCLUSIVE; MODIFIED-BOOT ACCEPTANCE UNKNOWN; RECOVERY/RUNTIME UNTESTED; HOLD.**
