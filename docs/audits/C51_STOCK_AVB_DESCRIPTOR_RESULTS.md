# C51 — Stock AVB Descriptor Results

Date: 2026-12-14
Target: Samsung SM-T225 / gta7lite / T225XXSBEYE4 / CSC SKZ
Scope: Read-only analysis of the user's extracted stock AVB metadata files on TECNO POVA 5.

## Captured file identity

The user supplied the following Termux output for files at `/storage/emulated/0`:

| File | Size | SHA-256 |
|---|---:|---|
| `vbmeta.img` | 7,424 bytes | `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852` |
| `vbmeta_system.img` | 3,648 bytes | `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b` |

These sizes match the previously recorded stock image sizes. The SHA-256 values are newly captured user-provided evidence; no earlier preserved SHA-256 values were available for direct byte-for-byte comparison.

## Parsed top-level metadata

Both `avbtool.py info_image` outputs report:
- Minimum libavb version: 1.0.
- Algorithm: SHA256_RSA4096.
- Embedded public-key SHA-1: `052e62fb1f01fab89b226b38cd8960296a1f5ea6`.
- Rollback Index: 0.
- Rollback Index Location: 0.
- Release String: `avbtool 1.2.0`.

This records the tool's parsed metadata. It is not, by itself, a fresh cryptographic signature-verification result.

## Chain descriptors in vbmeta.img

Exactly two Chain Partition descriptors were present in the supplied output:

| Partition | Rollback Index Location | Public-key SHA-1 | Flags |
|---|---:|---|---:|
| `prism` | 1 | `052e62fb1f01fab89b226b38cd8960296a1f5ea6` | 0 |
| `optics` | 2 | `052e62fb1f01fab89b226b38cd8960296a1f5ea6` | 0 |

No Chain Partition descriptor named `vbmeta_vendor` appears in either supplied image output.

## Descriptors in vbmeta_system.img

The supplied output contains five Hashtree descriptors:
- `odm`
- `product`
- `system`
- `system_ext`
- `vendor`

The same five Hashtree descriptors also appear in `vbmeta.img`. These are dm-verity hashtree descriptors, not Chain Partition descriptors. Their presence does not establish a chain to a separate `vbmeta_vendor` metadata image.

## Other descriptors in vbmeta.img

The supplied output also contains Hash descriptors for:
- `boot`
- `bootloader`
- `lk`
- `recovery`
- `tee1`

The output includes build properties reporting boot OS version 12, system OS version 14, vendor OS version 12, and security patch 2025-05-01.

## Findings and limits

1. The two exact image sizes and newly supplied SHA-256 values are recorded.
2. The supplied descriptor tables show chain descriptors for `prism` and `optics`, not `vbmeta_vendor`.
3. The supplied `vbmeta_system.img` table contains hashtree descriptors, including `vendor`, but no chain descriptor.
4. PIT evidence independently records a physical `vbmeta_vendor` partition with 65,536-byte capacity.
5. The absence of a `vbmeta_vendor` chain descriptor from these two files does not prove that the partition is empty, unused, or ignored by the bootloader. Other metadata, platform-specific policy, or bootloader logic may be involved.
6. No raw `vbmeta_vendor` payload, descriptor table, key fingerprint, or rollback-index metadata has been captured.
7. The supplied `info_image` output parses metadata; this report does not claim that the command independently verified the AVB signatures.

## Gate status

| Item | Status |
|---|---|
| User-side SHA-256 capture | PASS (reported output) |
| Descriptor parsing for vbmeta.img | PASS (reported output) |
| Descriptor parsing for vbmeta_system.img | PASS (reported output) |
| prism / optics chain records | FOUND |
| vbmeta_vendor chain record in these two files | NOT FOUND |
| vbmeta_vendor payload and verification policy | UNKNOWN |
| Full AVB trust-chain closure | BLOCKED |

## Safety and release disposition

This work used only extracted files on the host phone. No tablet partition was read or written. No boot image was built or installed. No verification bypass or signing modification was attempted.

Candidate boot acceptance: **BLOCKED**.
Recovery readiness: **NOT VALIDATED**.
Overall project: **HOLD / NO-GO**.
