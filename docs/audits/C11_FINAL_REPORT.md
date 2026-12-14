# C11 — Final report (evidence and provenance audit)

Target: SM-T225 / gta7lite, firmware T225XXSBEYE4, KernelSU Next. Date: 2026-12-13.

## Scope

C11 continued the C10 read-only static audit, focusing on documentation inconsistencies, firmware provenance, CSC identity, DTBO format research and evidence requirements. Read-only constraint maintained: no flashing, Odin, partition/PIT writes, bootloader changes, AVB bypass, boot.img generation, flashable ZIP, or new kernel compilation.

## C11 reports

| Report | Status |
|---|---|
| C11_RECOVERY_BOUNDARY_CORRECTION.md | PASS (correction recorded; boot/recovery boundary maps from C10 reused) |
| C11_FIRMWARE_PROVENANCE.md | PARTIAL (AP components verified; external authenticity and BL/CP/CSC unverified) |
| C11_CSC_CONSISTENCY.md | PARTIAL (naming-level only) |
| C11_SIGNERVER02_RESEARCH.md | BLOCKED (no public spec found in available sources; signature unvalidated) |
| C11_AVB_TRUST_REQUIREMENTS.md | BLOCKED (external trust anchor unknown) |
| C11_DEVICE_EVIDENCE_CHECKLIST.md | BLOCKED (no target device) |
| C11_BUILD_QUALITY_REVIEW.md | PARTIAL (static review; duplicate exports recorded) |
| C11_FINAL_REPORT.md | this report |

Plus the pre-existing `C11-T225-AVB-BOOTCHAIN-EVIDENCE-Matrix.md` in `docs/audits/` (not created by this audit).

## Gate summary

| Gate | Status | Basis |
|---|---|---|
| AP identity | PASS | Size 5,915,494,525; SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`; TAR.MD5 internal consistency PASS |
| AP authenticity | BLOCKED | No trusted Samsung source; unofficial mirrors not treated as authoritative |
| Target OS identity | PASS | Ext4 readback (SM-T225 / gta7lite / Android 14 / MT6765) |
| CSC identity | PARTIAL | SKZ from AP naming only; BL/CP/CSC not re-verified |
| DTBO payload identity | PASS | Sole entry byte-identical to CI overlay |
| DTBO trailer / selection | BLOCKED | Signature unvalidated; no selection rule; search unavailable |
| AVB internal consistency | PASS | Header hashes, RSA-4096 (embedded key), salted hashes, five dm-verity roots MATCH |
| AVB trust anchor | BLOCKED | No Samsung OEM cert/chain or device record |
| Boot/recovery boundaries | PASS | Full region maps; recovery boundary correction applied (full 38,797,312 B vs AVB image_size 29,616,656 B; 9,180,656 B outside AVB coverage) |
| Kernel config parity | PASS | Only the six `CONFIG_KSU*` options differ from CI config |
| Kernel build reproducibility / ABI | PASS (static) | Recorded CI runs; duplicate exports recorded (see C11_BUILD_QUALITY_REVIEW.md) |
| Restore readiness | BLOCKED | No restore exercised |
| Modified boot acceptance | BLOCKED | No signed custom boot |
| Runtime / KernelSU manager / module loading | NOT TESTED | No target device |

## Unresolved blockers

1. No trusted Samsung source for the BEYE4 AP (external authenticity).
2. BL/CP/CSC files not accessible; recorded sizes/hashes only.
3. SignerVer02 spec not found in available public sources; trailer signature unvalidated.
4. No Samsung OEM AVB trust anchor / device verified-boot record.
5. DTBO selection rule not found (entry id/rev/custom all zero).
6. No SM-T225 device for runtime and device evidence.

## Final decision

**HOLD.** Not READY FOR NEXT AUDIT and no `READY TO FLASH` label is assigned.
