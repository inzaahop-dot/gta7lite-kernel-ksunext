# C73 — Build #350 latest compile-only baseline verification

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Scope: read-only verification of GitHub Actions run metadata and the downloaded Build #350 artifact. No device was connected; no boot image was assembled; no partition or boot-chain operation was performed.

## Result

**C73: PASS — Build #350 is the latest verified successful compile-only baseline in the reviewed run history.**

This corrects the older README/release-gate wording that still called Build #310 the latest build. Build #310 remains a valid earlier compile-only reference, but it is superseded as the latest compile artifact by Build #350.

**Overall release status remains HOLD / NO-GO — DO NOT FLASH.** Build #350 is not an authenticated or installable release and has not been boot-tested.

## GitHub Actions identity

- Workflow run ID: `47676527213`
- Run URL: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47676527213
- Head branch: `work/t225-beye4-lld-validation`
- Head commit: `733a3a6008bb43b3297a422a54f5b2abf3a02de9`
- Job: `compile-ksu-kernel`
- Job conclusion: `success`
- Artifact ID: `16000666249`
- Artifact name: `t225-beye4-kernelsu-compile-only`
- Artifact size: 47,125,065 bytes
- Artifact SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`
- Artifact expiration reported by GitHub: 2027-03-06

The artifact was downloaded and independently hashed in the audit workspace. The computed SHA-256 matches the digest returned by GitHub Actions.

For comparison, Build #310 (run `47496650669`, commit `0a2bc65e53df74878ee32d4c39d980e559c35897`) also completed successfully. Its artifact SHA-256 remains `e0b23821e27ba1d1bf4ab84953372a2a6a112b8622e8f8afc198d81cfa258998`. Build #310 is historical baseline evidence, not the latest run.

## Build #350 artifact checks

### Kernel image and release identity

- `Image.gz`: 15,869,532 bytes
- `Image.gz` SHA-256: `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9`
- Gzip integrity: PASS
- ARM64 Image magic: PASS
- Decompressed image size: 32,649,232 bytes
- Final release string: `4.19.191-28847731-abT225XXSBEYE4` — exact stock BEYE4 release match
- Target DTB SHA-256: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`
- `Module.symvers` SHA-256: `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`

### Stock-control and ABI checks

The artifact contains a same-workflow stock-config control build using the same pinned Samsung OSRC source archives and Clang/LLD toolchain. The report explicitly does not describe that control as a pristine Samsung binary rebuild.

- Stock and KernelSU exported symbols: 12,601 each
- Missing stock symbols in KernelSU build: 0
- Shared-symbol CRC mismatches: 0
- Conflicting duplicate symbol names in the Module.symvers comparison: 0
- Stock and KernelSU `module_layout` symbol-type files: byte-identical
- Configuration differences: exactly six KSU-related options; unexpected non-KSU changes: 0
- Module preflight: nine archived modules, all AArch64, all with target-matching vermagic
- Runtime module loading: not tested

### Device-tree and reproducibility checks

- Compiled DTBO overlay decompilation and structural audit: PASS
- Overlay records: 61 root fragments and 9 nested local-fixup fragment records
- Source-built MT6765 base DTB plus LTE board overlay application: PASS
- External overlay fixups: 45 found, 45 resolved against base symbols
- Embedded CONFIG_IKHEADERS archive: present; 8,798 entries
- Embedded header archive timestamps and ownership: normalized; deterministic archive audit: PASS

The base/overlay result is a source-tree structural application check, not an exact-stock-FDT comparison or a runtime test.

### Warnings retained

Three duplicate-export warnings remain in the artifact:
- `tpd_get_boot_mode`
- `accdet_read_audio_res`
- `accdet_late_init`

These warnings were also recorded in the earlier stock-control evidence. They did not fail compilation, but remain review items and are not represented as runtime-safe merely because the build succeeded.

## What Build #350 does not prove

- It does not contain a rebuilt `boot.img`, Samsung-signed image, or flashable installer.
- It does not establish a legitimate Samsung-compatible AVB verification/signing path.
- It does not prove Samsung bootloader acceptance of a modified candidate.
- It does not validate recovery or rollback for a modified candidate.
- It does not provide tablet runtime evidence for boot, touch, display, storage, LTE, Wi-Fi, camera, audio, charging, suspend/resume, or thermal stability.
- Its module outputs remain compile evidence, not an approved replacement for the stock vendor module set.

The exact Build #350 MT6359 Kconfig/module provenance is separately documented in C71. That audit explains why two MT6359-named modules are present in the compile artifact; it does not establish that they belong in the target stock module set.

## Documentation correction required

The project README and release-gate matrix should identify Build #350 as the latest successful compile-only run, preserve Build #310 as a prior baseline, and keep all AVB/recovery/runtime blockers open. This report is the evidence for that documentation correction.

## Final disposition

**Build #350: compile-only PASS.**  
**AVB: BLOCKED. Samsung bootloader acceptance: UNKNOWN / BLOCKED. Recovery: NOT VALIDATED. Runtime: NOT TESTED. Installable release: NOT APPROVED.**

**Overall project: HOLD / NO-GO — DO NOT FLASH.**
