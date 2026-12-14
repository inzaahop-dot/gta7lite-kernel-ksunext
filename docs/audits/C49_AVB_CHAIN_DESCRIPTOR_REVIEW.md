# C49 — AVB Chain Descriptor Review

Date: 2026-12-14
Target: Samsung SM-T225 / gta7lite / T225XXSBEYE4 / CSC SKZ
Scope: Read-only review of the AVB evidence already preserved in this repository and prior audit notes.

## Question

Do the preserved AVB metadata results establish whether `vbmeta` or `vbmeta_system` contains a chain-partition descriptor for `vbmeta_vendor`?

## Evidence reviewed

- The PIT audit records a physical `vbmeta_vendor` partition entry (ID 41), 128 sectors / 65,536 bytes, adjacent to `vbmeta_system`. This establishes partition geometry only, not AVB metadata or payload contents.
- Previously recorded stock `vbmeta.img` and `vbmeta_system.img` sizes are 7,424 and 3,648 bytes respectively.
- Prior AVB notes report AVB 1.0, `SHA256_RSA4096`, a verified embedded-key signature, key SHA-1 `052e62fb1f01fab89b226b38cd8960296a1f5ea6`, five matching dm-verity roots (odm/product/system/system_ext/vendor), and matching stock boot/recovery descriptor hash prefixes.
- The preserved repository search results do not contain a decoded descriptor table, a `CHAIN_PARTITION` record, a chain partition name, a chain public key, or a rollback-index location for `vbmeta_vendor`.
- Separate `vbmeta_vendor.img` was not found in the AP, BL, CP, CSC, or HOME_CSC package inventories reported by the user. This does not establish that the partition is unused or that its contents are absent from the device.

## Findings

| Question | Result |
|---|---|
| Does PIT contain a vbmeta_vendor partition? | PASS — geometry only |
| Is the vbmeta_vendor payload preserved and parsed? | UNKNOWN |
| Does top-level vbmeta chain to vbmeta_vendor? | NOT ESTABLISHED |
| Does vbmeta_system chain to vbmeta_vendor? | NOT ESTABLISHED |
| Is there a preserved CHAIN_PARTITION descriptor naming vbmeta_vendor? | NO EVIDENCE IN CURRENT REPOSITORY RECORD |
| Are the five dm-verity roots evidence of a vbmeta_vendor chain? | NO — they establish partition hash descriptors, not a chain-partition relationship |
| Is the complete AVB trust chain known? | NO |

## Interpretation

The existence of a physical partition named `vbmeta_vendor` does not prove that either preserved vbmeta image references it. Conversely, failure to find a separate firmware archive member does not prove that the partition is empty, unused, or unchained.

The five recorded dm-verity roots for logical partitions must not be conflated with an AVB chain-partition descriptor. A chain relationship requires the actual parsed AVB descriptor fields, including the chain partition name, public key, and rollback-index location.

The currently preserved evidence is insufficient to answer whether `vbmeta_vendor` is chained from `vbmeta`, `vbmeta_system`, another vbmeta image, or not chained at all.

## Evidence needed to close this question

A reproducible, read-only parse of the exact stock `vbmeta.img` and `vbmeta_system.img` bytes is required, with complete descriptor output retained. If the device's `vbmeta_vendor` partition payload is ever obtained through an independently authorized read-only acquisition, its hash and AVB header/descriptors can be compared as a separate step. No partition read is requested as part of this audit.

## Safety and release disposition

- No device command, partition read/write, firmware modification, image construction, verification bypass, or installation was performed.
- No patched vbmeta or boot image is proposed.
- AVB chain closure: BLOCKED / UNKNOWN.
- Candidate boot acceptance: BLOCKED.
- Recovery readiness: NOT VALIDATED.
- Overall project: **HOLD / NO-GO**.

This report is an evidence reconciliation, not proof of device acceptance or boot compatibility.
