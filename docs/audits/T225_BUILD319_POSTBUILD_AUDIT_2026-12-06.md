# SM-T225 BEYE4 — Build #319 post-build and artifact audit

Date: 2026-12-06  
Workflow: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47568903412  
Run ID: `47568903412`; run number: `319`  
Workflow commit: `384af15e3df031132f41141eef4b7700d7017b2f`  
Branch: `work/t225-beye4-lld-validation`

## Disposition

**CI COMPILE: PASS. ARTIFACT INTEGRITY: PASS. STATIC ABI PREFLIGHT: PASS. DEVICE / BOOT RELEASE: NOT ESTABLISHED.**

This is a compile-only artifact. It is not a boot image, flashable package, or device-tested release.

## 1. GitHub Actions result

- Run conclusion: `success`.
- Main job: `compile-ksu-kernel`, conclusion `success`.
- All 34 main workflow steps reached a completed state: 33 succeeded and the configured OSRC provenance step was skipped.
- The provenance recording step was skipped as configured; no other step failed.
- Stock-config ABI control: PASS.
- KernelSU Next kernel compile: PASS.
- Stock-vs-KernelSU config check: PASS.
- Stock-vs-KernelSU Module.symvers CRC comparison: PASS.
- Offline image / DTB / module preflight: PASS.
- Evidence archive upload and permanent text evidence archive: PASS.

## 2. Artifact identity and integrity

GitHub artifact:
- ID: `15954764095`
- Name: `t225-beye4-kernelsu-compile-only`
- Size: `35,269,156` bytes
- GitHub digest: `sha256:57959b698b2a1c46a4dcd56a8e06bbcd87a12abd3164450f98b476ba8b104fe0`
- Expiry reported by GitHub: 2027-03-05

Downloaded archive:
- File: `t225-build319-artifact.zip`
- SHA-256: `57959b698b2a1c46a4dcd56a8e06bbcd87a12abd3164450f98b476ba8b104fe0`
- ZIP entries: 193
- ZIP integrity test: PASS; no corrupt entries.

The locally calculated SHA-256 exactly matches GitHub's artifact digest.

## 3. Kernel image and target identity

- Target: Samsung SM-T225 LTE / T225XXSBEYE4 / Linux 4.19.191.
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`; exact expected stock release match.
- KernelSU Next source base: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.
- Manager target: KernelSU Next Stable 3.4.2, build 33355, UAPI 5.
- Driver-reported UAPI: 5.
- Toolchain: pinned AOSP Clang r383902 and pinned LLD.
- `Image.gz`: 15,869,879 bytes.
- Decompressed ARM64 Image: 32,649,232 bytes.
- Gzip integrity: PASS.
- ARM64 Image magic at offset `0x38`: PASS.
- Image release matches `kernel.release`: PASS.
- KernelSU-config Image SHA-256: `73e89cb262559415f61076e9b583f6a9022611f4a3af8694684f085729ce37eb`.
- DTB SHA-256: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.

The artifact manifest explicitly states that no boot image or flashable package was created.

## 4. Configuration and module ABI

Stock-config vs KernelSU config:
- Exactly 6 changed options, all KernelSU-related.
- Unexpected non-KernelSU changes: 0.

Module ABI:
- Stock exports: 12,601.
- KernelSU exports: 12,601.
- Stock symbols absent from KernelSU: 0.
- Shared symbol CRC mismatches: 0.
- Conflicting duplicate names in either Module.symvers set: 0.
- KernelSU-only exports: 0.
- `module_layout` symbol-type files are byte-identical; diff is empty.

This is strong static ABI evidence, not proof of runtime module insertion or boot.

## 5. Module and DTBO preflight

Nine ARM64 modules are present in the archive. Every module:
- is ELF64 AArch64;
- has vermagic matching `4.19.191-28847731-abT225XXSBEYE4`;
- passed MODPOST and static preflight.

The nine modules are evidence outputs only. They are not a replacement vendor module package. The stock vendor load list previously audited contains ten modules; only `trace_mmstat.ko` overlaps the nine generated outputs.

DTBO audit:
- compiled Samsung DTBO decompiles with dtc;
- 61 root overlay fragments;
- 9 nested local-fixup fragment records;
- Samsung board and MT8768T compatibility markers;
- hardware revision metadata, fixups and symbols passed.

## 6. PMIC duplicate-export warnings remain

The build still reports the same three duplicate exports:
- `tpd_get_boot_mode`: `vmlinux` and `mt6359_battery.ko`
- `accdet_read_audio_res`: `vmlinux` and `mt6359-accdet.ko`
- `accdet_late_init`: `vmlinux` and `mt6359-accdet.ko`

The stock-config control also emits these warnings. The MT6359 modules remain enabled and archived; this audit does not recommend removing them. The Samsung loader source audit indicates a duplicate exported name can be rejected, but runtime loading has not been tested.

## 7. Build #314 vs #319 — reproducibility finding

The two successful artifacts were compared directly.

Identical between #314 and #319:
- source archive SHA-256 pins;
- kernel configuration files;
- pinned Clang version;
- KernelSU compatibility backport file hashes;
- DTB bytes and SHA-256;
- `Module.symvers` bytes and SHA-256;
- all nine generated `.ko` files, byte-for-byte;
- `modules.builtin`, `modules.order`;
- duplicate-export warnings and static ABI audit results.

Different:
- Build #314 `Image.gz`: 15,867,561 bytes; SHA-256 `2390933ec979e9f67f1d8fbb5d0a3a8a37a8809fd572320e26e014e822d15946`.
- Build #319 `Image.gz`: 15,869,879 bytes; SHA-256 `73e89cb262559415f61076e9b583f6a9022611f4a3af8694684f085729ce37eb`.
- Both decompress to 32,649,232 bytes, but their decompressed SHA-256 values differ.
- `System.map` and VMLinux section layouts differ.
- Build #314 embedded kheaders archive: 3,490,656 bytes; Build #319: 3,491,436 bytes (+780).
- The build timestamps and `SOURCE_DATE_EPOCH` differ; the generated `compile.h` hash and embedded kheaders archive hash therefore differ.
- The compile workflow derives `SOURCE_DATE_EPOCH` from `git show -s --format=%ct "$GITHUB_SHA"`. Therefore a documentation-only commit changes the embedded build timestamp even when kernel source archives, configs, and toolchain are unchanged. This is the direct reason the current timestamp is not a fixed project-wide reproducibility value.
- The KernelSU VMLinux `.rodata` section is 1,024 bytes larger in #319, while `__modver` is 1,024 bytes smaller. The section-layout changes cancel at the following section boundary, but the reason for the `__modver` size delta is not explained by the current reports.

Interpretation:
- The timestamp difference explains why these builds are not byte-identical and accounts for a portion of the embedded-kheaders difference.
- It does not, by itself, explain the full `.modver` section-size change.
- Because the raw Image and System.map differ despite identical configs, source archive pins, Module.symvers, DTB, and module files, cross-run byte reproducibility is **not demonstrated**.
- This is not a compile failure and does not invalidate the ABI checks, but the reproducibility claim must remain open.

Recommended next static investigation:
1. Replace the commit-derived `SOURCE_DATE_EPOCH` with a fixed, documented project epoch for reproducibility builds; documentation-only commits should not alter the kernel build timestamp.
2. Compare the exact generated `__modver` section contents and the linker input object list between the two runs.
3. Identify the 1,024-byte section-size change before treating the image as byte-reproducible.
4. Repeat two builds with the same source, config, toolchain, environment and fixed timestamp, then compare Image, VMLinux section sizes, System.map, and embedded kheaders archive.

No source or device changes were made as part of this audit.

## 8. Remaining release gates

- Duplicate-export source remediation: OPEN.
- RELR config/tool selection discrepancy: OPEN.
- Cross-run byte reproducibility: OPEN.
- Exact stock boot image integration and AVB authentication for a modified image: NOT DONE.
- Runtime module loading: NOT TESTED.
- Tablet boot / hardware behavior: NOT TESTED.
- Flashable package: NOT CREATED.

**Final verdict: Build #319 is a successful compile-only KernelSU Next candidate with strong static ABI evidence. It is not ready to install or flash.**
