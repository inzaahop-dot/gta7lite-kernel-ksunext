# Samsung Galaxy Tab A7 Lite LTE — SM-T225 KernelSU Next

Read-only research and compile-validation project for the Samsung Galaxy Tab A7 Lite LTE (`SM-T225`, `gta7lite`), firmware `T225XXSBEYE4`, Android 14, MediaTek MT6765, Linux 4.19.191.

## Current status

**HOLD — DO NOT FLASH.**

The project has successful compile-only KernelSU integration builds and static audits, but no approved installable package. The latest corrected matched-build ELF audit is GitHub Actions run [#378](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49351475408), completed on 2026-12-14. It compared a workflow-prepared compatibility-only control with the KernelSU build: all 18 PT_LOAD permission-flag sets matched, including an RWE .text segment in both. This is static ELF evidence, not runtime page-table measurement or boot validation.

Run #378 evidence artifact:
- Artifact ID: `16797962870`
- Size: `63,001,201` bytes
- SHA-256: `1aab3c6e5dec1f1dab3038b35ddbf2c5e79c9e051418364f0f3e5b6ed76418f1`
- Commit: `7293a416cc279996724351dd217d862418815d90`

Earlier build [#310](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47496650669) remains a documented compile-only baseline with its own artifact and module/DTBO audits; it is not the latest project evidence.

No candidate has been boot-tested on the tablet. The modified boot payload does not match the stock signed AVB boot descriptor. A Samsung-compatible signing/acceptance route and an independently validated recovery route have not been established. No Samsung-signed image, rebuilt boot package, or flashable installer is approved.

## Project release gates and latest audit

The detailed gate matrix remains in [T225_RELEASE_GATES_2026-12-05.md](docs/audits/T225_RELEASE_GATES_2026-12-05.md). The latest consolidated static AVB and release-gate review is [C56–C60 Static Release-Gate Audit](docs/audits/C56_C60_STATIC_RELEASE_GATE_AUDIT.md). It records the inspected stock AVB descriptors, the unresolved `vbmeta_vendor` role, kernel AVB/dm-verity config facts, artifact boundaries, provenance limits and the overall HOLD decision.

The latest documentation/evidence reconciliation is [C61–C65 Documentation and Evidence Consistency Audit](docs/audits/C61_C65_DOCUMENTATION_EVIDENCE_CONSISTENCY.md). Historical reports remain dated snapshots; consult the later C-series reports for subsequent evidence and corrections.

The subsequent [C66–C70 C104 hook compile-readiness re-audit](docs/audits/C66_C70_C104_HOOK_COMPILE_READINESS_REAUDIT.md) found that C104's artifact checks did not compile the changed sources, identified an undeclared `fd` reference in the `newfstatat` hook patch, and found an `execveat` argv-wrapper mismatch affecting the native/compat argument bridge. C104 is therefore not compile-ready; this does not invalidate the separate #378 compile-only artifact, but the C104 manual-hook patch set needs a reviewed correction and real compile/link checks.

## Verified firmware evidence

- The original `Download.7z` archive SHA-256 was verified as `e7faa0898e3c7612a2fc4c9323d5cd56d81f39b80927cd3d2440a93c29f87399`.
- The CSC TAR.MD5 member's appended MD5 footer was verified against the exact TAR payload.
- The real `GTA7LITE_EUR_OPEN.pit` was extracted and its SHA-256 verified.
- PIT geometry and its limitations are documented in [the real PIT audit](docs/audits/T225_REAL_PIT_GEOMETRY_2026-12-03.md).

## Active development

The working kernel branch is `work/t225-beye4-lld-validation`. It is based on Samsung OSRC source inputs and the T225 BEYE4 device-specific delta. The source and toolchain inputs are hash-pinned in the build workflow.

The PIT parser and regression tests are maintained in `tools/samsung-pit-audit.py` and `tests/test_samsung_pit_audit.py`. They parse PIT structure without inferring partition capacity from raw fields and validate the actual Samsung CSC TAR.MD5 footer format.

## Safety boundary

- No partition writes, device flashing, or bootloader changes are performed by CI.
- Compile success is not runtime validation.
- PIT geometry is not AVB authentication.
- AVB verification must not be bypassed.
- No candidate is approved for installation until the exact trust chain, legitimate verification/acceptance path, independently validated recovery path and runtime stability are established.
