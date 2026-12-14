# C38 — DTBO audit reconciliation (BUILD #309 / #310)

**Status:** STATIC DTBO CHECKS PASS; REGIONAL LABEL NOT A FAILURE; RUNTIME NOT TESTED  
**Target:** Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite, live CSC SKZ  
**Firmware:** T225XXSBEYE4, Android 14, MT6765, Linux 4.19.191  
**Supersedes:** C37 interpretations that treated the EUR label or MT8768T compatible string alone as unresolved incompatibility.

## 1. Reason for reconciliation

C37 carried forward DTBO provenance questions but did not adequately account for earlier build audits. The repository's BUILD309 post-build audit and the 2026-12-05 release-gate report already record successful static DTBO checks. This report reconciles those findings; it does not claim a new device test or a new extraction.

## 2. Earlier evidence

### BUILD309 post-build audit (2026-12-03)

The report records:

- DTBO overlay static audit **PASS**.
- Decompilation and Samsung/MT8768T compatibility checks passed.
- 61 root fragments, nine nested local-fixup records, overlay fixups and symbols were checked.
- The report explicitly says no device-side runtime test was performed.

Source: `docs/build-reports/BUILD309_POSTBUILD_AUDIT_2026-12-03.md`.

### T225 release gates / BUILD310 (2026-12-05)

The release-gate matrix records **DTB / DTBO static checks: PASS — BUILD #310**:

- Compiled target DTB archived.
- DTBO overlay decompiles.
- 61 root fragments and nine nested local-fixup fragment records.
- Expected Samsung/MT8768T compatibles, fixups and symbols.
- No device-side application tested.

Source: `docs/audits/T225_RELEASE_GATES_2026-12-05.md`.

## 3. Interpretation of EUR OPEN 00 and SKZ

The DTBO payload carries the compatible label `Samsung,Tab-A7-Lite EUR OPEN 00`. The user clarified that EUR OPEN 00 comes from the selected `.defconfig`/available build configuration, and that a separate SKZ-labelled configuration was not found.

Therefore:

- The EUR OPEN 00 string is recorded as build/configuration provenance.
- The absence of a discovered SKZ-labelled `.defconfig` is not proof that the overlay is incompatible with the live SKZ device.
- The label difference alone must not be reported as a demonstrated regional incompatibility.
- No authoritative Samsung mapping proving equivalence of every regional hardware variant has been produced; do not overstate this as a universal regional-equivalence proof.

**Reconciled result:** regional mismatch is **NOT ESTABLISHED**; it is not a failing static gate.

## 4. Interpretation of the MT8768T / MT6765 labels

C37 noted the overlay compatible string `Mediatek,MT8768T` and the stock base FDT root compatible `mediatek,MT6765`. That string-level difference was treated too cautiously without incorporating BUILD309 and BUILD310.

The earlier build audits explicitly record the expected Samsung/MT8768T compatibles and a passing static overlay audit, including fragment/fixup/symbol checks. For the scope of those recorded static checks, the result is **PASS**.

This does not independently establish a complete silicon/board identity mapping, nor does it demonstrate that every device peripheral is operational. It means the already completed static DTBO validation must be retained as PASS rather than downgraded to UNKNOWN solely because the two compatible strings differ.

## 5. Battery, charging and other platform functions

The static DTBO PASS is relevant to the device-tree description used by platform hardware support, including power-related device nodes where present. However, the cited BUILD309/BUILD310 reports explicitly do not claim device-side runtime validation.

Accordingly:

- Static DTBO/DTB checks: **PASS**.
- Battery reporting, charging, thermal behavior, suspend/resume and peripheral runtime behavior on this tablet: **NOT TESTED** by these reports.
- No claim is made that a live battery/charging test has passed.

## 6. Reconciled gate matrix

| Gate | Reconciled status | Scope |
|---|---|---|
| DTBO decompilation / structural parse | PASS | BUILD309 / BUILD310 |
| Samsung/MT8768T compatible and overlay static checks | PASS | BUILD309 / BUILD310 |
| 61 root fragments | PASS | BUILD309 / BUILD310 |
| Nine nested local-fixup records | PASS | BUILD309 / BUILD310 |
| Overlay fixups and symbols | PASS | BUILD309 / BUILD310 |
| EUR OPEN 00 vs live SKZ | NOT ESTABLISHED AS A FAILURE | Config label alone does not prove incompatibility |
| Live battery / charging / thermal validation | NOT TESTED | No runtime claim |
| Device-side DTBO application / boot | NOT TESTED | No device acceptance claim |

## 7. Overall project disposition

C38 corrects the DTBO static-audit interpretation only. It does not close unrelated release gates involving modified-boot AVB digest mismatch, Samsung bootloader acceptance, recovery validation, runtime stability, or an approved installable package.

**DTBO static checks: PASS. Overall KernelSU Next project: HOLD / NO-GO for installation.**

No flashing, partition modification, verification bypass, or device-side experiment is proposed or authorized by this report.
