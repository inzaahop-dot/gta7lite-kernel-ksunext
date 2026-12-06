# C11 — SM-T225 AVB / boot-chain evidence matrix

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4  
Branch: `work/t225-beye4-lld-validation`  
Scope: read-only reconciliation of committed PIT, firmware-integrity, and release-gate evidence. No image modification, device access, partition write, or verification bypass.

## Executive result

**HOLD — AVB chain is not sufficiently characterized; no installation or boot-acceptance claim.**

The actual device PIT geometry is established for the three AVB metadata partitions. The available reports do not contain a complete, hash-identified set of stock `vbmeta`, `vbmeta_system`, and `vbmeta_vendor` payloads with parsed AVB descriptors, nor a complete descriptor-to-partition chain for the exact candidate. The historical finding that a modified boot payload did not match the stock signed AVB boot descriptor remains unresolved.

## Evidence matrix

| Item | Confirmed evidence | What it does not establish |
|---|---|---|
| PIT source | Exact `GTA7LITE_EUR_OPEN.pit` extracted from the supplied CSC archive; 7,932 bytes, 56 entries; SHA-256 recorded below | AVB signatures or bootloader policy |
| CSC integrity | TAR.MD5 footer digest matched the 212,060,160-byte TAR payload; outer archive and CSC member hashes recorded below | Authentication by Samsung or authenticity of modified images |
| `vbmeta` partition | PIT ID 14; start LBA 256000; 128 sectors; capacity 65,536 bytes | Contents, key, signature validity, descriptors, rollback metadata |
| `boot` partition | PIT ID 38; 65,536 sectors; capacity 33,554,432 bytes; matches audited stock BEYE4 boot image length | Whether a modified candidate is accepted |
| `recovery` partition | PIT ID 39; 75,776 sectors; capacity 38,797,312 bytes; matches audited stock recovery image length | A tested recovery route for a modified candidate |
| `vbmeta_system` partition | PIT ID 40; 128 sectors; capacity 65,536 bytes | Whether a standalone stock payload exists, its descriptors, or its relationship to top-level vbmeta |
| `vbmeta_vendor` partition | PIT ID 41; 128 sectors; capacity 65,536 bytes | Whether a standalone stock payload exists, its descriptors, or its relationship to top-level vbmeta |
| Stock `vbmeta.img` payload | Historical PIT report notes an earlier firmware payload length of 7,424 bytes | The report does not record its SHA-256 or a parsed AVB descriptor/signature dump |
| Candidate boot descriptor | Historical release-gate report records that the modified boot payload did not match the stock signed AVB boot descriptor | The exact descriptor fields and a reproducible AVB tool transcript are not included in the reviewed reports |
| Samsung acceptance | Not established | An unlocked bootloader is not proof of acceptance of this candidate |
| Runtime and recovery | Not tested / not validated | No device boot, KernelSU runtime, or recovery success claim |

## Verified source values

From the exact PIT / CSC audit:

- Outer `Download.7z` SHA-256: `e7faa0898e3c7612a2fc4c9323d5cd56d81f39b80927cd3d2440a93c29f87399`
- CSC member SHA-256: `e3e34a64f0865c4b6227bdb216b64a09a49b4f652591f04a00b5b8f23e40fb93`
- CSC TAR.MD5 footer / computed payload MD5: `293c4d9fb6e2c0bd7679bef4e92038a8`
- PIT SHA-256: `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`
- PIT sector unit used in the scoped geometry cross-check: 512 bytes.

The contiguous PIT layout places BOOT immediately before RECOVERY, then VBMETA_SYSTEM, then VBMETA_VENDOR. The geometry report explicitly cautions that the earlier 7,424-byte `vbmeta.img` payload is not the 64 KiB physical partition capacity.

## Missing evidence (not inferred)

The reviewed committed reports do not provide all of the following:

1. Hash-identified stock payload bytes for each AVB metadata partition, including proof of which payloads are actually present in the exact BEYE4 firmware package.
2. Parsed AVB metadata for each available payload: descriptor types and targets, public-key identity, signature/verification result, rollback-index data, and chain relationships.
3. A descriptor map connecting the exact stock boot and relevant system/vendor partition contents to their parent AVB metadata.
4. Equivalent read-only metadata for the exact proposed candidate, sufficient to compare it against the stock chain.
5. Authoritative evidence of the exact SM-T225 bootloader's acceptance policy for that candidate, without disabling or bypassing verification.
6. An independently validated recovery path and exact-device runtime testing.

A 64 KiB PIT capacity, a successful compile, a kernel hash, or an unlocked bootloader cannot substitute for these items. No assumption is made that `vbmeta_system` or `vbmeta_vendor` can be omitted, synthesized, or treated as inactive.

## Disposition and next safe work

- Preserve Build #346 as compile-only baseline; do not trigger an unchanged rebuild.
- Keep the historical stock-descriptor mismatch as a blocking finding until exact, reproducible metadata supersedes it.
- Continue only with read-only inspection of existing, exact-firmware inputs and archived reports. If the exact AVB metadata payloads are not present in accessible project inputs, mark them unavailable rather than infer their contents.
- Do not create a flashable package or attempt to disable/bypass AVB.

**Final status: PIT GEOMETRY CONFIRMED; AVB DESCRIPTOR CHAIN INCOMPLETE; BOOTLOADER ACCEPTANCE UNKNOWN; RECOVERY/RUNTIME UNTESTED; HOLD.**

## Source reports

- [Actual PIT geometry and CSC integrity audit](T225_REAL_PIT_GEOMETRY_2026-12-03.md) — historical commit `4bba875c5cb4eaab52dc0e4e68b409cceea64325`.
- [Exact-target release gates](T225_RELEASE_GATES_2026-12-05.md) — historical commit `4bba875c5cb4eaab52dc0e4e68b409cceea64325`.
- [C10 consolidated release gate](C10-T225-CONSOLIDATED-RELEASE-GATE.md) — current branch.
