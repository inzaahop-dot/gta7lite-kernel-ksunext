# SM-T225 BEYE4 — Build #313 post-build audit

Date: 2026-12-05  
Branch: `work/t225-beye4-lld-validation`  
Commit: `c06c6b0cdb7e674641ae8568dfd4807dc3ea9e41`  
Run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47557314652

## Disposition

**COMPILE / STATIC PREFLIGHT: PASS. DEVICE RELEASE: NOT ESTABLISHED.**

This report supersedes Build #310 as the latest successful compile-only result. It does not claim that a boot image was produced, authenticated, accepted by the bootloader, or tested on hardware.

## Build #313 evidence

- GitHub Actions run #313 completed successfully.
- All 34 job steps completed successfully.
- Artifact: `t225-beye4-kernelsu-compile-only`
- Artifact size: 35,268,956 bytes.
- Artifact SHA-256 (GitHub artifact digest): `8a6fea101789a64d6d55780658d3037e2367b63823e0d532561bbcce013b7416`
- Target: SM-T225 LTE / gta7lite / T225XXSBEYE4 / MT6765 / Linux 4.19.191.
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`.
- KernelSU Next source commit: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.
- Manager target: KernelSU Next Stable 3.4.2, build 33355, UAPI 5.
- Toolchain: pinned AOSP Clang r383902.

## Static validation

| Check | Result |
|---|---|
| Kernel compile | PASS |
| Image.gz gzip and ARM64 header/release checks | PASS |
| Stock vs KernelSU config parity | PASS — exactly six KSU-related differences; zero unexpected non-KSU changes |
| Module ABI | PASS — 12,601 exports; zero missing symbols; zero CRC mismatches |
| module_layout symbol types | PASS |
| Module static preflight | PASS — 9 ARM64 modules; target vermagic matches |
| DTBO overlay structure | PASS — 61 root fragments and 9 nested local-fixup fragment records |
| Embedded kernel headers archive | PASS |
| Device-side module loading | NOT TESTED |
| Device boot / runtime | NOT TESTED |

## Kernel image size

- Stock-config control Image.gz: 15,809,842 bytes.
- KernelSU Image.gz: 15,869,254 bytes.
- Difference: +59,412 compressed bytes.
- Decompressed difference: +196,608 bytes.
- Both gzip streams pass integrity checks.

This is a measured build-size delta, not evidence of physical partition overflow. The separately audited stock BEYE4 boot.img payload is 33,554,432 bytes (32 MiB). Do not infer bootloader acceptance from this size comparison.

## Duplicate-export warnings

Three warnings remain in the build output:

- `tpd_get_boot_mode`
- `accdet_read_audio_res`
- `accdet_late_init`

The provider audit shows the duplicate definitions are in optional MT6359 modules and the built-in kernel image. The audited stock vendor module set does not include `mt6359_battery.ko` or `mt6359-accdet.ko`; do not package or load these optional modules merely because they were produced by the compile. The warning is retained for module-selection review, not treated as proof of a runtime collision on the stock module set.

## AVB evidence boundary

The prior stock-firmware AVB audit verified that the supplied stock vbmeta root hash descriptors matched their corresponding supplied stock inputs, including the stock boot image. That stock-baseline verification is **PASS**.

That result must not be conflated with authentication of a modified KernelSU boot image. Build #313 is compile-only and did not run a candidate boot-image AVB verification. The existing AVB audit documents that replacing the kernel changes bytes covered by the stock boot descriptor; the stock descriptor cannot be assumed to authenticate modified bytes. No Samsung signing key or device-confirmed custom-key enrollment path is recorded.

Accordingly:
- Stock firmware AVB baseline: PASS for the audited inputs.
- Build #313 modified boot-image AVB authentication: NOT RUN; no boot image was produced.
- Exact Samsung bootloader acceptance of a future candidate: NOT TESTED.

## Next work — no compilation

1. Keep the #313 artifact immutable and use it as the current compile baseline.
2. Finish a read-only review of the exact stock vendor module load set against the nine generated modules and the duplicate-export providers.
3. Reconcile the current release-gate document with Build #313 and the stock-AVB-versus-modified-image distinction.
4. Keep boot-chain, recovery, and device-runtime gates separate. Do not mark the candidate flash-ready based on compile, ABI, or stock AVB baseline checks.

No device partition was read or written. No flashing or bootloader operation was performed.
