# Build #263 artifact review — 2026-12-02

## Scope

This review re-opened the GitHub Actions artifact `t225-beye4-kernelsu-compile-only` from run [#263](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46844380080). It is a compile-only artifact, not a flashable package. Artifact ID: `15588538167`; ZIP SHA-256: `eaa743242509d34c8a8da85eccd503f03f6ef2d2312459a4fad49f7f92700d0c`.

## Confirmed from the downloaded artifact

- The workflow job completed successfully; all substantive build, ABI, DTBO, module-preflight, reproducibility, and upload steps completed successfully.
- Kernel release exactly matches stock BEYE4: `4.19.191-28847731-abT225XXSBEYE4`.
- KernelSU Next is pinned to legacy commit `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`; target manager is KernelSU Next Stable 3.4.2, build 33355, UAPI 5.
- Stock-config ABI control build completed with `CONFIG_KSU=n`; both stock-control and KSU builds report 12,601 exported symbols. There are zero missing stock exports and zero shared-symbol CRC mismatches.
- Stock and KSU `module_layout` symbol-type files are byte-identical; diff is empty.
- KSU configuration parity reports exactly six KSU-related option changes and zero unexpected non-KSU changes.
- Nine archived ARM64 modules have the exact expected kernel vermagic. This is a build/preflight check only; it does not establish that all device vendor modules load at runtime.
- DTBO audit identifies a Samsung overlay with 61 root fragments, nine nested local-fixup records, and passing compatible/revision/fixup/symbol checks.
- Embedded `CONFIG_IKHEADERS` archive contains 8,795 entries; timestamps and uid/gid metadata were normalized. Its SHA-256 is `efe1985a86138a323456cedb05a670ecc3a2fed0f0b1f3525308a61baab707f7`.

## Warning comparison from the two logs in the same artifact

A direct comparison of `kernel-build.log` and `stock-baseline-build.log` found:

- KernelSU build: 110 warning lines; 66 distinct warning texts.
- Stock-config control build: 116 warning lines; 72 distinct warning texts.
- All 66 warning texts present in the KSU build are also present in the stock-config control build.
- The six additional warning texts in the stock-config control log are host-side OpenSSL deprecation warnings from `scripts/extract-cert.c`.
- No warning text unique to the KSU build was found in this comparison.

This is stronger than the earlier warning-only review, but it is scoped to the two builds produced by this workflow and the exact warning-text normalization used here. It is not a claim that the source tree is warning-free.

## Items that remain open

- The artifact records three duplicate-export warnings: `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`, where built modules export symbols already present in `vmlinux`. These need an explicit policy decision/audit before treating the module set as distribution-ready.
- The artifact is explicitly compile-only. No device operation or runtime module loading was performed.
- The boot candidate still does not match the stock AVB boot descriptor; bootloader acceptance, end-to-end restore, and on-device KernelSU validation remain untested.
- The prior full AP and extracted `super` files were supplied historically, but their old attachment bytes are not mounted in this workspace. The five logical-partition hashtrees must not be marked PASS without reopening and checking those exact bytes.

## Decision

**HOLD — DO NOT FLASH.** Build #263 provides strong compile-time and static ABI evidence, but it does not establish AVB acceptance or device bootability.
