# C11 — CSC identity and consistency

Date: 2026-12-13
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4.

## Evidence available in the main AP

- The AP basename contains `SKZ`: `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`.
- The DTBO trailer metadata contains `SM-T225_EUR_XX_MKEY0` (key id string), and the boot SignerVer02 metadata contains `SM-T225_EUR_XX_MKEY0`; the DTBO compatible label observed in prior evidence is `Samsung,Tab-A7-Lite EUR OPEN 00`.
- The recorded CSC file name is `CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5`.
- BL file name contains `BL_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT`; CP file name contains `CP_T225XXSBEYE4_CP30255425_MQB96147629_REV00_user_low_ship_MULTI_CERT`; HOME_CSC file name contains `HOME_CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT`.

## Recorded BL/CP/CSC sizes and SHA-256 (from the earlier on-device inventory, in BOOT_IMAGE_REPORT.md; not re-verified in C10/C11)

| File | Size | SHA-256 (recorded) |
|---|---:|---|
| `BL_T225XXSBEYE4_..._REV00_user_low_ship_MULTI_CERT.tar.md5` | 2,150,510 | `540b93db4277de720ec0b5e8875f14b205ffe2fb4664c61885fab3a390814a29` |
| `CP_T225XXSBEYE4_CP30255425_..._REV00_user_low_ship_MULTI_CERT.tar.md5` | 30,341,228 | `e8c586aa7e4fa0f3bfb586df0dbeb97e47ce2d34602bbb642938b95c5ac6776d` |
| `CSC_OXM_T225OXMBEYE4_..._REV00_user_low_ship_MULTI_CERT.tar.md5` | 212,060,262 | `e3e34a64f0865c4b6227bdb216b64a09a49b4f652591f04a00b5b8f23e40fb93` |
| `HOME_CSC_OXM_T225OXMBEYE4_..._REV00_user_low_ship_MULTI_CERT.tar.md5` | 212,029,547 | `79475e5c7f04d05f40c8908f82e46fd1f6f9df769a6f4e28fe35b9731d4a9ba0` |

## Consistency assessment

- Naming consistency (BL/CP/CSC/HOME_CSC share the MQB96147629 board/build token, and the CSC/HOME_CSC names share the OXM/T225OXMBEYE4 pattern) is consistent with a coherent Samsung firmware family.
- This is **not** a verification: the files themselves were not available to hash-check in C10/C11.
- AP container and CSC identity cannot be cross-checked without the actual files.

## Result

**PARTIAL (naming-level consistency only; verification BLOCKED).**
