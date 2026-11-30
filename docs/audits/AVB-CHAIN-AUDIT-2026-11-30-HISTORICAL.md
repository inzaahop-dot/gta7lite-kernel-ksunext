# Historical partial AVB-chain audit — 2026-11-30

**Status: SUPERSEDED for current status by [T225XXSBEYE4_FULL_PACKAGE_AUDIT_2026-11-30.md](T225XXSBEYE4_FULL_PACKAGE_AUDIT_2026-11-30.md).**

This document is preserved as an earlier checkpoint. Its scope was limited to the AP-derived subset and build #175. It predates the subsequent PRISM/OPTICS child-image inspection and therefore labels those chain targets unverified. Use the consolidated full-package report for the latest evidence and open gates.

## Input hashes recorded at that checkpoint

| Image | Bytes | SHA-256 |
|---|---:|---|
| boot.img | 33,554,432 | `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` |
| dtbo.img | 41,632 | `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` |
| recovery.img | 38,797,312 | `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45` |
| vbmeta.img | 7,424 | `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852` |
| vbmeta_system.img | 3,648 | `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b` |

## Recorded findings

- Root and system vbmeta parsed as AVB 1.0 SHA256_RSA4096; embedded signatures and header/auxiliary digests were internally valid.
- Root vbmeta included chain descriptors for PRISM and OPTICS, hash descriptors for boot/recovery/bootloader/lk/tee1, and hashtree descriptors for odm/product/system/system_ext/vendor.
- Stock boot and recovery salted hashes matched their descriptors in the earlier AP-subset audit.
- Build #175 compiled successfully but remained compile-only.
- The modified boot candidate did not match the stock boot descriptor and was not authenticated; it was not flashable.

## Release gate

**HOLD — NOT FLASHABLE.** The current controlling status and corrections are in the consolidated full-package audit.
