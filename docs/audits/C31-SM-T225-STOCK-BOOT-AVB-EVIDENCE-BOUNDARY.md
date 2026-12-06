# C31 — SM-T225 stock boot / AVB evidence boundary

Date: 2026-12-06

Status: **PARTIAL — existing stock AVB evidence is verified; boot-image equivalence and modified-image acceptance remain unproven.**

## Scope

Read-only reconciliation of previously supplied SM-T225 BEYE4 boot-chain evidence and the pinned Build #350 compile artifact. This report does not construct, repack, sign, or prepare a boot image.

## Evidence already established

- The stock `vbmeta.img` embedded SHA256_RSA4096 signature was verified against its embedded key material.
- The stock `vbmeta_system.img` signature and five hashtree descriptors were verified against the supplied partition images: odm, product, system, system_ext and vendor.
- The supplied prism and optics images contain vbmeta signatures that verified. Their hashtree checks against reconstructed sparse images were inconclusive because DONT_CARE sparse chunks prevent exact reconstruction of omitted bytes.
- The root vbmeta descriptors for prism/optics share public-key SHA1 `052e62fb1f01fab89b226b38cd8960296a1f5ea6`.
- Earlier analysis found that the modified boot candidate does not match the stock boot descriptor.
- C30 established that Build #350 is a compile-only ZIP. It contains `Image.gz`, target DTB/DTBO and audit outputs, but no `boot.img`, `vendor_boot`, vbmeta image, recovery image, Odin archive, or flashing script.

## What this evidence does not establish

1. A verified Samsung-authenticated trust anchor for accepting a modified boot image.
2. That the tablet's bootloader will accept any custom-signed or modified boot payload.
3. That the supplied boot candidate is a byte-for-byte or format-equivalent representation of the tablet's currently installed boot partition.
4. A verified, device-specific rollback/recovery path.
5. A successful boot or runtime validation of this custom kernel.

A valid signature on the stock vbmeta images authenticates the supplied stock metadata; it does not authorize a modified kernel or establish custom-key enrollment.

## Evidence gaps

The present audit record does not contain a complete independently authenticated chain from the exact installed BEYE4 boot partition through the bootloader's trust decision for a modified image. Sparse-image reconstruction limitations also prevent treating the prism/optics hashtree result as either a pass or a failure.

## Gate decision

| Check | Result |
|---|---|
| Stock vbmeta signature evidence | PASS within supplied-file scope |
| Stock vbmeta_system signature and five partition hashtrees | PASS within supplied-file scope |
| prism/optics signature evidence | PASS within supplied-file scope |
| prism/optics reconstructed hashtrees | INCONCLUSIVE |
| Modified boot descriptor match | FAIL / mismatch observed |
| Samsung custom-image acceptance | NOT ESTABLISHED |
| Recovery / rollback | NOT ESTABLISHED |
| Custom kernel boot on SM-T225 | NOT TESTED |
| Installation readiness | **NO-GO / HOLD** |

## Safety boundary

This is a static evidence report only. No boot image was assembled or repacked; no signing or verification bypass was attempted; no partition-writing payload or installation procedure was produced; no device operation was performed.

Reassessment requires independently established bootloader trust acceptance and a verified recovery path. Build success, unlocked-bootloader status, and valid signatures on stock vbmeta images are not substitutes for those requirements.
