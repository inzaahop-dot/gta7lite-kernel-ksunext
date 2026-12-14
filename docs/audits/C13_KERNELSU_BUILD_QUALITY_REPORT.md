# C13 — KernelSU Next Build Quality Review

Date: 2026-12-14
Base commit: `1475147937fbd005848111f3408545d3229a3092`
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4.
Scope: review of already recorded artifacts only. No new build, no new CI run, no recompile.

## Purpose

Re-check the recorded KernelSU Next build facts (pin, UAPI patch, toolchain, outputs, symbols, modules, duplicate exports, RWE segment) and separate confirmed static data from warnings and unknown runtime properties.

## Sources

- `docs/audits/C10_KERNEL_BUILD_REPORT.md`.
- `docs/audits/C10_ABI_COMPLETE_REPORT.md`.
- `docs/audits/C11_BUILD_QUALITY_REVIEW.md`.
- `docs/audits/C10_FINAL_REPORT.md`.
- Recorded CI evidence files under `ci/` and out directories.

## Confirmed static facts

KernelSU Next pin: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a` (recorded in `ci/kernelsu-source-commit.txt`). Manager target: KernelSU Next Stable 3.4.2, build 33355, UAPI 5. The pinned source declares UAPI 6; the applied compatibility patch sets UAPI version to 5, adds `EVENT_SERVICES` to the dispatch, disables the UAPI-6 preinit by default, and keeps the Linux 4.19 `put_seccomp_filter()` legacy path (no `filter_count` field injection into `struct seccomp`).

Toolchain: AOSP Clang r383902 (Gitiles commit `0e9e7035bf8ad42437c6156c5950eab13655b26b`); ld.lld selected via `MAKEFLAGS=LD=…`; cross binutils from the runner.

Kernel release: `4.19.191-28847731-abT225XXSBEYE4`. Config parity: exactly six KSU options differ from the stock device config, zero non-KSU changes (`CONFIG_KSU=y`, `CONFIG_KSU_MANUAL_HOOK=y`, and four KSU options disabled).

Image.gz: SHA-256 `23b46ba318c6f96c4a394223492ab1267e8a4d5f9dd950ed5d28655dfb5133dc`. Decompressed size 32,651,264; ARM64 Image magic at offset 0x38; gzip integrity PASS.

DTBO overlay `mt8768t_gta7lite_eur_open_00.dtb`: SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`, byte-identical to the AP sole DTBO entry (37,357 B).

Module.symvers: SHA-256 `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`; 12,601 symbol rows; byte-identical to the CI stock-config baseline.

vmlinux: SHA-256 `7b177f60a06b86b10a144b90ce8b21febd5af8a6958796c006c9baa7897d18ae` (identical across recorded CI runs #346/#349).

Modules (build outputs): 9 modules, all AArch64; target vermagic `4.19.191-28847731-abT225XXSBEYE4 SMP preempt mod_unload modversions aarch64`.

AP vendor `.ko` set: 10 modules; 983 `__versions` entries; 909 CRC matches; 0 CRC mismatches; all present entries match CI `Module.symvers`; `module_layout=0xa6405d15` (per C10_ABI_COMPLETE_REPORT.md).

## Warnings (recorded, not changes made)

- 3 duplicate-export warnings: `tpd_get_boot_mode` (exported by vmlinux and by `drivers/power/supply/mt6359_battery.ko`); `accdet_read_audio_res` and `accdet_late_init` (exported by vmlinux and by `sound/soc/codecs/mt6359-accdet.ko`).
- vmlinux program headers: one LOAD segment has RWE flags (offset `0x10800`, FileSiz `0x111cd98`).
- No new build was performed in C13; these are recorded observations from previous phases.

## Unknown runtime properties

- Runtime module loading, manager operation, actual boot of the KernelSU Next build: NOT TESTED (no runtime data in this environment; host was TECNO LH7n in earlier phases).
- Compile-only CI success is not a boot, module-load, or installation proof.

## Result

**PARTIAL (build-quality static review: pin/UAPI patch/toolchain/config parity/output hashes/symbol checks PASS; duplicate exports and RWE LOAD recorded as warnings; runtime properties NOT TESTED).**

## Метод проверки
Повтор сверки записанных CI-артефактов (Image.gz, DTBO overlay, Module.symvers, vmlinux) и отчётов по символам/модулям; новые сборки не выполнялись.

## Ограничения
Статические данные — записанные CI-артефакты; новые сборки и CI-запуски не выполнялись; runtime-свойства не проверены.

## Оставшиеся вопросы
Runtime-загрузка модулей, manager operation, boot KernelSU Next build на планшете?

## Verified facts

- KernelSU Next pin `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`; manager target Stable 3.4.2 build 33355, UAPI 5; UAPI-5 patch applied.
- Toolchain AOSP Clang r383902; ld.lld selected.
- Image.gz sha256 `23b46ba318c6f96c4a394223492ab1267e8a4d5f9dd950ed5d28655dfb5133dc`; DTBO overlay sha256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`; Module.symvers sha256 `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`.
- Config parity: six KSU options only, zero non-KSU changes; 10 AP vendor .ko: 983 __versions entries, 0 CRC mismatches.
