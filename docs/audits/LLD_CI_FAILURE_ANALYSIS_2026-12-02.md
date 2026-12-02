# LLD validation CI failure analysis — 2026-12-02

## Earlier failed runs

### Run 46882248767 (commit 97b26107)

The run downloaded and verified pinned AOSP Clang r383902 (LLD 11.0.1), completed static checks, then failed during the kernel build. The decisive error was a malformed linker path caused by two `MAKEFLAGS` assignments joined by literal backslash-n text. This was a CI environment-encoding defect, not a kernel source/compiler diagnostic.

### Run 46882388242 (commit cbc77a1)

Clang archive extraction failed with `gzip: stdin: unexpected end of file` and `tar: Unexpected EOF in archive`. The download was truncated and the workflow did not previously enforce the known-good archive SHA-256 before extraction.

### Run #278 (run 46888851281)

- Commit: `e38cafc016f9fc8deecbf10bf2dacd1316155651`
- The pinned archive passed SHA-256 validation (`f598f1ecc1421ecde2195d6164bba200460a3271b45e2144c65639ddfa31c396`), but its executables were located directly under `toolchain/bin/`, not the nested path incorrectly assumed by the workflow.
- Corrective commit: `bd842f01d5ed6d5bd0373311afa49b957305cf32`. The workflow now uses `toolchain/bin/{clang,clang++,ld.lld}` as canonical and creates compatibility symlinks for Samsung's nested Kbuild probe path.

## Successful LLD validation — run #279

- Run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46892693008
- Branch: `work/t225-beye4-lld-validation`
- Commit: `bd842f01d5ed6d5bd0373311afa49b957305cf32`
- Job: `compile-ksu-kernel`, conclusion: **success**
- All 33 main workflow steps completed successfully, including the stock-config ABI control, KernelSU build, CRC comparison, offline Image/DTB/module preflight, linker audit, deterministic kheaders audit, artifact upload, and permanent text-evidence archive.
- Artifact: `t225-beye4-kernelsu-compile-only`, ID `15615106133`, size 19,454,380 bytes.
- Artifact SHA-256: `d879b0e47da596a5a42104ee489b291ae876c7b1f8e8fe5ad880fa16e5c63f1e`.
- Pinned AOSP Clang archive SHA-256: `f598f1ecc1421ecde2195d6164bba200460a3271b45e2144c65639ddfa31c396`.
- Toolchain reports Clang r383902 / LLD 11.0.1.
- KernelSU config records `CONFIG_LD_IS_LLD=y`; `lld-selection.txt` records the absolute `toolchain/bin/ld.lld` path selected by Kbuild.
- The archived generated `source/out/.vmlinux.cmd` records the final vmlinux command as `/bin/bash ../scripts/link-vmlinux.sh <absolute toolchain/bin/ld.lld path> ...`. The build log records `LD vmlinux`. This is direct evidence the final vmlinux link used LLD, not GNU ld.
- `Module.symvers` and `Module.symvers-stock-baseline` are byte-identical. Both SHA-256 values are `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`; 12,601 rows and 12,601 unique exported symbol names.
- Stock and KernelSU `module_layout` symbol-type files are byte-identical; SHA-256 `2d80e892f1eca3004667feb3306b93565ea1bf9dc96bbc624f3e1b59710f1e30`.
- Stock-vs-KernelSU config parity: six KernelSU-only option differences; zero unexpected non-KSU changes.
- Kernel image: `Image.gz`, gzip integrity PASS; ARM64 Image magic PASS; release `4.19.191-28847731-abT225XXSBEYE4`; SHA-256 `16397d7f918c31735d5bdaa5782570945b2995695dc9234dcec7f0679df6415c`.
- DTB: `mt8768t_gta7lite_eur_open_00.dtb`, SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.
- Nine ARM64 modules passed ELF machine and vermagic preflight. This is static/offline preflight only; runtime module loading was not tested.
- Embedded `CONFIG_IKHEADERS` archive passed normalized timestamp/ownership audit; 8,798 entries.
- Three duplicate-export warnings remain: `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`. The same three warnings appear in the stock-config control log, so they are not introduced by KernelSU. They remain a vendor-tree issue to investigate separately.
- The ELF program-header report includes an RWX load segment. The archived ARM64 source audit confirms `CONFIG_STRICT_KERNEL_RWX=y` and that the kernel later calls `mark_rodata_ro()` to remap the rodata region read-only. This is source-level/runtime-init evidence, not proof of actual page permissions on a booted device; retain as an explicit runtime validation item.

## New AVB size gate — run #279 Image.gz

The new Image.gz is larger than the earlier #263 image used for the previous stock-boot reconstruction. Recomputing the same Android boot-v2 page-aligned layout with the already verified stock components gives:

- Page size: 2,048 bytes.
- Kernel Image.gz: 15,869,344 bytes.
- Kernel offset: 2,048.
- Ramdisk offset: 15,872,000; stock ramdisk size: 1,480,439 bytes.
- Base-DTB offset: 17,352,704; stock base-DTB size: 407,377 bytes.
- Page-aligned end of header/kernel/ramdisk/base-DTB content: 17,760,256 bytes.
- Previously parsed stock AVB boot descriptor coverage: 17,734,160 bytes.
- Preliminary overrun: 26,096 bytes.

This arithmetic uses the previously verified stock boot-v2 page layout and unchanged stock ramdisk/base-DTB sizes. It is a hard size incompatibility with the stock descriptor coverage as currently understood; it is not a substitute for rebuilding and verifying a complete AVB image. Do not attempt to truncate components or reuse the stock descriptor. A newly authorized signing/AVB strategy and complete chain validation would be required before any installable image could be considered.

## Safety and scope

This is a successful **compile-only LLD build**, not a device boot test. The modified kernel image has not been shown to satisfy the stock AVB boot descriptor; the previous reconstructed boot candidate also had a digest mismatch. The current larger Image.gz preliminarily exceeds the parsed stock descriptor coverage by 26,096 bytes. Bootloader acceptance, full AVB chain compatibility, recovery/restore readiness, and runtime validation remain unresolved. **Do not flash this artifact.** The successful CI result does not authorize installation.
