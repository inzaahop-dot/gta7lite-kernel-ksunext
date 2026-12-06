# C22 — Build #350 stock-control and KernelSU comparison

Date: 2026-12-06

## Scope and provenance

- Workflow: T225 BEYE4 KernelSU Next compile-only test
- Run: #350 / `47676527213`
- Commit: `733a3a6008bb43b3297a422a54f5b2abf3a02de9`
- Result: workflow completed successfully; all build and evidence steps passed.
- Artifact: `t225-beye4-kernelsu-compile-only`, ID `16000666249`, 47,125,065 bytes.
- Artifact SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`
- Artifact contains 215 files.

This is compile-only and static evidence. The stock-config control is built from the workflow-prepared Samsung OSRC source tree, including workflow-only Kconfig normalization and the MediaTek clock-table lifetime adjustment. It is not a byte-for-byte pristine Samsung source rebuild. No tablet runtime test is represented.

## Reproducible outputs

KernelSU build outputs:

| Output | SHA-256 |
|---|---|
| `Image.gz` | `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9` |
| Target BEYE4 DTB | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |
| `Module.symvers` | `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b` |
| `vmlinux` | `7b177f60a06b86b10a144b90ce8b21febd5af8f6958796c006c9baa7897d18ae` |

The Image.gz, DTB, Module.symvers and vmlinux hashes match the previously audited Build #346 / Run #349 outputs. Build #350 therefore reproduces the same primary KernelSU kernel outputs despite the new stock-control evidence.

## Stock-control comparison

- Stock-config ABI control completed with `CONFIG_KSU=n`.
- KernelSU build completed with `CONFIG_KSU=y` and `CONFIG_KSU_MANUAL_HOOK=y`.
- The normalized stock-control versus KernelSU configuration comparison reports exactly six KSU-related changes and zero unexpected non-KSU changes.
- Both Module.symvers files contain 12,601 unique exports.
- Missing stock exports: 0.
- Shared symbol CRC mismatches: 0.
- Conflicting duplicate names in Module.symvers: 0.
- KernelSU-only exports: 0.
- The stock-control and KernelSU Module.symvers SHA-256 values are identical.
- The `module_layout` symbol CRC is `0xa6405d15` in the stock control.

The separate comparison against the tablet's captured `/proc/config.gz` reports a `CONFIG_TOOLS_SUPPORT_RELR` difference. This is the previously documented Kbuild tool-detection/config-parity issue; this run still does not establish that RELR packing is enabled or used.

## Image size and ELF sections

Both gzip streams passed integrity checks. Compared with the workflow-prepared stock-config control, the KernelSU image is:

- +59,026 bytes compressed (`Image.gz`)
- +196,608 bytes decompressed (`Image`)

The section-content audit records differences in `__modver` and `.rodata`; these are descriptive comparisons, not proof of a defect. The stock control is not a pristine Samsung rebuild, so do not interpret this as a clean source-only attribution.

## KernelSU static symbol audit

- Final ELF: ELF64 little-endian AArch64 EXEC.
- Defined `ksu_*` symbols: 260.
- Undefined `ksu_*` symbols: 0.
- Seven selected manual-hook symbols are present.
- This proves static linkage visibility only, not runtime initialization or successful Manager communication.

## Module and PMIC findings — release blocker remains

Nine ARM64 modules were produced and passed ELF machine and exact kernel-vermagic checks. This is not a runtime module-load test and does not make the modules a validated replacement for the tablet's stock vendor modules.

The build log emits three duplicate-export warnings:

- `tpd_get_boot_mode` — `vmlinux` and `mt6359_battery.ko`
- `accdet_read_audio_res` — `vmlinux` and `mt6359-accdet.ko`
- `accdet_late_init` — `vmlinux` and `mt6359-accdet.ko`

The duplicate CRCs match, but the duplicate exports remain unsafe. Prior Samsung module-loader source audit found that re-exporting a name already exported by the kernel is rejected. The generated MT6359 modules are not part of the audited stock vendor module set/load manifest. Do not load or package these modules as target modules. The current workflow still compiles them because the generated config selects `CONFIG_BATTERY_MT6359=m` and `CONFIG_SND_SOC_MT6359_ACCDET=m`, while the target board evidence identifies MT6357. This configuration/module selection requires a separate target-specific resolution before release.

## Gate decision

**HOLD — compile-only success, not device-ready.**

Remaining blockers include:
1. No runtime boot or KernelSU Manager validation on the exact SM-T225 BEYE4 tablet.
2. Samsung AVB/signature acceptance for a modified boot image remains unresolved; no authenticated custom-key acceptance path is proven.
3. MT6359 module selection and duplicate-export warnings remain unresolved; generated modules are not approved for deployment.
4. RELR Kconfig tool-detection parity A/B remains open.
5. DTBO, SIM/modem EINT semantics and other hardware runtime behavior remain offline-only or unresolved.

No flashing, partition writes, AVB bypass, or deployment package is authorized by this report.
