# SM-T225 BEYE4 KernelSU Next — build #309 post-build audit

Date: 2026-12-03  
Branch: `work/t225-beye4-lld-validation`  
Commit: `267ff2f770480e967d48712c95ef016baedc61a7`  
Workflow: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47164811854  
Artifact ID: `15759438605`  
Artifact name: `t225-beye4-kernelsu-compile-only`  
Artifact ZIP SHA-256 (downloaded and checked locally): `ebf6d2a61798eb2b14505ed5fd85084c4e9df6fb57d1dc3f289e43f3eb194bcc`

## Result

**CI compile: PASS. Release/flash readiness: HOLD — DO NOT FLASH.**

The complete GitHub Actions job completed successfully. The artifact ZIP passed `unzip -t`. It is explicitly compile-only: no Android boot image, flashable archive, or device operation was produced.

## Verified output

- Target: SM-T225 LTE, firmware T225XXSBEYE4, kernel release `4.19.191-28847731-abT225XXSBEYE4`.
- KernelSU Next source: legacy commit `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`, compatibility target UAPI 5; manager target Stable 3.4.2 build 33355.
- Toolchain: pinned AOSP Clang r383902; selected LLD 11.0.1.
- `Image.gz`: 15,868,925 bytes; SHA-256 `8f8c6c3da86278e52b896aec7e3b5b7fb63f37dc575af8c7866a18a38d38406b`.
- Decompressed ARM64 Image: 32,649,232 bytes. Gzip integrity, ARM64 Image magic, and exact stock kernel release checks passed.
- Same-toolchain stock-config control `Image.gz`: 15,809,061 bytes. KernelSU delta: +59,864 compressed bytes and +196,608 decompressed bytes. The control is built from the workflow-prepared source tree; it is not represented as a pristine Samsung binary rebuild.
- KernelSU and stock-control `Module.symvers` are byte-identical: 12,601 exports, zero missing symbols, zero CRC mismatches.
- Stock and KernelSU `module_layout` symbol-type files are byte-identical.
- Configuration parity: exactly six KernelSU-related option differences; zero unexpected non-KSU configuration changes.
- Nine archived modules pass static AArch64 ELF-machine and exact vermagic checks. MODPOST completed. No runtime module loading was performed.
- DTBO overlay static audit passed: decompilation, Samsung/MT8768T compatibility, 61 root fragments, nine nested local-fixup records, overlay fixups and symbols.
- Embedded kernel-headers archive reproducibility audit passed for 8,798 entries.

## Warnings and interpretation

Three duplicate-export warnings remain:
- `tpd_get_boot_mode`
- `accdet_read_audio_res`
- `accdet_late_init`

The same three warnings occur in the stock-config control build, so this run does not show them as newly introduced by KernelSU. They remain recorded for future cleanup/review.

The seven MediaTek clock descriptor arrays audited in this build are retained as resident data because their tables are consumed by platform-driver probe paths rather than only during init.

## What this build does not prove

- No boot.img was assembled, so no new candidate boot-image AVB digest was calculated.
- The previously established stock AVB digest mismatch for a modified boot image remains unresolved; no Samsung signing key or device-specific custom-key acceptance path is established.
- The real SM-T225 PIT was parsed in a separate read-only audit from the supplied `Download.7z`; see [PR #13](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/pull/13). That audit records the exact PIT SHA-256 and confirms BOOT (32 MiB), RECOVERY (37 MiB), and VBMETA/VBMETA_SYSTEM/VBMETA_VENDOR (64 KiB each), plus SUPER geometry. This is separate evidence and does not change the compile-only nature of build #309.
- No tablet was connected; no boot, recovery, module-load, suspend/resume, touch, audio, charging, or performance runtime test was performed.
- A successful compile and static preflight do not prove that the Samsung bootloader accepts the image.

## Related CI

- PIT parser tests run #9: PASS (structural parser and synthetic regression tests only): https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47164811801
- Read-only evidence script checks run #10: PASS (mocked fixtures only): https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47164757182

The earlier PIT-parser status note described synthetic parser tests and is superseded for physical geometry by the actual-PIT audit in [PR #13](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/pull/13). The parser preserves raw fields; the geometry interpretation is scoped to this exact PIT and cross-checked against image lengths and contiguous boundaries.

## Next safe engineering work

1. Preserve build #309 as the latest successful compile-only baseline.
2. Keep the three baseline duplicate-export warnings visible and assess whether their module build selection can be cleaned without changing stock runtime behavior.
3. Keep the actual-PIT geometry report linked and preserve its format-specific caveats; do not generalize its field interpretation to other Samsung PIT variants.
4. Continue read-only AVB/partition evidence collection. Do not construct or publish a flashable package until the boot image layout, partition geometry, and Samsung boot acceptance constraints have independent evidence.

**Final disposition: BUILD PASS; STATIC PREFLIGHT PASS; RUNTIME NOT TESTED; AVB / PIT RELEASE GATES OPEN; HOLD — DO NOT FLASH.**
