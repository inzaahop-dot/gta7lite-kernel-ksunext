# C48 — vbmeta_vendor source-file availability and provenance inventory

**Date:** 2026-12-14  
**Target:** Samsung Galaxy Tab A7 Lite LTE, SM-T225 / gta7lite / gta7litexx  
**Firmware context:** T225XXSBEYE4 / Android 14 / CSC reported SKZ  
**Branch:** `audit/c48-vbmeta-vendor-source-inventory`  
**Disposition:** **SOURCE BYTES NOT AVAILABLE IN THE CURRENT EVIDENCE SET; C47 UNKNOWN STATUS RETAINED; HOLD / NO-GO.**

## 1. Question

Can the current project evidence be used to identify, hash, and parse the exact stock `vbmeta_vendor` payload?

This inventory distinguishes:
- a partition entry in a PIT;
- a firmware archive or CI artifact;
- the actual raw partition image bytes.

Only the third item can establish the payload's AVB header, key, signature, descriptors and rollback fields.

## 2. Repository inventory

The default branch at commit `64c26bdef2c35ce70ca188d44f75492db47ec5bd` was enumerated using the recursive Git tree endpoint.

The retained default-branch tree contains:
- source-preflight and source-audit workflows;
- README and stock kernel configuration;
- PIT geometry, release-gate and build audit documents;
- the Build #309 post-build report.

It does **not** contain a file named `vbmeta_vendor.img`, `vbmeta_vendor.bin`, or another obvious raw `vbmeta_vendor` payload. The tree is small and the returned recursive listing was not truncated.

Repository code/document search for `vbmeta_vendor`, `vbmeta_vendor.img`, `vbmeta_system`, and AVB chain terms returned only references in the PIT/release/build reports. No raw payload or complete parsed `vbmeta_vendor` report was found in the default branch.

This finding is scoped to the enumerated default-branch tree and indexed search results. It does not assert that no such file exists on the user's phone, in an unindexed external location, or inside a separate archive.

## 3. Project and Library file search

The current conversation and available Library file search was queried for:
- `Download.7z` and the SM-T225 firmware archive;
- `AP_T225XXSBEYE4`;
- `vbmeta_vendor.img`.

No matching file result was returned.

This means the source bytes are not currently exposed to this audit through the available file-search surface. It does not contradict the older PIT audit, which records that the original `Download.7z` was recovered and inspected in an earlier session. The earlier session's archive bytes are not currently available as a mounted or searchable file in this turn.

## 4. CI artifact boundary

The current CI artifact inventory includes artifacts named `t225-beye4-kernelsu-compile-only` and audit-specific outputs. The latest matched-control build artifact is a compile-only kernel artifact (run 49351475408; artifact 16797962870; SHA-256 `1aab3c6e5dec1f1dab3038b35ddbf2c5e79c9e051418364f0f3e5b6ed76418f1`).

These build artifacts are not evidence of a stock `vbmeta_vendor` image. The project documentation explicitly describes the relevant kernel build artifacts as compile-only and not as complete firmware packages.

The artifact inventory endpoint reports artifact metadata, not arbitrary archive member contents. No claim is made that every historical artifact was downloaded or exhaustively inspected for embedded firmware payloads.

## 5. Confirmed PIT facts — not payload facts

The exact PIT audit records:

- PIT: `GTA7LITE_EUR_OPEN.pit`
- Size: 7,932 bytes
- Entries: 56
- SHA-256: `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`
- `vbmeta_vendor`: PIT ID 41, start LBA 1,309,008, 128 sectors, nominal capacity 65,536 bytes.

This proves that the parsed PIT describes a partition with that name and geometry. It does not reveal the partition contents or prove that a standalone image file of that name exists in the AP archive.

## 6. AVB evidence status

Prior audits record that:
- stock `vbmeta.img` and `vbmeta_system.img` metadata were inspected;
- the inspected stock vbmeta signature check returned Verified OK;
- five logical-partition dm-verity roots matched the inspected stock metadata;
- the actual `vbmeta_vendor` payload and its AVB relationship were not retained as verified evidence.

C48 found no new bytes that would change those conclusions.

The following remain unknown:
1. exact `vbmeta_vendor` payload length and SHA-256;
2. AVB header/version and authentication algorithm;
3. public-key fingerprint and signature verification;
4. rollback-index value and location;
5. hash/hashtree/chained-partition descriptors;
6. whether and how the other vbmeta metadata chains to this partition.

## 7. Safe closure requirement

To continue this specific static audit, an exact source file or archive containing the stock firmware component is required, together with its provenance (exact firmware build and archive member path). A file can then be checked offline for length, hash, AVB header and descriptors.

No live-device partition read is requested. No root access, bootloader operation, flash, partition write, image replacement, or verification bypass is part of this evidence requirement.

If the exact payload is not present in the official firmware materials, that absence must be established from a complete, verified archive-member inventory before concluding that it is not distributed as a standalone image.

## 8. Final decision

**C48 result: PASS for current-source inventory; no `vbmeta_vendor` payload located in the currently accessible project/default-branch/Library evidence.**

This is an evidence-availability result, not proof that the payload does not exist elsewhere or inside an uninspected firmware archive.

**C47 remains UNKNOWN for `vbmeta_vendor` contents and chain behavior. Overall project remains HOLD / NO-GO — DO NOT FLASH.** No device command, partition access, firmware modification, image construction, or verification bypass was performed.
