# C10 — Restore and restore-readiness evidence

Date: 2026-12-13
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4, CSC SKZ. Host shell reports a TECNO LH7n device (not the target).

## Present and hash-identified AP components

| Component | Status | Notes |
|---|---|---|
| AP container (tar.md5 + footer MD5) | present | 5,915,494,525 bytes, SHA-256 `a235b591…eb2b8f`; internal TAR.MD5 consistency PASS (authenticity BLOCKED) |
| boot.img (decoded, 33,554,432 B) | present | AVB hash descriptor for `boot` image size 17,734,160 MATCH |
| recovery.img (decoded, 38,797,312 B) | present | AVB hash descriptor for `recovery` image size 29,616,656 MATCH; same kernel as boot; header v2 declares a recovery_dtbo (37,421 B) and a dtb section (407,377 B) |
| dtbo.img (41,632 B) | present | sole DTBO entry (37,357 B) byte-identical to CI overlay; trailer unvalidated |
| vbmeta.img (7,424 B), vbmeta_system.img (3,648 B) | present | header hashes MATCH, RSA-4096 signatures Verified OK (embedded key) |
| super.img (5,850,821,896 B sparse) | present | LP metadata v10, five readonly linear partitions, ext4 signatures |

BL/CP/CSC availability in C10: **not accessible** in this audit (no device shell, no /storage read; no chroot listener for the firmware directory). The only recorded values are from the earlier on-device inventory (see BOOT_IMAGE_REPORT.md) and are **not re-verified** in C10:

| File (recorded) | Size | SHA-256 (recorded) |
|---|---:|---|
| `BL_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 2,150,510 | `540b93db4277de720ec0b5e8875f14b205ffe2fb4664c61885fab3a390814a29` |
| `CP_T225XXSBEYE4_CP30255425_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 30,341,228 | `e8c586aa7e4fa0f3bfb586df0dbeb97e47ce2d34602bbb642938b95c5ac6776d` |
| `CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 212,060,262 | `e3e34a64f0865c4b6227bdb216b64a09a49b4f652591f04a00b5b8f23e40fb93` |
| `HOME_CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 212,029,547 | `79475e5c7f04d05f40c8908f82e46fd1f6f9df769a6f4e28fe35b9731d4a9ba0` |

These recorded hashes are not treated as verified in C10.

## Provenance separation

- **Original image present**: boot, recovery, DTBO, vbmeta, vbmeta_system, super — all from the named main AP and hash-identified.
- **Verified integrity**: AVB hash MATCH for boot (17,734,160) and recovery (29,616,656); vbmeta header hash + RSA-4096 signature OK; DTBO payload identity to CI overlay; ext4 readback of the five partitions (C9).
- **Verified provenance (rest of firmware)**: BL/CP/CSC not verified in C10; no second source for the AP.
- **Restore readiness**: not established. The stock recovery is intact and AVB-covered, but no restore was exercised on an SM-T225; no Odin/Download-mode session, no PIT operation, no boot image creation.

## Result

**PASS (image integrity), BLOCKED (restore route and BL/CP/CSC provenance).**
