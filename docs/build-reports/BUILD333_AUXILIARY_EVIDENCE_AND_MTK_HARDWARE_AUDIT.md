# Build #328/#330/#333 — remaining audit and hardware dependency review

Date: 2026-12-06  
Branch: `work/t225-beye4-lld-validation`  
Scope: read-only comparison of the three archived compile-only artifacts and static review of the target MTK configuration and Samsung DTBO.

## Executive result

The three builds retain identical primary kernel outputs, but some auxiliary text evidence is not byte-for-byte deterministic because several audit commands traverse source files with recursive grep and truncate results with `head`. The changed build logs are line-order changes from parallel Make output, not changed compiler messages. The compressed-size reports differ only in the timestamp printed for the same Image payload.

The hardware audit confirms that the selected build configuration targets the MTK platform string `mt6765`, enables the expected broad MediaTek subsystems, and selects MT6357 as the configured audio codec. It does **not** prove exact peripheral compatibility: the archived board DTB is a Samsung overlay, and its fragment targets still require resolution against the exact stock base DTB for the user's firmware.

**Status remains HOLD — compile/static checks pass; exact-device runtime compatibility is unproven; artifact is not an installation image.**

## 1. Repeat-build auxiliary evidence differences

Compared the downloaded ZIP artifacts for Builds #328, #330 and #333.

### 1.1 Build logs

- `kernel-build.log`: all three files have identical line multisets. Their differences are ordering only.
- `stock-baseline-build.log`: all three files have identical line multisets. Their differences are ordering only.
- This is consistent with parallel Make jobs interleaving output differently. No added, removed, or altered log lines were found in the multiset comparison.

### 1.2 Memory-source audit

- `arm64-memory-audit/source-audit.txt`: each artifact contains 1,725 lines and 1,366 unique lines.
- The line sets are identical across #328, #330 and #333; only ordering differs.
- `arm64-memory-audit/SHA256SUMS` changes because the source-audit file bytes change when its line order changes. The underlying audited source files and the set of extracted matches are unchanged.

### 1.3 PMIC/linker source audit

- `linker-pmic-source-audit.txt` contains 220 lines in each artifact.
- Builds #328 and #333 have identical SHA-256 for this file.
- Build #330 has a different set of matching lines, not merely a different order. The workflow currently runs recursive grep and then truncates the result with `head -160` (and similar capped searches). Recursive traversal order is not guaranteed, so the first 160 matches can represent different source files on different runners/runs.
- Consequently, this file is a bounded diagnostic sample, not a complete or stable inventory. Do not interpret the #330-only sample as a source-tree change. Primary compiled outputs are identical across all three artifacts.

### 1.4 Kernel size reports

- `kernel-size-breakdown.txt` and `stock-kernel-size-breakdown.txt` differ only in the date/time column emitted by `gzip -l`.
- CRC, compressed size and uncompressed size are unchanged:
  - KSU Image: CRC `fb4f16d2`, compressed 15,869,532 bytes, uncompressed 32,649,232 bytes.
  - Stock-control Image: CRC `3a91a96a`, compressed 15,810,506 bytes, uncompressed 32,452,624 bytes.
- The timestamp is metadata from the file presented to gzip, not a kernel payload difference.

### 1.5 Reproducibility conclusion

The prior Build #328/#330/#333 report remains valid: the shared primary output files are byte-identical, including `Image.gz`, target DTB/DTBO, `Module.symvers`, `System.map`, kernel configs, `kernel.release`, normalized kheaders evidence and all nine archived modules. This is primary-output repeat-build identity, not full artifact or full `vmlinux` reproducibility.

**Recommended CI cleanup:** make recursive source searches deterministic by enumerating files with `find -type f -print0 | LC_ALL=C sort -z`, then passing the sorted list to grep. Avoid using `head` as a substitute for a complete inventory; if a sample is intentional, label it as such and record the total match count separately. Normalize or omit gzip timestamp columns from size reports.

## 2. MediaTek platform and driver configuration

The Build #333 KernelSU config and separate stock-control config agree on the following platform settings:

| Area | Static evidence |
|---|---|
| SoC family | `CONFIG_ARCH_MEDIATEK=y` |
| MTK platform string | `CONFIG_MTK_PLATFORM="mt6765"` |
| Interconnect/memory | `CONFIG_MTK_SMI=y`, `CONFIG_MTK_DRAMC=y`, `CONFIG_MTK_M4U=y`, `CONFIG_MTK_PMIC_WRAP=y` |
| Power/thermal | `CONFIG_MTK_CHARGER=y`, `CONFIG_MTK_THERMAL=y`, `CONFIG_MTK_GPU_SUPPORT=y`, `CONFIG_MTK_CPU_FREQ=y` |
| Display/camera | `CONFIG_MTK_FB=y`, `CONFIG_MTK_LCM=y`, `CONFIG_MTK_IMGSENSOR=y`, `CONFIG_MTK_CAMERA_ISP=y` |
| Storage/connectivity | MTK eMMC, USB dual-role, CCCI, combo Wi-Fi/Bluetooth and GPS options are enabled in the archived config |

The config contains 153 `CONFIG_MTK_*=y` entries. The archived `modules.builtin` inventory contains 72 MediaTek-related paths. These counts describe the selected source/configuration, not proof that every driver binds to hardware on the tablet.

### 2.1 PMIC selection

The stock-control and KernelSU configs both contain:

- `CONFIG_MTK_SND_SOC_CODEC="mt6357"`
- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`

The built-in inventory includes the MT6357 battery, regulator and ACCDET drivers. The artifact also contains MT6359 battery and ACCDET modules. The MT6359 options are already present in the stock-control configuration, so they are not introduced by the KernelSU changes. Their presence alone does not establish that the tablet uses an MT6359 PMIC or that those modules should be loaded.

No PMIC configuration change is recommended from this evidence alone. The exact PMIC node and phandle relationship must be checked against the exact stock base device tree and the tablet's firmware-specific hardware description.

## 3. Samsung DTBO review

The compiled board DTB decompiles as an overlay, not a standalone base DTB.

Static identifiers:
- Compatible string: `Samsung,Tab-A7-Lite EUR OPEN 00` and `Mediatek,MT8768T`.
- Hardware revision range: `0x00–0x20`.
- 61 unique root overlay fragments.
- 76 named overlay symbols.
- Each of the 61 root fragment target placeholders has a matching target fixup entry.
- Nine nested local-fixup fragment records.

The overlay includes board-specific descriptions for display/backlight, touch, audio accessory detection, regulators, camera, USB/charging, sensors and other peripherals. Examples of compatible strings include `mediatek,focaltech_touch`, `mediatek,cap_touch`, `mediatek,speaker_amp` and the Samsung board identifier.

**Unresolved:** the fragment target placeholders are not validated against the exact base DTB extracted from the user's SM-T225 firmware. A syntactically valid overlay and internally consistent fixup tables do not prove that the phandles resolve correctly when applied to that base tree. No runtime overlay application or peripheral probe is claimed.

## 4. Documentation and release-gate review

The branch README and the three linked audit reports were reviewed for scope consistency.

- README correctly labels the project **HOLD — NOT DEVICE-TESTED; NOT INSTALLATION-READY**.
- Build #333 is described as compile-only; no boot, KernelSU runtime, module-load or peripheral success is claimed.
- The artifact is correctly described as lacking a flashable/installation package.
- OSRC provenance is correctly limited to pinned archive hashes and collected Archive.org metadata; an authenticated Samsung signature/chain is not claimed.
- The reproducibility wording distinguishes identical primary outputs from full artifact/`vmlinux` reproducibility.

No release approval is granted by this report.

## 5. Remaining evidence gaps

1. Exact stock base DTB for the same SM-T225 firmware/build, to resolve overlay target phandles and validate the resulting tree.
2. Device-specific runtime evidence for kernel initialization, KernelSU service initialization, module loading and peripheral binding. None is available in compile-only CI.
3. Authenticated Samsung source provenance and pristine stock-binary equivalence remain unestablished.

Until those gaps are independently resolved, the Build #333 artifact must remain a compile-only research artifact and must not be treated as a device-ready firmware image.
