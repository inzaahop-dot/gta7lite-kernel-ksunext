# SM-T225 real PIT geometry audit — 2026-12-03

## Result

The exact `GTA7LITE_EUR_OPEN.pit` from the supplied `Download.7z` was extracted from the CSC TAR.MD5 and structurally parsed. This is the first recorded parse of the actual PIT bytes, superseding prior notes that only listed the archive member.

Read-only archive analysis only. No device connection, partition access, write, reboot, Odin, or Heimdall operation occurred.

## Input and hashes

- Outer `Download.7z`: 350,847,597 bytes
- Outer SHA-256: `e7faa0898e3c7612a2fc4c9323d5cd56d81f39b80927cd3d2440a93c29f87399`
- CSC member: `CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5`
- CSC member: 212,060,262 bytes; SHA-256 `e3e34a64f0865c4b6227bdb216b64a09a49b4f652591f04a00b5b8f23e40fb93`
- PIT member: `GTA7LITE_EUR_OPEN.pit`, 7,932 bytes
- PIT SHA-256: `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`
- Magic: `0x12349876`; entry count: 56
- Structure: 28-byte header + 56 × 132-byte records + 512 trailing bytes
- Trailing 512-byte region SHA-256: `3ee630f769f0b12e8c2d257cb2f6a01865e7502b1bb3e38a4e64378fe0bcabd5` (opaque; no signature meaning inferred)

## CSC TAR.MD5 integrity verification — 2026-12-05

The original `Download.7z` was recovered from the user's Library and independently re-read with libarchive's 7-Zip reader. The selected member was the root CSC archive (not HOME_CSC).

The actual footer format in this SM-T225 CSC is conventional md5sum text:

`<32 lowercase hex characters><two spaces><TAR filename><LF>`

- Footer digest: `293c4d9fb6e2c0bd7679bef4e92038a8`
- Computed MD5 over the preceding 212,060,160 TAR payload bytes: `293c4d9fb6e2c0bd7679bef4e92038a8`
- Result: **MATCH**
- Footer filename: `CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar`
- The digest does not include a NUL separator or the footer text.

This check corrected an earlier test-fixture assumption: the previous parser tests modeled a NUL-delimited footer, which does not match the actual supplied T225 CSC. PR #14 was updated to parse and test the real footer format; GitHub Actions run #30 passed all 22 tests and the parser self-test.

This integrity check confirms the CSC container bytes and the PIT member extraction. It does not authenticate Samsung firmware signatures or prove bootloader acceptance of a modified kernel.

## BOOT/VBMETA geometry

The two encoded PIT fields are preserved raw in the parser as `block_size_or_start` and `block_count`. For ordinary partition rows in this exact PIT, the first behaves as a starting LBA and the second as a sector count. The 512-byte sector unit is cross-checked against the stock BEYE4 image lengths and contiguous partition boundaries.

| Partition | ID | Start LBA | Sectors | Byte offset | Capacity |
|---|---:|---:|---:|---:|---:|
| `vbmeta` | 14 | 256,000 | 128 | 131,072,000 | 65,536 bytes (64 KiB) |
| `boot` | 38 | 1,167,568 | 65,536 | 597,794,816 | 33,554,432 bytes (32 MiB) |
| `recovery` | 39 | 1,233,104 | 75,776 | 631,349,248 | 38,797,312 bytes (37 MiB) |
| `vbmeta_system` | 40 | 1,308,880 | 128 | 670,146,560 | 65,536 bytes (64 KiB) |
| `vbmeta_vendor` | 41 | 1,309,008 | 128 | 670,212,096 | 65,536 bytes (64 KiB) |
| `super` | 45 | 1,327,104 | 11,902,976 | 679,477,248 | 6,094,323,712 bytes |

Cross-checks:
- BOOT: 65,536 × 512 = 33,554,432 bytes, exactly the previously audited stock BEYE4 `boot.img` length.
- RECOVERY: 75,776 × 512 = 38,797,312 bytes, matching the previously audited stock recovery image length.
- SUPER: 11,902,976 × 512 = 6,094,323,712 bytes, matching the previously reported `super.raw.img` length.
- Ordinary records from `pgpt` through `spu` are contiguous and non-overlapping under this interpretation.
- BOOT ends exactly where RECOVERY begins; RECOVERY ends exactly where VBMETA_SYSTEM begins; VBMETA_SYSTEM ends exactly where VBMETA_VENDOR begins.
- The special `bootloader`, zero-count `userdata`, and `sgpt` records are not treated as ordinary fixed-size partitions.

The earlier 7,424-byte `vbmeta.img` firmware payload length is not its physical partition capacity. The PIT says the `vbmeta` partition is 64 KiB.

## Limits and disposition

This confirms the PIT geometry, not AVB acceptance. The modified KernelSU boot payload still does not match the stock signed AVB boot descriptor. Samsung-specific acceptance of this exact image and runtime behavior remain unproven.

**HOLD — DO NOT FLASH.** Build #309 remains compile/static validation only. No flashable or authenticated KernelSU image is approved.
