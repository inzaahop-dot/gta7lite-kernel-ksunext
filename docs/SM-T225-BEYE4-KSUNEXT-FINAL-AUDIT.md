# SM-T225 BEYE4 KernelSU Next — final compile and static audit

**Audit date:** 2026-12-06  
**Target:** Samsung Galaxy Tab A7 Lite LTE, SM-T225 / gta7lite  
**Firmware target:** Android 14, build `T225XXSBEYE4`  
**Kernel release:** `4.19.191-28847731-abT225XXSBEYE4`  
**Scope:** compile-time and offline/static validation only.

## Executive result

The current BEYE4 KernelSU Next tree compiles successfully in GitHub Actions. Build #328 completed successfully and produced a ZIP artifact whose digest was independently checked after download. The static checks listed below passed.

**This is not a device-tested or installation-ready kernel.** No boot test, runtime KernelSU test, module-loading test, or recovery/Download-mode installation test has been performed. The artifact is compile-only evidence and must not be treated as a flashable package.

## Primary build

- Workflow run: [#328](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47626571333)
- Run ID: `47626571333`
- Commit: `1e9a5751a7f49bb002a30162a5c563ea733ffc84`
- Branch: `work/t225-beye4-lld-validation`
- Result: **completed / success**
- Main job: `compile-ksu-kernel`
- Job steps: all executed steps succeeded; Samsung OSRC provenance step was skipped.
- Artifact: `t225-beye4-kernelsu-compile-only`
- Artifact ID: `15977814790`
- Artifact size: `46,942,312` bytes
- Artifact SHA-256: `839dd872ffa9d8eccdfbc4887d8cc7e64caaa4c01e0e4de442db8ed5767d2f1d`
- Local archive integrity: `unzip -t` passed; no ZIP errors.

## Build output identity

| Item | Result |
|---|---|
| Kernel image | `Image.gz` |
| Image SHA-256 | `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9` |
| Decompressed image size | 32,649,232 bytes |
| Image gzip integrity | PASS |
| ARM64 Image magic | PASS |
| Embedded release string | `4.19.191-28847731-abT225XXSBEYE4` |
| DTB | `mt8768t_gta7lite_eur_open_00.dtb` |
| DTB SHA-256 | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |
| Module.symvers SHA-256 | `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b` |

## Static validation results

### Configuration and ABI

- Stock-config control and KernelSU configurations differ in exactly six KSU-related options.
- Unexpected non-KSU configuration differences: **0**.
- Exported symbols: **12,601** in both stock-config control and KernelSU builds.
- Stock symbols absent from KernelSU build: **0**.
- Shared symbol CRC mismatches: **0**.
- Conflicting duplicate exported symbol names: **0** in both inventories.
- KernelSU-only exported symbols: **0**.
- Result: **PASS**.

The stock comparison is a workflow-prepared stock-config control, not a separately authenticated pristine Samsung stock build. It is useful for controlled comparison but should not be represented as proof of equivalence to Samsung's original binary.

### Modules

- Nine ARM64 modules archived.
- All nine are ELF64 AArch64.
- All nine carry vermagic matching `4.19.191-28847731-abT225XXSBEYE4`.
- `CONFIG_MODULES=y` and `CONFIG_MODVERSIONS=y`.
- MODPOST succeeded.
- Runtime module loading has **not** been tested.

### Device tree / DTBO

- DTB decompilation passed.
- Output identified as Samsung DTBO overlay, not a standalone base DTB.
- 61 root overlay fragments found.
- 9 nested local-fixup fragment records found.
- Samsung board compatibility, MT8768T compatibility, hardware revision metadata, overlay fixups, and symbols passed the static audit.

### ARM64 memory protections and PMIC/linker checks

- Source audit found `kernel_init()` calling `mark_readonly()` after `free_initmem()`.
- ARM64 `mark_rodata_ro()` remaps `.rodata` with `PAGE_KERNEL_RO`.
- `rodata_enabled` defaults to true under strict kernel RWX.
- PMIC dependency and final linker-command audits completed in CI.
- A link-time ELF RWX PT_LOAD warning remains documented; the source-level runtime read-only transition is present. This is not a runtime hardware validation.

### Embedded kernel headers reproducibility

- Embedded CONFIG_IKHEADERS archive present.
- 8,798 entries.
- Entry mtimes normalized to `SOURCE_DATE_EPOCH=1796083200`.
- UID/GID normalized to 0.
- GNU tar `--sort=name` used.
- Archive size: 3,491,356 bytes.
- Archive SHA-256: `5271cfebc6ffa034902cd0d6bb89df35e4f5a58473eb4f1ac38022070d06bd86`.
- Build metadata pinned:
  - `KBUILD_BUILD_TIMESTAMP=Tue Dec 1 00:00:00 UTC 2026`
  - `KBUILD_BUILD_USER=kernel-builder`
  - `KBUILD_BUILD_HOST=sm-t225-ci`

## Stock-control vs KernelSU section-content comparison

Build #328 now archives the actual bytes of `__modver` and `.rodata` from both the workflow-prepared stock-config control and KernelSU `vmlinux`. The comparison report is included as `vmlinux-stock-vs-kernelsu-section-content-audit.txt` in the artifact.

| Section | Stock-control bytes | KernelSU bytes | Size delta | Different bytes in common prefix |
|---|---:|---:|---:|---:|
| `__modver` | 1,688 | 3,448 | +1,760 | 60 / 1,688 |
| `.rodata` | 9,749,252 | 9,857,924 | +108,672 | 8,205,140 / 9,749,252 |

- `__modver` stock SHA-256: `d572c93c72e4695d3ec48bb7a1decc8d73eec82468375e84a5223888726cb153`
- `__modver` KernelSU SHA-256: `08a4303117c0874fb899461b0a71cf003ab9182e28b3b9f6d0faba78c39d7ee4`
- `.rodata` stock SHA-256: `0b5c1f0e897360e1ba13f63e9286326f93b41acce63e00a57203c8c5e0d9b31f`
- `.rodata` KernelSU SHA-256: `0dee07e0115492885d38d840ddf6397a43ef1e7bd418fc0604809bd1a99c6070`

Both pairs are non-identical. These differences are descriptive only; section-size or byte differences alone do not identify their source or prove a defect. The CI comparison step passed because both dumps were present and compared successfully.

## Build history and reproducibility notes

- **#319** passed the stock-config ABI control, KernelSU compile, configuration parity, Module.symvers CRC, DTB, and module preflight checks.
- **#325** added KSU `vmlinux` section-content dumps; its ZIP integrity was checked locally.
- **#328** added stock-control section dumps and the automated byte-level comparison report; the run and artifact passed.
- Earlier #314/#319 outputs were not byte-for-byte identical despite matching key source/config/toolchain and ABI evidence. The investigation identified commit-derived build timestamps as a source of variation.
- A fixed audit epoch and normalized embedded kheaders archive were introduced afterward. This improves determinism of those metadata inputs, but the available runs do **not** establish full bit-for-bit reproducibility across independent clean builds.

## Remaining unknowns / exit criteria

The following are not established by this audit:

1. Successful boot on a physical SM-T225 running the exact target firmware.
2. KernelSU Next initialization and manager connection at runtime.
3. Runtime loading and operation of the nine archived modules.
4. Device-specific peripheral behavior: display/touch, modem, Wi-Fi, Bluetooth, audio, cameras, charging, battery reporting, suspend/resume, and thermal behavior.
5. A verified, device-appropriate installation/recovery procedure.
6. Independent pristine-Samsung baseline equivalence.
7. Full bit-for-bit reproducibility across independent clean builds.
8. Complete OSRC provenance evidence in this run; the dedicated provenance step was skipped.

## Final disposition

**Compile/static-audit stage: PASS.**  
**Runtime/device validation: NOT TESTED.**  
**Installation readiness: NOT ESTABLISHED.**

No further compile run is justified unless a specific defect or new validation requirement is identified. The next engineering work should be limited to closing documented evidence gaps and reviewing the source/provenance baseline; it should not be described as a completed working kernel until real-device validation exists.
