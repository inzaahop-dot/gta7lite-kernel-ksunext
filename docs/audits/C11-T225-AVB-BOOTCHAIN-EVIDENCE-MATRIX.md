# C11 — SM-T225 AVB / boot-chain evidence matrix

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4  
Branch: `work/t225-beye4-lld-validation`  
Scope: read-only reconciliation of committed PIT, firmware-integrity, and release-gate evidence. No image modification, device access, partition write, or verification bypass.

## Executive result

**HOLD — AVB chain is not sufficiently characterized; no installation or boot-acceptance claim.**

The actual device PIT geometry is established for the three AVB metadata partitions. A later offline audit of the user-supplied `cfg.7z` also verified AVB 1.0 headers and embedded-key SHA256_RSA4096 signatures for stock `vbmeta.img` and `vbmeta_system.img`, and checked selected descriptors against stock images. The primary `vbmeta` contains five root hash descriptors (boot, bootloader, lk, recovery, tee1); the boot and recovery descriptor digests were independently checked against the supplied stock image bytes. However, no `vbmeta_vendor.img` was present in the supplied AP subset, system/vendor hashtree descriptors were not verified, and the embedded public keys were not chained to an independently established Samsung trust root. The modified boot image still fails the stock boot descriptor digest.

## Evidence matrix

| Item | Confirmed evidence | What it does not establish |
|---|---|---|
| PIT source | Exact `GTA7LITE_EUR_OPEN.pit` extracted from the supplied CSC archive; 7,932 bytes, 56 entries; SHA-256 recorded below | AVB signatures or bootloader policy |
| CSC integrity | TAR.MD5 footer digest matched the 212,060,160-byte TAR payload; outer archive and CSC member hashes recorded below | Authentication by Samsung or authenticity of modified images |
| `vbmeta` partition | PIT ID 14; start LBA 256000; 128 sectors; capacity 65,536 bytes | PIT geometry alone does not prove payload contents or bootloader trust policy |
| `boot` partition | PIT ID 38; 65,536 sectors; capacity 33,554,432 bytes; matches audited stock BEYE4 boot image length | Whether a modified candidate is accepted |
| `recovery` partition | PIT ID 39; 75,776 sectors; capacity 38,797,312 bytes; matches audited stock recovery image length | A tested recovery route for a modified candidate |
| `vbmeta_system` partition / payload | PIT ID 40; 128 sectors; capacity 65,536 bytes. Supplied `cfg.7z` contains a 3,648-byte `vbmeta_system.img` with valid AVB 1.0 header and embedded-key SHA256_RSA4096 signature | Its chain to a Samsung-trusted root and complete descriptor relationships are not established |
| `vbmeta_vendor` partition / payload | PIT ID 41; 128 sectors; capacity 65,536 bytes | No `vbmeta_vendor.img` was found in the supplied AP subset; payload/signature/descriptors and any chain relationship remain unavailable |
| Stock `vbmeta.img` payload | Supplied `cfg.7z`: 7,424 bytes; AVB 1.0 header; SHA256_RSA4096 signature verifies against the key embedded in the image | Embedded-key signature verification alone does not establish a Samsung-trusted root; a payload SHA-256 is not recorded in the reviewed matrix |
| Stock boot descriptor / candidate | Stock primary-vbmeta boot descriptor covers 17,734,160 bytes and matches the stock boot image using its salt and SHA-256; stock `boot.img` SHA-256 is `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`; the modified candidate digest does not match | No Samsung signing key or device-confirmed custom-key trust path is established |
| Stock recovery descriptor | Primary-vbmeta recovery descriptor covers 29,616,656 bytes and matches the supplied stock recovery image using its salt and SHA-256 | Does not establish acceptance of a modified recovery image or a usable recovery route |
| Stock DTBO baseline | Supplied `dtbo.img` is 41,632 bytes; SHA-256 `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`; its sole 37,357-byte overlay payload matches the audited build payload | Structural identity does not prove runtime overlay selection/application or AVB trust for modified boot |
| Samsung acceptance | Not established | An unlocked bootloader is not proof of acceptance of this candidate |
| Runtime and recovery | Not tested / not validated | No device boot, KernelSU runtime, or recovery success claim |

## Verified source values

From the exact PIT / CSC audit:

- Outer `Download.7z` SHA-256: `e7faa0898e3c7612a2fc4c9323d5cd56d81f39b80927cd3d2440a93c29f87399` (350,847,597 bytes; re-materialized and re-hashed in this audit)
- `Ap.7z` SHA-256: `54311facc2e30f6dc08414d507e9cb73bc12f011b750f4ac0fcdbc9360d791d8` (50,304,346 bytes; re-materialized and re-hashed)
- `cfg.7z` SHA-256: `c62e97b586366d3eacf7b54540257fbec7c7def8f704e987f6f602bd8a2563e6` (34,375,703 bytes; re-materialized and re-hashed)
- Stock `boot.img` SHA-256: `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` (33,554,432 bytes; extracted from `cfg.7z`).
- Stock `dtbo.img` SHA-256: `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` (41,632 bytes; extracted from `cfg.7z`).
- CSC member SHA-256: `e3e34a64f0865c4b6227bdb216b64a09a49b4f652591f04a00b5b8f23e40fb93`
- CSC TAR.MD5 footer / computed payload MD5: `293c4d9fb6e2c0bd7679bef4e92038a8`
- PIT SHA-256: `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`
- PIT sector unit used in the scoped geometry cross-check: 512 bytes.

The contiguous PIT layout places BOOT immediately before RECOVERY, then VBMETA_SYSTEM, then VBMETA_VENDOR. The geometry report explicitly cautions that the earlier 7,424-byte `vbmeta.img` payload is not the 64 KiB physical partition capacity. The re-materialized archive hashes match the previously recorded `Ap.7z` and `Download.7z` hashes; the `cfg.7z` hash is newly recorded here.

## Missing evidence (not inferred)

The reviewed committed reports do not provide all of the following (this list supersedes the earlier, overly broad wording that implied no stock AVB metadata had been parsed):

1. Exact payload hashes and complete AVB metadata for every metadata partition in the full BEYE4 AP set; `vbmeta_vendor.img` is absent from the supplied AP subset.
2. Verification of system/vendor hashtree descriptors against the matching logical partition images. The supplied archives do not include `super.img` or extracted `system`, `vendor`, `product`, `odm`, and `system_ext` images.
3. An authenticated trust chain from the embedded vbmeta public keys to a Samsung-trusted root, plus rollback-index data and chain relationships for the complete partition set.
4. Equivalent AVB metadata for a complete candidate boot image. Existing evidence establishes a stock boot-descriptor digest mismatch; it does not establish a legitimate signing/enrollment route.
5. Authoritative evidence of the exact SM-T225 bootloader's acceptance policy for this candidate, without disabling or bypassing verification.
6. An independently validated recovery path and exact-device runtime testing.

A 64 KiB PIT capacity, a successful compile, a kernel hash, or an unlocked bootloader cannot substitute for these items. No assumption is made that `vbmeta_system` or `vbmeta_vendor` can be omitted, synthesized, or treated as inactive.

## Disposition and next safe work

- Preserve Build #346 as compile-only baseline; do not trigger an unchanged rebuild.
- Keep the historical stock-descriptor mismatch as a blocking finding until exact, reproducible metadata supersedes it.
- The three previously uploaded archives are present in the Library and their current bytes were re-hashed; no re-upload is needed for those files. Continue only with read-only inspection of those exact inputs and archived reports. The missing `vbmeta_vendor.img` and logical super-partition images are not in the audited archive inventories.
- Do not create a flashable package or attempt to disable/bypass AVB.

**Final status: PIT GEOMETRY CONFIRMED; AVB DESCRIPTOR CHAIN INCOMPLETE; BOOTLOADER ACCEPTANCE UNKNOWN; RECOVERY/RUNTIME UNTESTED; HOLD.**

The separate exact-device recovery-path evidence gate is documented in [C93](C93-SM-T225-RECOVERY-PATH-EVIDENCE-GATE.md). It confirms that stock recovery inventory and matching PIT geometry do not amount to a tested recovery/restore route.

## Source reports

- [Actual PIT geometry and CSC integrity audit](T225_REAL_PIT_GEOMETRY_2026-12-03.md) — historical commit `4bba875c5cb4eaab52dc0e4e68b409cceea64325`.
- [AVB release gate and stock-image descriptor checks](AVB_RELEASE_GATE_2026-12-03.md) — includes follow-up corrections and the custom-boot trust-path limitations.
- [Offline validation matrix](../build-reports/SM-T225-offline-validation-matrix.md) — exact stock boot/DTBO layout and selected AVB checks from `cfg.7z`.
- [Exact-target release gates](T225_RELEASE_GATES_2026-12-05.md) — historical commit `4bba875c5cb4eaab52dc0e4e68b409cceea64325`.
- [C10 consolidated release gate](C10-T225-CONSOLIDATED-RELEASE-GATE.md) — current branch.
