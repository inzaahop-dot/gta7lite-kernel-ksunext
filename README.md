# Samsung Galaxy Tab A7 Lite LTE — SM-T225 KernelSU Next

Read-only research and compile-validation project for the Samsung Galaxy Tab A7 Lite LTE (`SM-T225`, `gta7lite`), firmware `T225XXSBEYE4`, Android 14, MediaTek MT6765, Linux 4.19.191.

## Current status

**HOLD — DO NOT FLASH.**

The latest independently audited compile-only kernel build in the reviewed Build #310/#350 evidence set is GitHub Actions [run #350](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47676527213), completed successfully on 2026-12-06. Its artifact is `t225-beye4-kernelsu-compile-only` (47,125,065 bytes; SHA-256 `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`). The ARM64 `Image.gz` passed gzip/header/release checks; stock-vs-KernelSU ABI comparison passed for 12,601 exports with no missing symbols or CRC mismatches; nine ARM64 modules passed static vermagic checks; DTBO and base-overlay structural checks and deterministic embedded-kheaders checks passed. See [C73 — Build #350 baseline verification](docs/audits/C73-BUILD350-LATEST-COMPILE-BASELINE.md), [C75 — Build #350 module-set boundary](docs/audits/C75-BUILD350-MODULE-SET-BOUNDARY.md), [C76 — module/config provenance](docs/audits/C76-BUILD350-MODULE-CONFIG-PROVENANCE.md), and the [release-gate matrix](docs/audits/T225_RELEASE_GATES_2026-12-05.md).

Build #310 (2026-12-05) is an earlier successful compile-only baseline, superseded by #350 within the reviewed evidence set. The reviewed checks do not enumerate all historical GitHub Actions runs, so this wording does not claim that no later run exists. Neither artifact is an installable release. See [C74 — PR documentation integrity](docs/audits/C74-PR-DOCUMENTATION-INTEGRITY.md).

Build #350 contains `Image.gz`, a DTB, modules, and audit evidence, but no rebuilt `boot.img`, no Samsung-signed image, and no flashable installer. It is not boot-tested and does not prove Samsung bootloader acceptance.

The modified boot payload does not match the stock signed AVB boot descriptor. Samsung-specific acceptance and runtime behavior remain unproven. No approved flashable package is produced by this project.

## Project release gates

The gate-by-gate status is maintained in [T225_RELEASE_GATES_2026-12-05.md](docs/audits/T225_RELEASE_GATES_2026-12-05.md). It separates completed archive/compile checks from unresolved AVB, bootloader, runtime, and recovery requirements.

The latest consolidated AVB/recovery evidence assessment is [C72 — AVB, recovery, and release-gate synthesis](docs/audits/C72-AVB-RECOVERY-RELEASE-GATE-SYNTHESIS.md). C72 is a documentation pass only; it does not clear any blocked release gate.

The module relevance follow-up is documented in [C77](docs/audits/C77-BUILD350-MODULE-HARDWARE-RELEVANCE.md), [C78](docs/audits/C78-TARGET-DTB-MODULE-BINDING-EVIDENCE-GAP.md), and [C79](docs/audits/C79-BUILD350-DTB-MODULE-ALIAS-CROSSCHECK.md). C79 identifies the MediaTek MSDC target path and finds no target compatible match for the generated generic SDHCI, 8250 OF, or MT6359 outputs. [C80](docs/audits/C80-BUILD350-DUPLICATE-EXPORT-PROVENANCE.md) records the three duplicate-export warnings and matching CRCs; runtime module-loader behavior remains untested.

The follow-up configuration audits are [C81](docs/audits/C81-BUILD350-CONFIG-EVIDENCE-RECONCILIATION.md), [C82](docs/audits/C82-RELR-CONFIG-NORMALIZATION-RESOLUTION.md), and [C83](docs/audits/C83-BUILD350-STOCK-CONFIG-MODULE-PROVENANCE.md). C82 confirms that the generated build config loses `CONFIG_TOOLS_SUPPORT_RELR=y` from the checked-in stock config because the default GNU nm/objcopy capability probe fails, while the pinned LLVM tools pass. C83 confirms all nine generated module outputs are already selected as modules in the original stock config; this does not prove they are in the vendor load set or bound to target hardware. The six-option KSU parity result applies only to the normalized generated configs, not full parity with the checked-in stock config. [C85](docs/audits/C85-RELR-KBUILD-TOOL-RESOLUTION.md) and [C87](docs/audits/C87-RELR-KCONFIG-EVALUATION-CONTROLLED-COMPARISON.md) trace the discrepancy to Kconfig's `TOOLS_SUPPORT_RELR` probe, which evaluates the resolved `CC`, `LD`, `NM`, and `OBJCOPY` during `olddefconfig`. The successful diagnostic reuses the same resolved `LD` and changes only `NM`/`OBJCOPY`. [C88](docs/audits/C88-ISOLATED-RELR-CONFIG-COMPARISON-SCRIPT.md) adds an isolated two-arm audit helper. Its Bash syntax check passed in C90, and the mock-only functional test passed in C91, which also found and fixed an Arm A evidence-filename mismatch. These checks do not run the actual Samsung Kbuild; the real two-arm execution remains pending, so config parity remains PARTIAL. See [C90](docs/audits/C90-RELR-HELPER-CI-SYNTAX-VALIDATION.md) and [C91](docs/audits/C91-RELR-MOCK-FUNCTIONAL-TEST.md).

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
- A modified kernel must not be flashed until the exact boot chain, legitimate verification/signing path, recovery path, and runtime stability are independently established.
