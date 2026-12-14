# C11 — Firmware provenance

Date: 2026-12-13
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4, CSC SKZ. Host shell reports a TECNO LH7n device (not the target).

## Present and hash-identified components (from the named main AP)

| Component | Size | SHA-256 | Provenance status |
|---|---:|---|---|
| Main AP container | 5,915,494,525 bytes | `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f` | Internal TAR.MD5 consistency PASS; external authenticity BLOCKED |
| boot.img (decoded) | 33,554,432 bytes | `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` | AP member LZ4 frame verified; AVB hash descriptor for `boot` image_size 17,734,160 MATCH |
| recovery.img (decoded) | 38,797,312 bytes | `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45` | AP member frame verified; AVB hash descriptor for `recovery` image_size 29,616,656 MATCH; full file size is 38,797,312 (see C11_RECOVERY_BOUNDARY_CORRECTION.md) |
| dtbo.img | 41,632 bytes | `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` | LZ4 frame verified; sole DTBO entry byte-identical to CI overlay |
| vbmeta.img | 7,424 bytes | `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852` | Header hash MATCH, RSA-4096 signature Verified OK (embedded key) |
| vbmeta_system.img | 3,648 bytes | `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b` | Same as above |
| super.img (sparse) | 5,850,821,896 bytes (decoded) | — | LP metadata v10, five readonly linear partitions, ext4 readback (C9) |

## BL/CP/CSC

- The BL/CP/CSC files were inventoried on a device shell in an earlier phase (recorded in `docs/audits/full-static-audit-t225-beye4/BOOT_IMAGE_REPORT.md`): BL 2,150,510 B, CP 30,341,228 B, CSC 212,060,262 B, HOME_CSC 212,029,547 B.
- These recorded sizes/hashes are **not re-verified** in C10/C11: the files were not accessible in this audit environment.
- No BL/CP/CSC file was extracted, hashed, or otherwise used in C10/C11.

## Independent trusted source

- No independent trusted source of the exact BEYE4 AP was found in this audit (web search was unavailable in this environment). An unofficial mirror, if any, would not be treated as authoritative Samsung provenance.

## Result

**PARTIAL provenance (AP components verified; external authenticity and BL/CP/CSC unverified).**
