# Build 157 stock boot / DTBO / AVB audit

Date: 2026-11-30
Target: Samsung Galaxy Tab A7 Lite LTE, SM-T225, Android 14, T225XXSBEYE4, user-reported CSC SKZ.
Kernel artifact: GitHub Actions run 46390338704, commit b2491c97b0125d97aff5e1cf6de553334417e694.
This report records structural analysis only. It is not approval to flash or boot the candidate.

## Inputs and provenance

The stock images were read from the user's Library files and materialized for local byte-level inspection.

| Input | Size | SHA-256 |
|---|---:|---|
| stock boot.img | 33,554,432 | cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6 |
| stock dtbo.img | 41,632 | e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db |
| stock vbmeta.img | 7,424 | dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852 |
| build #157 Image.gz | 15,891,565 | 69537ecb956a26af706b273fb19d6dda24e877cc0f944f82b4174a0d18649ead |
| build #157 overlay DTBO | 37,357 | 6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31 |

The stock boot image is Android boot header v2, page size 2048, header size 1660. Its original Android boot ID matches the stock kernel, ramdisk and base-DTB components. The stock ramdisk is 1,480,439 bytes and the base-DTB container is 407,377 bytes.

## DTB / DTBO

The stock boot image contains a base-DTB container with exactly one FDT entry. The stock dtbo.img contains exactly one overlay entry. The build #157 overlay is byte-for-byte identical to that stock DTBO entry (SHA-256 6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31).

This proves the built overlay matches the supplied stock DTBO image. It does not independently prove every board identity / CSC property or device runtime compatibility.

## Boot image structural candidate

The analysis-only repacker produced:

- Candidate size: 33,554,432 bytes.
- Candidate SHA-256: 93aaae1c0f6327d1a2ba1f41dde68f950170004352a4179e327dc006a881f9ca.
- Ramdisk preserved byte-for-byte.
- Base-DTB container preserved byte-for-byte.
- Android boot ID recomputed and read-back checked.
- Stock AVB footer and embedded vbmeta removed; candidate is unsigned and explicitly marked analysis-only.

All structural checks in the repacker passed. This is not sufficient for boot-chain acceptance.

## Critical AVB finding

The supplied stock vbmeta.img has an AVB 1.0 header. Its hash descriptor for partition boot specifies:

- Hash algorithm: SHA-256.
- Image size: 17,734,160 bytes.
- Salt: af219c233d08ad0695297251690eaaf5e7811366c0b67ac5fe64fe1f6ffe9acb.
- Expected digest: ac9f7fe0f1ff49ec2646c81b5ce19e035cda9ab5d09fe2f5b5afc43052b9f634.

The expected digest independently matches SHA-256(salt || stock_boot[0:image_size]). The same calculation over the candidate's corresponding prefix produces 21eda6b0ab6f8d62aeeef065266d379a68b50beee1a510e131d97ccd2184bbc7, which does not match the stock descriptor.

There is also a separate capacity/layout issue: the candidate payload including preserved trailing bytes ends at offset 17,783,312, which is 49,152 bytes beyond the stock AVB descriptor's 17,734,160-byte image coverage. Thus the current kernel is not only hash-incompatible with the stock descriptor; its current component layout extends beyond the byte range authenticated by that descriptor.

The stock kernel gzip payload is 15,842,433 bytes. Build #157 Image.gz is 15,891,565 bytes, 49,132 bytes larger. The current build therefore needs a size investigation before any future signed-image engineering can be evaluated.

## Release gate

HOLD — DO NOT FLASH.

Reasons:
1. The stock vbmeta boot hash descriptor does not authenticate the modified candidate.
2. The candidate has no valid replacement AVB footer / vbmeta signature.
3. No trusted Samsung OEM signing key is available in this project.
4. Exact BEYE4 bootloader acceptance policy has not been independently established.
5. The 49,152-byte descriptor-coverage overrun must be resolved and retested.
6. No verified recovery path or device runtime test has been completed.

Next engineering tasks:
- Investigate the 49,132-byte compressed-kernel growth without changing stock scheduler, cpufreq, thermal or memory policy.
- Extend automated build evidence to include stock vbmeta boot-descriptor parsing and candidate capacity checks.
- Keep stock boot, DTBO and vbmeta inputs pinned by SHA-256.
- Do not label any artifact flashable until a valid trust-chain path and recovery procedure are independently established.
