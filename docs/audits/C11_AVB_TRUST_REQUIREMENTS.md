# C11 — AVB trust requirements

Target: SM-T225 / gta7lite, firmware T225XXSBEYE4.

## Verified AVB facts (internal consistency only)

- `vbmeta.img` and `vbmeta_system.img`: version 1.0, alg=2, rollback=0. Header hash MATCH for both; RSA-4096 signature **Verified OK** with the embedded key (embedded public key sha1 `052e62fb1f01fab89b226b38cd8960296a1f5ea6`).
- Boot and recovery salted image hashes MATCH over their AVB `image_size` prefixes (boot 17,734,160 bytes; recovery 29,616,656 bytes).
- Five dm-verity roots recompute MATCH: odm, product, system, system_ext, vendor.
- Boot and recovery images each contain an in-image vbmeta (2,112 bytes) and an AVB footer (64 bytes) outside the AVB hash coverage (see C11_RECOVERY_BOUNDARY_CORRECTION.md).

## Not established (BLOCKED)

- No Samsung OEM certificate, trust chain, or device verified-boot record is available.
- The OEM trust anchor status is therefore unknown; the embedded key proves only internal consistency.
- AVB descriptors for `bootloader`, `lk`, `tee1`, `prism`, `optics` are not present in this AP.
- No public AVB verification policy specifying which keys/trust sources must be installed on the device is available.

## Requirements for a trust decision (required, not verified)

A trust decision requires, at minimum: a trusted Samsung key or certificate chain, a device verified-boot record, a rollback-index policy, and evidence that the flashed boot/recovery images are the ones described above. None of these is available in this audit; final decision remains HOLD.

## Result

**BLOCKED (external AVB trust; internal consistency PASS).**
