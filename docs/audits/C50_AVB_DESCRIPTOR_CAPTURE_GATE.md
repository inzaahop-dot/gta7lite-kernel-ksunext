# C50 — AVB Descriptor Capture Gate

Date: 2026-12-14
Target: Samsung SM-T225 / gta7lite / T225XXSBEYE4 / CSC SKZ
Scope: Read-only capture plan for the exact stock vbmeta descriptor tables.

## Result of repository review

A targeted search of the repository found no preserved output from `avbtool info_image`, no decoded descriptor table, no `CHAIN_PARTITION` record, and no archived `avbtool.py` utility. Therefore the descriptor-level question raised in C49 cannot be answered from the current repository evidence.

Previously recorded metadata:
- Stock `vbmeta.img`: 7,424 bytes.
- Stock `vbmeta_system.img`: 3,648 bytes.
- AVB 1.0 / `SHA256_RSA4096`; embedded-key signature was previously reported as verified.
- Embedded key SHA-1: `052e62fb1f01fab89b226b38cd8960296a1f5ea6`.
- Five dm-verity root descriptors were previously reported to match odm/product/system/system_ext/vendor.
- PIT confirms a physical `vbmeta_vendor` partition of 65,536 bytes, but does not reveal its contents or chain relationships.

## Required read-only evidence

For each exact stock image extracted from the user's AP package, retain:
1. Exact filename and byte length.
2. SHA-256 of the complete image file.
3. Full `avbtool info_image --image <file>` output, including every descriptor.
4. Tool version or source revision used for the parse.

The descriptor review must specifically record:
- Descriptor type.
- For every chain-partition descriptor: partition name, rollback-index location, and public-key bytes or fingerprint.
- For hash/hashtree descriptors: partition name and algorithm, without treating them as chain descriptors.

Do not infer a chain from the existence of a PIT partition or from dm-verity descriptors.

## User-side collection constraints

The archive does not need to be uploaded. The user can extract only the already-present `vbmeta.img` and `vbmeta_system.img` files on the host phone and provide the text output and SHA-256 values. This audit does not request root access, a tablet partition read, or any device-side modification.

## Gate status

| Item | Status |
|---|---|
| PIT geometry for vbmeta_vendor | PASS |
| Exact vbmeta and vbmeta_system sizes previously recorded | PASS |
| Exact image hashes preserved in this report | NOT AVAILABLE |
| Full descriptor tables preserved | BLOCKED |
| Chain to vbmeta_vendor established or excluded | UNKNOWN |
| AVB trust-chain closure | BLOCKED |

## Safety and release disposition

No partition read/write, firmware modification, boot image construction, verification bypass, or installation was performed. No patched vbmeta or boot image is proposed.

AVB chain closure: **BLOCKED / UNKNOWN**.
Candidate boot acceptance: **BLOCKED**.
Recovery readiness: **NOT VALIDATED**.
Overall project: **HOLD / NO-GO**.
