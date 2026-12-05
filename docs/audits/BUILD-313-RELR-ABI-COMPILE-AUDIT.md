# Build #313 — RELR, ABI and compile audit

Date: 2026-12-05  
Workflow: [T225 BEYE4 KernelSU Next compile-only test](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47557314652)  
Run ID: `47557314652`  
Branch: `work/t225-beye4-lld-validation`  
Workflow commit: `c06c6b0cdb7e674641ae8568dfd4807dc3ea9e41`  
Conclusion: **SUCCESS**

## 1. RELR diagnostic

The probe was run after Kconfig preparation and completed successfully.

- Default Kbuild tool selection: `NM=aarch64-linux-gnu-nm`, `OBJCOPY=aarch64-linux-gnu-objcopy`
- Default tool probe exit: `1`
- Pinned LLVM tool probe exit: `0`
- Result: `LLVM_TOOLS_PASS_DEFAULT_TOOLS_FAIL`

This isolates the capability discrepancy to the selected NM/OBJCOPY pair in this probe. It does **not** establish that the production kernel image uses an incorrect relocation format. No production toolchain, linker, kernel config, or source setting was changed by this diagnostic. Do not force `CONFIG_TOOLS_SUPPORT_RELR` or replace production tools based on this probe alone; inspect the exact Kbuild variable flow and relocation sections before any such change.

## 2. Build and ABI results

- Stock-control build (KernelSU disabled): PASS.
- KernelSU Next build: PASS.
- Stock vs KernelSU config parity: 6 KSU-related option differences; **0 unexpected non-KSU changes**.
- `module_layout` type comparison: byte-identical; zero diff.
- Stock and KernelSU `Module.symvers`: 12,601 exported symbols each.
- Missing stock symbols: 0.
- Shared symbol CRC mismatches: 0.
- Conflicting duplicate names in either symvers set: 0.
- Final kernel release: `4.19.191-28847731-abT225XXSBEYE4`.
- Image gzip integrity and ARM64 Image magic: PASS.
- Nine archived modules: all AArch64 ELF and exact expected vermagic.
- DTBO audit: 61 root fragments, 9 nested local-fixup fragment records; Samsung/MT8768T compatible markers, hardware revision metadata, fixups and symbols passed.

## 3. Output identity

- `Image.gz` SHA-256: `bfbb2c90d18a9ee50c2351d794cab6acb3237bdc2c436f2860062d9aa812469d`
- DTB SHA-256: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`
- `Module.symvers` SHA-256: `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`
- KernelSU `Image.gz`: 15,869,254 bytes; decompressed image: 32,649,232 bytes.
- Compared with the workflow's stock-config control: +59,412 compressed bytes and +196,608 decompressed bytes.
- Artifact: `t225-beye4-kernelsu-compile-only`, 35,268,956 bytes.
- Artifact SHA-256 digest: `8a6fea101789a64d6d55780658d3037e2367b63823e0d532561bbcce013b7416`.
- Artifact retention expiry reported by GitHub: 2027-03-05.

The stock control is built from the workflow-prepared Samsung OSRC tree, not a pristine unmodified Samsung source rebuild.

## 4. Remaining warnings and limitations

Three duplicate-export warnings remain, also observed in the stock-control configuration:

- `tpd_get_boot_mode`: `vmlinux` and `mt6359_battery.ko`
- `accdet_read_audio_res`: `vmlinux` and `mt6359-accdet.ko`
- `accdet_late_init`: `vmlinux` and `mt6359-accdet.ko`

Their CRCs match, but that is not runtime proof that both providers can safely coexist. Do not remove PMIC options merely to silence these warnings.

This is a compile-only artifact and static evidence set. It is not a Samsung-signed boot image, a rebuilt stock `boot.img`, or a flashable installer. Successful compilation and static checks do not prove bootloader acceptance, AVB/signature compatibility, successful boot, module loading, or runtime hardware behavior.

## 5. Next safe work

1. Review the complete Build #313 evidence and compare it against the prior accepted baseline.
2. Trace the RELR probe's Kbuild `NM`/`OBJCOPY` selection without changing production configuration.
3. Resolve the three duplicate-export provider questions through source/config/init-path evidence.
4. Continue read-only compatibility and packaging audits; do not create a flashable package or attempt installation as part of this audit.

**Release gate: HOLD — DO NOT FLASH.**
