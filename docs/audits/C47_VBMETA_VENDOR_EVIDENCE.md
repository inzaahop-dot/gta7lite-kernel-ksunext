# C47 — SM-T225 vbmeta_vendor evidence and partition-chain audit

**Date:** 2026-12-14  
**Target:** Samsung Galaxy Tab A7 Lite LTE, SM-T225 / gta7lite / gta7litexx  
**Firmware context:** T225XXSBEYE4, Android 14, CSC SKZ  
**Branch:** `audit/c47-vbmeta-vendor-evidence`  
**Disposition:** **PARTIAL EVIDENCE PASS; vbmeta_vendor contents and chain remain UNKNOWN; HOLD / NO-GO.**

## 1. Scope

This audit asks a narrow question: what can the retained repository evidence establish about the physical `vbmeta_vendor` partition and its relationship to the stock AVB metadata?

The audit is limited to already recorded PIT, AP, vbmeta and firmware evidence. It does not access the tablet, read live partitions, create candidate images, or alter any firmware.

## 2. Physical partition existence and geometry — PASS

The actual PIT extracted from the supplied CSC archive was parsed as a 56-entry table. Its recorded identity:

- File: `GTA7LITE_EUR_OPEN.pit`
- Size: 7,932 bytes
- SHA-256: `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`

The PIT geometry audit records:

| Partition | PIT ID | Start LBA | Sector count | Capacity |
|---|---:|---:|---:|---:|
| `vbmeta` | 14 | 256,000 | 128 | 64 KiB |
| `vbmeta_system` | 40 | 1,308,880 | 128 | 64 KiB |
| `vbmeta_vendor` | 41 | 1,309,008 | 128 | 64 KiB |

The geometry uses 512-byte sectors and is cross-checked against the stock image lengths and contiguous partition boundaries in the PIT report.

**Finding:** the PIT establishes that a physical partition named `vbmeta_vendor` exists in this firmware's partition table and has a nominal capacity of 65,536 bytes.

**Limit:** geometry does not reveal the partition's contents, whether it is populated on the live device, its AVB header, public key, descriptors, rollback index, or chain relationships.

## 3. What is known about the other AVB metadata

Prior stock firmware inspection records:

- `vbmeta.img`: 7,424-byte payload.
- `vbmeta_system.img`: 3,648-byte payload.
- AVB 1.0 metadata and `SHA256_RSA4096` signature algorithm were observed.
- The embedded key/signature check for the inspected stock vbmeta metadata returned **Verified OK**.
- Recorded embedded key SHA-1: `052e62fb1f01fab89b226b38cd8960296a1f5ea6`.
- Five dm-verity roots for `odm`, `product`, `system`, `system_ext`, and `vendor` matched the inspected stock metadata.
- Stock boot and recovery descriptor hash prefixes matched the corresponding inspected stock payloads.
- Chained descriptors for bootloader/LK/TEE and prism/optics were noted, but all referenced external image bytes were not available for independent hash verification.

These checks support the internal consistency of the specific stock metadata and payloads that were inspected. They do not prove that every AVB chain component was captured.

## 4. vbmeta_vendor evidence gap — OPEN

The retained evidence set does **not** contain a verified raw `vbmeta_vendor` payload or a complete parsed report for it.

Consequently, the following are unknown:

1. Whether the live/stock `vbmeta_vendor` payload is populated and what exact bytes it contains.
2. Its AVB version, authentication algorithm, embedded public key and signature status.
3. Its rollback-index location and rollback-index value.
4. Whether it contains hash/hashtree descriptors or chained-partition descriptors.
5. Whether the top-level `vbmeta` or `vbmeta_system` metadata explicitly chains to `vbmeta_vendor`.
6. Whether any chain descriptor names `vbmeta_vendor`, and if so, which public key is expected for it.
7. Whether the corresponding bytes are present in the exact AP archive, another firmware component, or only obtainable through a supported service source.

A PIT entry alone cannot answer any of these questions. The 64 KiB partition capacity must not be mistaken for the payload length.

The prior AP and AVB audit does not establish that `vbmeta_vendor` was absent from the firmware; it establishes only that its contents and chain behavior are not preserved as verified evidence in the current audit record.

## 5. Chain relationship diagram — evidence-bounded

The following is the maximum relationship that can be asserted from the retained evidence:

```text
Stock vbmeta metadata
  ├─ inspected stock descriptors
  │    ├─ boot
  │    ├─ recovery
  │    └─ chained/external references noted
  │
  ├─ vbmeta_system metadata
  │    └─ inspected system-family dm-verity roots
  │
  └─ vbmeta_vendor
       └─ physical PIT partition confirmed
          payload and AVB relationship UNKNOWN
```

This diagram is deliberately not a claim that the top-level metadata definitely chains to `vbmeta_vendor`. The chain edge is unproven.

## 6. Relevance to the KernelSU Next candidate

The modified KernelSU boot payload does not match the stock signed AVB boot descriptor. No Samsung signing key, verified custom-key enrollment path, or exact-device acceptance evidence is established.

Even a future successful parse of `vbmeta_vendor` would not by itself solve that modified-boot mismatch. It would close only part of the boot-chain inventory. The candidate's acceptance policy and a legitimate verification path remain separate gates.

No recommendation is made to modify, replace, disable, or bypass any vbmeta component.

## 7. Gate matrix

| Question | Result |
|---|---|
| Does the PIT contain a `vbmeta_vendor` entry? | **PASS** |
| Is its nominal partition capacity known? | **PASS — 64 KiB** |
| Are the inspected stock `vbmeta` and `vbmeta_system` payloads parsed? | **PASS within prior audit scope** |
| Is a raw `vbmeta_vendor` payload preserved and hash-verified? | **UNKNOWN / NOT IN RETAINED EVIDENCE** |
| Is its signature/public key verified? | **UNKNOWN** |
| Are its descriptors and rollback metadata known? | **UNKNOWN** |
| Is a chain edge to it proven? | **UNKNOWN** |
| Does this resolve modified KernelSU boot acceptance? | **NO** |
| Overall installation readiness | **HOLD / NO-GO** |

## 8. Next safe evidence requirement

The only useful next step for this subproblem is to identify an already-existing, exact-firmware `vbmeta_vendor` file or raw evidence capture and preserve its provenance. If no such bytes are available, the correct result remains UNKNOWN; do not infer contents from the PIT, partition name, or neighboring metadata.

If evidence is found, a later static audit may record its file origin, exact length, SHA-256, AVB header fields, key fingerprint, signature verification result, descriptors, rollback fields, and any chain descriptor that names it. This is a description of evidence needed for review, not an instruction to read or alter a live partition.

## 9. Final decision

**C47 result: PASS for PIT existence/geometry; PARTIAL for overall stock AVB inventory; vbmeta_vendor payload and chain remain UNKNOWN.**

The C47 finding does not change the project's release disposition. The candidate boot digest mismatch, Samsung-specific acceptance, and independently validated recovery route remain open.

**Overall project: HOLD / NO-GO — DO NOT FLASH.** No device command, partition read/write, firmware modification, image construction, or verification bypass was performed for this audit.
