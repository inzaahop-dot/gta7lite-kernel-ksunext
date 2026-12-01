# T225 BEYE4 KernelSU build readiness — run 188

Status: compile-only success; NOT device-validation or installation-ready evidence.

## Verified
- Target source: Samsung SM-T225 LTE, T225XXSBEYE4, Linux 4.19.191.
- KernelSU Next legacy source is pinned; manager target is Stable 3.4.2 (build 33355), UAPI 5.
- Kernel compile completed successfully with the pinned AOSP Clang r383902 toolchain.
- The produced `Image.gz` and target DTB were created; their hashes are recorded in the run artifact.
- Stock and KernelSU `module_layout` generated type descriptions are byte-identical (114,408 bytes each); the CI gate fails on a mismatch.
- Stock and build configurations now both select `CONFIG_BATTERY_MT6359=m` and `CONFIG_SND_SOC_MT6359_ACCDET=m`; the previous forced-disable discrepancy is corrected.
- Runtime ARM64 read-only transition is present in the audited source path.

## Warnings requiring investigation
- Modpost reports three duplicate exports: `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`. In the current `Module.symvers`, the selected provider is `vmlinux`, while the MT6359 modules also contain exports with those names. A public T225 Samsung-kernel source mirror at commit `4497b6897b9d97053bcd99c2551ef2356cb69278` shows the MT6357 and MT6359 battery modules share the common `mtk_battery.o` object, and the MT6357/MT6359 ACCDET implementations contain identical bodies for the two duplicated ACCDET functions. This strongly suggests the warnings arise from Samsung's parallel PMIC-variant build layout, rather than a KernelSU change. The mirror is not the exact pinned Android 14 source archive, so run 189 adds a provider audit and the exact-build behavior remains to be confirmed.
- The linker still reports RWX LOAD segments for temporary vmlinux and final vmlinux. The source-level runtime read-only transition check passes, but that does not erase the link-time warning.
- Kconfig emits warnings for touchscreen choice/default entries. They do not stop this compile, but should be cleaned up and re-audited.

## Still unverified — do not treat as installable
- The ABI check covers `module_layout` only. It does not prove compatibility of every vendor kernel module.
- There is no complete exact-firmware module inventory from `vendor`, `vendor_dlkm`, `system_dlkm`, or `odm`, nor a full comparison of each module's required symbols and CRCs.
- No assembled boot image, flashable package, AVB validation of a modified image, or real-device boot/runtime test exists.
- A successful compile does not prove the built kernel will boot on a physical SM-T225.

## Next checks
1. Inspect the providers and consumers of the three duplicate exports; compare them with the stock kernel behavior. Do not remove exports or disable MT6359 drivers merely to silence warnings.
2. Resolve the RWX linker warning with evidence from the linker script and final ELF program headers; retain runtime permission checks.
3. Clean up the touchscreen Kconfig warnings without changing the selected touch driver.
4. Obtain exact target firmware module inventory and compare vendor module ABI requirements against the build's exported symbols and CRCs.

## Artifact
- GitHub Actions run: 188 (compile-only).
- Artifact: `t225-beye4-kernelsu-compile-only`.
- `Image.gz` SHA-256: `0a10ff448670f669306deab61f071aa3d6e60a20e48d4667ca628e287b080524`.
- DTB SHA-256: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.
- `Module.symvers` SHA-256: `af527923668484f0ddb501d8fc8b733c8ab74ee9a7718f5f31c179ee47dc1a77`.
- Artifact retention is time-limited by GitHub Actions; text evidence is archived separately under `docs/build-reports/run-46592736711/`.
