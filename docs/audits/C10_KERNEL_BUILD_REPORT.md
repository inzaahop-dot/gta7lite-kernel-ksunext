# C10 — Kernel source and build audit

Date: 2026-12-13
Target: SM-T225 / gta7lite, T225XXSBEYE4, MT6765, Linux 4.19.191, ARM64.
Inputs: CI artifacts under `ci/` (Image.gz, vmlinux program headers, Module.symvers, kernel-config, DTBO, audits), workflow `.github/workflows/t225-beye4-kernelsu-compile-test.yml`, CI evidence files in `docs/audits/` (C16, C17, C18, C94, C95, C96).

## 1. KernelSU Next pin and integration (unchanged)

- Pinned KernelSU Next commit: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a` (recorded in `ci/kernelsu-source-commit.txt`).
- Manager target: KernelSU Next Stable 3.4.2, build 33355, UAPI 5.
- The pinned source declares UAPI 6; the build applies the documented compatibility patch: UAPI version set to 5, `EVENT_SERVICES` added to the dispatch, UAPI-6 preinit disabled by default, and the Linux 4.19 `put_seccomp_filter()` legacy path kept (no `filter_count` field injection into `struct seccomp`).
- No change was made to the existing KernelSU Next integration during this audit; the pinned commit and the compatibility patches are the recorded, existing state.

## 2. Toolchain

- AOSP Clang r383902 (Gitiles commit `0e9e7035bf8ad42437c6156c5950eab13655b26c`).
- ld.lld selected via `MAKEFLAGS=LD=…`.
- Cross binutils from the runner.

## 3. Kernel release and config

- Kernel release (LOCALVERSION unchanged, explicit release set): `4.19.191-28847731-abT225XXSBEYE4`.
- Config parity vs stock device config: exactly six KSU options differ, zero non-KSU differences:
  `CONFIG_KSU=y`, `CONFIG_KSU_ALLOWLIST_WORKAROUND=n`, `CONFIG_KSU_DEBUG=n`, `CONFIG_KSU_DISABLE_MANAGER=n`, `CONFIG_KSU_DISABLE_POLICY=n`, `CONFIG_KSU_MANUAL_HOOK=y`.

## 4. Build outputs

- `Image.gz` SHA-256 `23b46ba318c6f96c4a394223492ab1267e8a4d5f9dd950ed5d28655dfb5133dc`.
- DTBO `mt8768t_gta7lite_eur_open_00.dtb` SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` (byte-identical to the AP DTBO entry).
- `Module.symvers` SHA-256 `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`, 12,601 symbol rows; byte-identical to the CI stock-config baseline.
- Image header audit: gzip integrity PASS; ARM64 Image magic at offset 0x38; release string matches; decompressed size 32,651,264; text offset 0x80000.

## 5. Modules

- 9 build modules (modules.order / modules-list); all AArch64.
- duplicate-export warnings: 3 ( `tpd_get_boot_mode` in `mt6359_battery.ko`; `accdet_read_audio_res`, `accdet_late_init` in `mt6359-accdet.ko`); duplicate provider audit recorded in `ci/duplicate-export-provider-audit.txt`.
- vmlinux program headers: one LOAD segment carries RWE flags (offset `0x10800`, FileSiz `0x111cd98`) — recorded, not changed.

## 6. Reproducibility

Recorded CI evidence (Build #346 / Run #349, pre-existing docs C17) shows identical vmlinux SHA-256 `7b177f60a06b86b10a144b90ce8b21febd5af8a6958796c006c9baa7897d18ae` and identical `Image.gz`, DTBO, and Module.symvers hashes.
C10 did not re-run the compile-only CI in this audit; the existing integration was preserved without modification.

## 7. DTBO overlay audit

The build DTBO decompiles with dtc, is classified as a Samsung overlay (61 root overlay fragments, 9 nested local-fixup records), not a standalone base DTB.

## Limits

Compile-only CI success is not a boot, module-load, or installation proof; no KernelSU manager operation or runtime module loading was tested.
