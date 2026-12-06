# C72 — AVB, recovery, and release-gate evidence synthesis

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Base: C71 exact Build #350 MT6359 Kconfig provenance audit  
Scope: read-only synthesis of existing repository evidence. No boot image was assembled, no device was connected, and no partition or boot-chain operation was performed.

## Disposition

**HOLD / NO-GO — DO NOT FLASH.**

The project has reproducible source/configuration and compile-only evidence, but it does not have an authenticated candidate boot image, demonstrated acceptance by the exact Samsung bootloader, a validated recovery path for a modified candidate, or runtime results on the target tablet.

This report does not attempt to solve AVB by disabling, bypassing, or weakening verification. It records the evidence boundary and the independent proof still required.

## Evidence reviewed

1. `README.md` on the C71 branch: explicitly describes the project as read-only research and compile validation; the modified payload does not match the stock signed AVB boot descriptor; no signed or installable package is approved.
2. `docs/audits/T225_RELEASE_GATES_2026-12-05.md`: latest documented release-gate matrix for Build #310.
3. `docs/audits/T225_REAL_PIT_GEOMETRY_2026-12-03.md`: read-only parsing of the actual supplied CSC PIT and integrity checks.
4. `docs/build-reports/BUILD309_POSTBUILD_AUDIT_2026-12-03.md`: prior build audit documenting that no boot.img was assembled and the previously established stock AVB digest mismatch remains unresolved.
5. C71 Build #350 artifact audit: MT6359 Kconfig/module provenance is resolved, but it does not supply AVB, recovery, or runtime evidence.

## Gate-by-gate assessment

| Gate | Current evidence | C72 assessment |
|---|---|---|
| Source identity and target configuration | Samsung OSRC base and T225 BEYE4 delta are hash-pinned; target identity is SM-T225 / T225XXSBEYE4 | PASS for source/configuration scope only |
| Compile and static kernel checks | Build #310 succeeded; ARM64 Image.gz, release string, ABI, config parity, module vermagic, DTB/DTBO and embedded headers passed their documented static checks | PASS — compile-only |
| Stock firmware archive integrity | Download.7z, CSC TAR.MD5 footer, and extracted PIT hashes are recorded; CSC footer MD5 matches the TAR payload | PASS — archive integrity only |
| PIT partition geometry | Actual PIT contains 56 entries; BOOT and RECOVERY sizes cross-check against stock image lengths; VBMETA-family entries are 64 KiB | PASS WITH SCOPE LIMIT — geometry only |
| Candidate boot-image identity | Build #310 contains Image.gz, DTB, modules and evidence; it does not contain a rebuilt boot.img | BLOCKED — no exact candidate boot image to assess |
| AVB descriptor acceptance | Existing reports state the modified payload does not match the stock signed AVB boot descriptor | BLOCKED |
| Legitimate verification/signing route | No Samsung signing key or verified, device-compatible custom-key enrollment/acceptance path is established in the reviewed evidence | BLOCKED / NOT ESTABLISHED |
| Samsung bootloader acceptance | Bootloader is reported unlocked, but no test or authoritative evidence proves acceptance of this exact modified candidate on this firmware | UNKNOWN / BLOCKED |
| Boot-chain dependency map | Release-gate report requires the exact relationship among boot, DTBO, vbmeta, vbmeta_system and vbmeta_vendor to be established | OPEN — not demonstrated by current evidence |
| Recovery image identity | Stock recovery length is cross-checked against PIT geometry | PARTIAL — image identity/geometry does not prove a usable recovery procedure |
| Candidate-specific recovery/rollback | No tested recovery procedure for this exact modified candidate is documented | NOT VALIDATED |
| Runtime compatibility | No candidate boot, module load, suspend/resume, LTE, Wi-Fi, camera, audio, charging, touch or thermal validation on the tablet | NOT TESTED |
| Installable release artifact | No rebuilt boot.img, authenticated image, or approved installer exists in the compile-only artifact | NOT APPROVED |

## Important interpretation limits

### PIT is not AVB

The actual PIT audit is valuable evidence for the supplied firmware's partition geometry. It records BOOT as 32 MiB, RECOVERY as 37 MiB, and VBMETA, VBMETA_SYSTEM, and VBMETA_VENDOR as 64 KiB each. It explicitly does not establish AVB acceptance or the meaning of opaque trailing PIT bytes.

### Unlocked bootloader is not candidate acceptance

The reported unlocked state is not evidence that the exact modified image will be accepted by the tablet's Samsung boot chain. No acceptance result for a candidate image is present.

### A stock recovery image is not a tested rollback plan

A stock recovery payload and matching partition size do not prove that a particular modified candidate can be recovered safely. No candidate-specific recovery rehearsal, verified rollback evidence, or tested return-to-stock result is recorded.

### Compile success is not boot success

Build #310's checks are static and build-time checks. The output is not an installable package and must not be relabeled as one. The C71 MT6359 provenance result is independent of these release blockers.

## Evidence required before changing HOLD

The following are acceptance criteria, not instructions to perform device modifications:

1. A complete, independently reviewed description of the exact stock boot chain and its relevant AVB descriptors/relationships for T225XXSBEYE4.
2. A legitimate verification/signing and bootloader-acceptance path supported by authoritative, device-specific evidence; no assumption that an unlocked state makes a descriptor mismatch acceptable.
3. A fully identified candidate artifact with reproducible provenance and integrity metadata, assessed without bypassing verification.
4. An independently validated recovery and rollback plan for the exact target and candidate, supported by evidence that does not depend on assuming the candidate boots.
5. Runtime validation on the exact SM-T225 / T225XXSBEYE4 device, covering boot, core hardware, connectivity, power management and stability.
6. A release record that clearly separates source snapshots, compile-only artifacts, runtime-tested artifacts and any legitimately authenticated release.

Until each applicable gate has evidence, the disposition remains HOLD / NO-GO.

## Next safe work

Continue with static evidence reconciliation only: verify that the release-gate matrix, README, and individual audit reports use consistent terminology and do not imply that PIT geometry, an unlocked bootloader, or compile success resolves AVB or recovery. Any future candidate-specific AVB/recovery assessment must be based on independently supplied, authoritative evidence; do not generate or publish a flashable package as a substitute.

## Final result

**C72: PASS — evidence synthesis completed.** This is a documentation/audit pass, not an AVB or recovery pass.

**Overall project: HOLD / NO-GO. No bootable, authenticated, recovery-validated, or installable KernelSU Next release is established.**
