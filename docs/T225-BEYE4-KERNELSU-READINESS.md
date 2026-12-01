# T225 BEYE4 KernelSU build readiness — run 186

Status: compile-only success; NOT device-validation or installation-ready evidence.

## Verified
- Target source: Samsung SM-T225 LTE, T225XXSBEYE4, Linux 4.19.191.
- KernelSU Next legacy source is pinned; manager target is Stable 3.4.2 (build 33355), UAPI 5.
- Kernel compile completed successfully with the pinned AOSP Clang r383902 toolchain.
- The produced Image.gz passed gzip integrity/decompression checks and contains the ARM64 Image magic (ARMd at offset 0x38).
- Stock and KernelSU `module_layout` generated type descriptions are byte-identical (114,408 bytes each); the CI gate now fails on a mismatch.
- Runtime ARM64 read-only transition is present in the audited source path.

## Still unverified — do not treat as installable
- The ABI check covers `module_layout` only. It does not prove compatibility of every vendor kernel module.
- The available firmware uploads do not include `super.img` or a complete module inventory from `vendor`, `vendor_dlkm`, `system_dlkm`, or `odm`.
- Stock-vs-build config comparison still reports `CONFIG_BATTERY_MT6359=m` and `CONFIG_SND_SOC_MT6359_ACCDET=m` in the stock config, while both are `n` in this build. The target DTS evidence points to MT6357, but without the target device's actual module inventory/runtime evidence these differences must remain explicitly unresolved rather than being assumed harmless.
- No assembled boot image, flashable package, AVB validation of a modified image, or real-device boot/runtime test exists.

## Required evidence before any stronger compatibility claim
1. Obtain the exact target firmware's module inventory and the relevant vendor module binaries (including vermagic and symbol/version data), or equivalent trusted device-side read-only reports.
2. Compare the complete module ABI requirements against this build's exported symbols and configuration, not just `module_layout`.
3. Resolve the MT6359 config discrepancy from exact target-device evidence.
4. Keep device boot, installation, and runtime validation as separate stages; this report does not authorize or describe flashing.

## Artifact
- GitHub Actions run: 186 (compile-only).
- Artifact: `t225-beye4-kernelsu-compile-only`.
- Image.gz SHA-256: `f8c224684674b3173ce2911adb4d79af544c9de12e3a77d08c54879f51b06f25`.
- Artifact retention is time-limited by GitHub Actions; the text evidence archive is committed separately under `docs/build-reports/run-46583514007/`.
