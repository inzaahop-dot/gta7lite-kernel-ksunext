# C12-F — Remaining blockers (SM-T225 live record vs C10/C11 + KernelSU Next build)

Date: 2026-12-14
Base commit: `70423cd7dd05cffef4072eb34f9483b9fb7885d0` (C11)
Overall decision: **HOLD.** `READY TO FLASH` is not assigned. No critical requirement below is closed by the live diagnostic record alone.

## Critical blockers (must be closed with evidence before any flash decision)

| # | Blocker | Status | C12 position |
|---|---|---|---|
| 1 | AP external authenticity (trusted Samsung source for the exact BEYE4 AP SHA-256 `a235b591…eb2b8f`) | BLOCKED | Unchanged from C11. Live identity values matching the AP do not authenticate the AP file. |
| 2 | BL/CP/CSC package contents | BLOCKED | Live bootloader token and CSC SKZ are reported (identity PASS), but the package files remain unverified (recorded sizes/hashes only). CSC identity match is not package verification. |
| 3 | Live partition contents = AP contents | UNKNOWN | No live sizes/hashes (`/sys/class/block/*/size` denied). Existence/naming PASS for listed partitions (except `vbmeta_vendor` purpose UNKNOWN) does not prove content. |
| 4 | PIT geometry primary verification | PARTIAL | Secondary reports record PIT IDs/capacities aligning with live nodes (boot p38/33,554,432 B, recovery p39/38,797,312 B, vbmeta p14, vbmeta_system p40, vbmeta_vendor p41, super 6,094,323,712 B), but the primary PIT geometry report is absent on this branch and earlier parser-scope reports state the real PIT was not parsed there. Live sizes UNKNOWN. |
| 5 | `vbmeta_vendor` payload / AVB chain role | UNKNOWN | Partition present live (p41) and PIT-recorded as 65,536 B, but no `vbmeta_vendor.img` in the inspected AP set and no such descriptor in the analysed vbmeta images. Payload, key, descriptors and chain relationship unavailable; do not assume chained/empty/unused. |
| 6 | Samsung AVB OEM trust anchor | BLOCKED | Embedded-key internal consistency PASS (AP files) is unchanged. Live `orange` + `flash.locked=0` is a PARTIAL unlocked-state indication under standard nomenclature, with Samsung policy UNKNOWN. No OEM key/chain or device key-hash record. |
| 7 | Modified boot / DTBO acceptance by the Samsung bootloader | BLOCKED (experiment NOT TESTED) | No candidate image exists; orange/flash.locked values do not prove acceptance of modified bytes, SignerVer02 trailers, or DTBO payloads. |
| 8 | DTBO trailer signature (SignerVer02) | BLOCKED | Unchanged from C10/C11: structure mapped, all recorded RSA candidates failed, no public spec found in available sources (web search unavailable in C11). Live `dtbo` presence does not validate it. |
| 9 | DTBO selection rule (SKZ/EUR) | BLOCKED | Entry id/rev/custom all zero; no authoritative Samsung selection rule. Live device identity (SKZ, EUR_XX key id in AP metadata) does not supply the rule. |
| 10 | Runtime boot of the KernelSU Next build; KernelSU manager operation; vendor-module runtime loading | NOT TESTED | Live record proves only that the currently running system (stock identity values) completed boot. `/proc/modules`, `/sys/module`, `/proc/config.gz` are unavailable without root (BLOCKED observability, no bypass attempted). Static ABI PASS does not close this. |
| 11 | Verified recovery / restore route on the exact device | BLOCKED (exercise NOT TESTED) | Stock recovery inventory and a live dedicated `recovery` partition are established (purpose PASS, content UNKNOWN). No recovery entry, restore exercise, or post-failure stock-boot proof. |

## Open risks / unresolved observations (not proven failures)

| Item | Status | Note |
|---|---|---|
| Duplicate exports (`tpd_get_boot_mode`; `accdet_read_audio_res`, `accdet_late_init`) and one RWE LOAD segment in vmlinux | PARTIAL | Recorded static build-quality findings (C11). No live runtime impact is proven; do not present as a proven live failure or as harmless. |
| Live vendor API / slot properties | UNKNOWN | Supplied record gives Android 14 / API 34 (system-side) and no slot property; C10 vendor API 31 and A-only inference are not contradicted, but the live values are not supplied. |
| Live mounted state of logical `system` | UNKNOWN | `odm`, `product`, `system_ext`, `vendor` explicitly reported mounted via dm; `system` not explicitly listed in the supplied record (LP counterpart exists in AP). Absence from the list is not proof of absence on the device. |
| Boot header `os_version` encoding Android 12 vs fingerprint Android 14 | UNKNOWN (explanation) | Pre-existing C10 discrepancy, unresolved by live data; identity itself matches. |
| Provenance of the supplied diagnostic snapshot itself | UNKNOWN | Values were compared as supplied; no raw dump is archived and the tablet was not accessed in this session (tablet is not the shell host device). |

## Evidence required to close blockers (read-only; no root/bypass prescribed)

- A trusted Samsung checksum/signature reference for the exact BEYE4 AP; hash-verified BL/CP/CSC packages if restore readiness is required.
- Primary PIT evidence on this branch (the referenced geometry report/bytes) reconciled with the parser-scope reports, plus legitimately exposed live partition sizes if available through authorised read-only means.
- An authorised stock `vbmeta_vendor` payload or authoritative Samsung AVB build/chain configuration naming the chain variables, keys and rollback locations; complete AVB metadata for every metadata partition.
- A Samsung OEM AVB key/chain or bootloader-recorded key hash, and authoritative evidence of the exact bootloader's acceptance policy — without disabling or bypassing verification.
- A public/authoritative SignerVer02 specification or verifier, and the Samsung DTBO selection rule.
- Exact-device runtime evidence for any candidate: boot, KernelSU manager operation, module loading, and a recovery exercise followed by confirmed stock boot. None is performed or authorised by C12.

## Explicit non-conclusions

- Kernel release string match does not prove boot compatibility.
- Absence of root does not prove incompatibility (or compatibility).
- Static module ABI parity does not prove runtime module loading.
- Partition presence does not prove AP-identical contents.
- `verifiedbootstate=orange` with `flash.locked=0` does not prove modified-image acceptance.

**Final: HOLD.**
