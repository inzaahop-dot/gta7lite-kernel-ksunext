# C10 — Final report — SM-T225 / gta7lite static evidence completion

Date: 2026-12-13
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4, CSC SKZ, platform MT6765, Linux 4.19.191, ARM64.
Scope: read-only static audit of the main AP. No flash, no Odin, no partition/PIT write, no boot image creation, no AVB/Samsung Verified Boot bypass.

## Reports

- `C10_ABI_COMPLETE_REPORT.md` — full `.ko` inventory (10 modules, 983 `__versions` entries, 0 CRC mismatches; no malformed/unsupported/missing-vermagic modules).
- `C10_BOOT_RECOVERY_BOUNDARY_REPORT.md` — boot and recovery byte-range maps (header, kernel, ramdisk, dtb-section, 528-byte SignerVer02 trailer, AVB `image_size`, in-image vbmeta, footer).
- `C10_SLOT_LAYOUT_REPORT.md` — LP metadata (2 metadata copies, five unsuffixed readonly partitions) vs boot slots; status A-only (static inference only).
- `C10_DTBO_TRAILER_REPORT.md` — DT table (37,421 B) + 4,211-byte SignerVer02 trailer (cert1, cert2, 256-byte metadata, 256-byte signature); signature unvalidated.
- `C10_AVB_EVIDENCE_REPORT.md` — vbmeta/vbmeta_system header hashes, RSA-4096 signatures (embedded key), boot/recovery salted hashes, five dm-verity roots; OEM trust anchor not established.
- `C10_KERNEL_BUILD_REPORT.md` — KernelSU Next pin `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`, UAPI-5 compatibility patch, toolchain, config parity (six KSU options only), build outputs, duplicate-export warnings (3), RWE LOAD segment observation.
- `C10_RESTORE_READINESS_REPORT.md` — AP components present and hash-identified; BL/CP/CSC not re-verified in C10 (recorded sizes/hashes only).
- `C10_REPOSITORY_AUDIT.md` — hygiene findings (no binaries, no secrets, history preserved).

Updated: `docs/audits/full-static-audit-t225-beye4/COMPATIBILITY_MATRIX.md`, `NEXT_STAGE_DECISION.md`.

## Results

Closed blockers (partial): DTBO payload identity reconfirmation for the full 10-module ABI; boot/recovery boundary maps (recovery header v2 does declare a recovery_dtbo and a dtb section, correcting the earlier "none declared" note); DTBO/boot/recovery SignerVer02 trailer structural map; AVB checks re-derived with an independent parser.

Partially closed: full vendor-module ABI (all 10 modules, not just 4); recovery provenance (stock recovery AVB-covered; BL/CP/CSC still unverified).

Remaining blockers:
1. AP origin authenticity (no trusted Samsung reference).
2. DTBO trailer signature and SKZ/EUR selection (no public spec; RSA candidates failed).
3. AVB OEM trust anchor (no Samsung OEM key/cert or device verified-boot record).
4. Descriptors for `bootloader`, `lk`, `tee1`, `prism`, `optics` (images not in AP).
5. Modified boot acceptance.
6. Restore route (no SM-T225; no Odin/Download-mode session).
7. Runtime, KernelSU manager operation, module runtime loading (NOT TESTED).

New evidence: full `.ko` inventory (10 modules, 983 `__versions` entries, 0 CRC mismatches, `module_layout=0xa6405d15`); byte-range maps for boot and recovery; SignerVer02 trailer structure for DTBO and for boot/recovery; correction that the recovery boot header declares `recovery_dtbo` (37,421 B) and a dtb section (407,377 B).

Failed checks: DTBO trailer signature (all RSA candidate verifications failed), AP authenticity (no external source), OEM trust anchor, BL/CP/CSC re-verification (files unavailable), CI re-run (compile-only CI was not re-executed in C10).

Final status: **HOLD**. `READY TO FLASH` is not assigned.
