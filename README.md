# Samsung Galaxy Tab A7 Lite LTE — SM-T225 KernelSU Next

Read-only research and compile-validation project for the Samsung Galaxy Tab A7 Lite LTE (`SM-T225`, `gta7lite`), firmware `T225XXSBEYE4`, Android 14, MediaTek MT6765, Linux 4.19.191.

## Current status

**HOLD — DO NOT FLASH.**

The latest confirmed compile-only kernel build is GitHub Actions run [#313](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47557314652), completed successfully on 2026-12-05. All 34 steps passed. The artifact is `t225-beye4-kernelsu-compile-only` (35,268,956 bytes; SHA-256 `8a6fea101789a64d6d55780658d3037e2367b63823e0d532561bbcce013b7416`).

Build #313 passed the recorded static checks: ARM64 Image.gz integrity/header/release, stock-vs-KernelSU config parity, module ABI (12,601 exports; no missing symbols or CRC mismatches), nine module ELF/vermagic checks, DTBO structure, and embedded kernel-header archive validation. The exact stock vendor module comparison is documented in the Build #313 post-build report: only `trace_mmstat.ko` overlaps the ten-module stock vendor set. Keep the stock vendor module set unchanged; the other eight generated modules are compile outputs, not an approved replacement bundle.

The artifact contains compile outputs and evidence only. No rebuilt boot image, Samsung-authenticated candidate, flashable installer, or runtime-tested kernel has been produced. The stock AVB baseline does not authenticate modified kernel bytes. Samsung bootloader acceptance and device runtime remain unproven.

## Release gates and evidence

- Current Build #313 release matrix: [T225_RELEASE_GATES_BUILD313_2026-12-05.md](docs/audits/T225_RELEASE_GATES_BUILD313_2026-12-05.md)
- Build #313 post-build evidence: [T225_BUILD313_POSTBUILD_AUDIT_2026-12-05.md](docs/audits/T225_BUILD313_POSTBUILD_AUDIT_2026-12-05.md)
- Stock boot-chain input inventory and missing vbmeta_vendor input: [T225_BOOT_CHAIN_INPUT_INVENTORY_2026-12-05.md](docs/audits/T225_BOOT_CHAIN_INPUT_INVENTORY_2026-12-05.md)\n- Real SM-T225 PIT geometry and limitations: [T225_REAL_PIT_GEOMETRY_2026-12-03.md](docs/audits/T225_REAL_PIT_GEOMETRY_2026-12-03.md)

## Active development

The working kernel branch is `work/t225-beye4-lld-validation`. It is based on pinned Samsung OSRC source inputs and the T225 BEYE4 device-specific delta. The build workflow records source and toolchain provenance.

## Safety boundary

- No partition writes, device flashing, or bootloader changes are performed by CI.
- Compile success is not runtime validation.
- PIT geometry is not AVB authentication.
- Do not flash a modified kernel until the exact boot chain, legitimate verification/signing path, recovery path, and runtime stability are independently established.
