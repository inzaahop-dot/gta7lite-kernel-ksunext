# Feature Specification: KernelSU Next for Samsung Galaxy Tab A7 Lite LTE

**Feature branch:** `spec-kit/chatgpt-adoption`
**Status:** Draft — implementation and device validation are not authorized by this specification alone.

## 1. Objective

Maintain a device-specific Samsung 4.19.191 kernel build for the Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite) with KernelSU Next integrated, while retaining stock behavior and prioritizing boot stability and compatibility over performance modifications.

## 2. Baseline

- Device: Samsung Galaxy Tab A7 Lite LTE, SM-T225.
- Firmware baseline: T225XXSBEYE4, Android 14.
- Kernel baseline: Samsung/Linux 4.19.191.
- KernelSU Next source pin: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.
- Manager baseline noted in project history: v3.4.2 build 33355, UAPI 5.
- Toolchain and build configuration must be read from the actual workflow and recorded per run.

## 3. Scope

### In scope
- Verify exact source and firmware provenance.
- Integrate the pinned KernelSU Next revision using the established T225 build workflow.
- Preserve stock configuration and vendor-facing ABI.
- Verify public KernelSU feature IDs and UAPI behavior.
- Build reproducible compile-only artifacts and report hashes.
- Audit boot-image structure, payload capacity, and AVB consequences.
- Produce a clear readiness report separating compile success from device validation.

### Out of scope
- Overclocking, undervolting, thermal policy changes, or speculative gaming optimizations.
- Modifying unrelated firmware partitions.
- Disabling AVB, bypassing verified boot, or representing modified images as Samsung-signed.
- Automated flashing, bootloader unlocking, data wiping, or physical-device operations in CI.
- Declaring the build stable or flash-ready without device-level validation.

## 4. Functional requirements

- **FR-01:** The build must target only SM-T225 / gta7lite and the declared BEYE4 firmware baseline.
- **FR-02:** KernelSU Next must be pinned to the exact recorded commit.
- **FR-03:** The build must preserve the stock kernel configuration except for explicitly documented, required KernelSU changes.
- **FR-04:** Public feature IDs, UAPI expectations, and vendor ABI compatibility must be checked.
- **FR-05:** The build must produce an artifact manifest with source revision, toolchain, config identity, artifact size, and SHA-256.
- **FR-06:** Boot-image analysis must preserve and verify unchanged components and document any AVB digest/signature mismatch.
- **FR-07:** CI must remain compile/audit-only and must not perform device operations.
- **FR-08:** Reports must distinguish compile success, structural validation, AVB authentication, and actual device boot validation.

## 5. Non-functional requirements

- Stability and stock compatibility take priority over performance.
- Changes must be minimal, reviewable, and reversible.
- Repeated checks may be skipped only when a prior passing result is tied to the same inputs and source revision.
- No unsupported claim of bootability or install readiness is permitted.

## 6. Acceptance criteria

- [ ] Source and firmware identity are verified against the declared baseline.
- [ ] KernelSU Next pin and Manager/UAPI compatibility are recorded.
- [ ] Stock configuration and relevant ABI checks pass.
- [ ] Device-tree/DTBO compatibility checks pass.
- [ ] Reproducible compile completes and artifact hashes are recorded.
- [ ] Boot-image structure and payload capacity are independently verified.
- [ ] AVB effects are documented; no verification bypass is introduced.
- [ ] Device-level validation is completed separately before any stable/flash-ready claim.

## 7. Known status at specification creation

Previously reported CI run #175 passed the repository's compile and several static checks, producing a compile-only artifact. A structural boot-image candidate was also reported, but its digest does not match the stock AVB boot descriptor. There is no confirmed device boot test for that candidate.

These historical results must be rechecked against the current branch and exact artifact before being treated as release evidence. This specification does not upgrade their status.

## 8. Open questions

- Confirm the exact source-tree audit result for the current firmware baseline.
- Confirm whether the full firmware partition set and all chained AVB inputs are available for complete provenance checks.
- Define a safe, owner-controlled device validation procedure outside CI before any release decision.
