# SM-T225 KernelSU Next — consolidated project progress audit

**Audit date:** 2026-12-14  
**Target:** Samsung Galaxy Tab A7 Lite LTE, SM-T225 / `gta7lite` / `gta7litexx`  
**Live firmware identity supplied and cross-checked in prior read-only audit:** Android 14, build `T225XXSBEYE4`, CSC `SKZ`, kernel `4.19.191-28847731-abT225XXSBEYE4`, platform MT6765, ARM64.  
**Project:** [gta7lite-kernel-ksunext](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext)

## 1. Executive decision

**Overall status: HOLD / NO-GO for installation.**

The project has achieved repeatable compile-only KernelSU Next integration work, static source and ABI checks, firmware/partition evidence collection, and substantial DTB/DTBO and ELF investigations. These are meaningful engineering results.

However, no KernelSU-enabled candidate has been boot-tested on the tablet. The project has not established a legitimate Samsung-compatible modified-boot verification/signing path, a validated recovery route, successful on-device KernelSU Manager handshake, runtime module loading, or stable operation of the tablet's peripherals and power management.

**There is no approved flashable kernel package. Do not treat any CI artifact as an installation image.**

This audit consolidates prior reports and current workflow state. It does not claim that every historical artifact was independently rebuilt or re-hashed during this audit.

## 2. Device and firmware identity

The target has been consistently identified as:

- Model: Samsung Galaxy Tab A7 Lite LTE, `SM-T225`.
- Device/product: `gta7lite` / `gta7litexx`.
- Android: 14 / API 34.
- Firmware: `T225XXSBEYE4`.
- CSC reported by the running device: `SKZ`.
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`.
- SoC/platform reported by the device: MediaTek MT6765.
- Architecture: ARM64.
- Boot state recorded in the read-only C12 audit: bootloader unlocked, Verified Boot state orange; the tablet itself is not rooted.

The tablet currently has no root access. All tablet-side observations referenced here were read-only and performed without `su`.

## 3. What has been achieved

### 3.1 Samsung firmware and partition research

The project collected and audited the stock BEYE4 firmware inputs, including AP/CSC material, PIT structure, boot metadata, DTBO and logical-partition metadata.

Recorded results include:

- Firmware archive and extracted payload hashes were checked.
- The CSC TAR.MD5 footer was verified against its payload.
- A real GTA7LITE PIT was extracted and parsed: 56 entries, 7,932 bytes, with a recorded SHA-256.
- Partition geometry was cross-checked against stock image lengths and contiguous partition boundaries, with documented scope limits.
- The AP's `super.img.lz4` was decoded and its sparse image structure and logical partition metadata were inspected.
- Logical partitions identified include `system`, `odm`, `product`, `system_ext`, and `vendor`.
- The read-only partition map recorded boot, recovery, dtbo, vbmeta, vbmeta_system, vbmeta_vendor, super and userdata block-device names. No partition contents were written.

These checks establish useful provenance and layout evidence. They do not prove that a modified boot image will be accepted by the bootloader.

### 3.2 AVB and boot-chain investigation

The stock firmware's AVB metadata was parsed. The recorded audit found internally consistent stock descriptors for the inspected boot and logical-partition data, including matching dm-verity roots for the five logical partitions.

Important limits remain:

- Internal AVB consistency is not proof of Samsung OEM trust for a modified image.
- The candidate modified boot payload does not match the stock signed AVB boot descriptor.
- A Samsung signing key or verified custom-key enrollment route has not been established.
- The exact acceptance policy for a modified candidate on this device and firmware has not been demonstrated.
- The `vbmeta_vendor` contents and complete chain acceptance remain unresolved in the recorded evidence.

**AVB / modified-image acceptance: BLOCKED or UNKNOWN.**

### 3.3 KernelSU Next source integration

The project integrated a pinned KernelSU Next source revision into the Samsung BEYE4 kernel source tree.

Recorded static work includes:

- Alignment of the KernelSU Next driver with the Stable APK UAPI 5.
- Integration of the required manual kernel hooks.
- AArch32 and native stat-family path-hook coverage, including the reviewed wrappers for `newstat`, `newlstat`, `stat64`, `lstat64`, `fstatat64`, and native `newfstatat`.
- Independent source-transformation checks, including the C104 comparison.
- A final linked-symbol audit in the C20 evidence: 260 defined `ksu_*` symbols and zero undefined `ksu_*` symbols.
- Presence of the seven required manual-hook symbols in the audited build.

These are source and linked-binary checks. They do not prove that hooks behave correctly on a running tablet or that the Manager can communicate with the kernel.

### 3.4 Compile-only kernel builds

Multiple compile-only builds have completed successfully.

Historical evidence includes:

- Build #310: successful ARM64 kernel compilation, image gzip/header/release checks, static module ABI checks, module vermagic checks, DTB/DTBO checks and embedded-kernel-header archive audit.
- Run #371 / C20: successful compile-only build with the target kernel release, linked KernelSU symbols and static module checks.
- Run #373: pinned compiler validation, stock-config ABI control, KernelSU build, section comparison, module CRC checks, image/DTB/module preflight and evidence archival completed successfully.
- Run #378 / C45: corrected matched compatibility-only control compiled successfully. The archived config audit reports only the six KSU-specific options differ. The corrected ELF comparison covers 18 PT_LOAD segments in each build and reports identical permission flags for all 18.

The compiler/toolchain was pinned and its archive SHA-256 validation was retained. A failed download hash check in the earlier C45 attempt was not bypassed.

Compile success proves that the source can be built in the recorded CI environment. It does not prove bootability, device acceptance or runtime stability.

### 3.5 Static module ABI checks

The recorded stock-vs-KernelSU ABI audits include:

- 12,601 exported symbols in the relevant stock/control comparison.
- No missing symbols and no CRC mismatches in the documented successful audit.
- `Module.symvers` and `modules.order` matching in the relevant control comparisons.
- Nine generated modules with ARM64 ELF machine type and expected BEYE4 vermagic.

The nine generated modules are compile outputs, not an approved replacement for the stock vendor module set. Runtime module loading has not been tested.

Three duplicate-export warnings remain documented: `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`. They were also observed in a stock/control baseline, but their runtime provider resolution and impact are unknown. They must not be described as fixed or harmless.

### 3.6 DTB / DTBO static validation

The reconciled C38 report records static DTB/DTBO checks as PASS:

- DTBO decompilation and structural parsing.
- Expected Samsung / MediaTek compatible strings within the audited overlay scope.
- 61 root fragments.
- Nine nested local-fixup fragment records.
- Overlay fixups and symbols.
- Offline structural application against the archived base FDT in the earlier audit.

The `EUR OPEN 00` label is treated as build-configuration provenance. A separate SKZ-labelled defconfig was not found, but that absence alone does not establish regional incompatibility.

**Important boundary:** no tablet-side DTBO application or runtime test has been performed. Battery reporting, charging, thermal behavior, suspend/resume and peripheral behavior remain untested.

### 3.7 Kernel ELF and memory-permission investigation

The KernelSU-enabled archived `vmlinux` contains an ELF `PT_LOAD` segment reported as `RWE`. Earlier C41/C42 work found:

- The stock-config control and KernelSU section tables both report `.text` as `WAX` and `.rodata` as `WAMS`.
- ARM64 source inspection found a post-init read-only transition for rodata, including `mark_readonly()` and `PAGE_KERNEL_RO` handling.
- These source and section-level findings are not runtime page-table measurements.
- Earlier evidence did not include a directly comparable stock-control ELF program-header listing.

C45 was created to make a matched compatibility-only control using the same workflow-prepared source tree after compatibility backports, with only the six KSU options disabled.

Corrected run #378 confirms that the `.text` PT_LOAD is `RWE` in both the matched compatibility-only control and the KernelSU build. The recorded segment sizes are:

- Compatibility-only control: `0x110cd58`.
- KernelSU build: `0x111cd98`.

This is evidence that the static ELF RWE flag is not unique to the KernelSU-enabled build in that matched workflow. The corrected #378 output reports `ALL_PT_LOAD_FLAGS_EQUAL: True` across all 18 segments. The control and KernelSU `.text` sizes differ, but the permission flags match. The corrected report also shows four paired core objects with identical sizes. `security/selinux/xfrm.o` is absent from both trees, and follow-up inspection of the stock config confirms `CONFIG_SECURITY_NETWORK_XFRM` is unset; because the matched configs otherwise differ only in six KSU options, the object is unselected by the shared config rather than missing asymmetrically.

Run #378 completed successfully: [workflow run](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49351475408), commit `7293a416cc279996724351dd217d862418815d90`, artifact ID `16797962870`, 63,001,201 bytes, SHA-256 `1aab3c6e5dec1f1dab3038b35ddbf2c5e79c9e051418364f0f3e5b6ed76418f1`. The corrected parser comparison is valid. C45 disposition: PASS for static matched-build and ELF comparison; the previously missing XFRM object is documented as not applicable because `CONFIG_SECURITY_NETWORK_XFRM` is unset. The overall project remains HOLD / NO-GO.

Even this corrected ELF comparison does not establish actual runtime page permissions. Runtime memory permissions remain unmeasured.

### 3.8 Bootloader / interface observations

Read-only interface checks recorded a standard bootloader Fastboot response with `is-userspace: no`, indicating bootloader Fastboot rather than Fastbootd. No useful device, lock-state or slot variables were returned by that query. Fastbootd availability remains unknown.

The tablet was also observed in Samsung Download/Odin Mode. The recorded screen showed the SM-T225 product name, OEM Lock OFF, FRP Lock OFF, KG status completed, and MTK Secure Boot / Secure Download enabled. These values do not prove that an arbitrary modified image will be accepted.

The earlier transition attempt to Fastbootd returned to normal Android. The tablet subsequently booted normally. No repeat transition attempts are recommended as part of this audit.

## 4. Consolidated gate matrix

| Gate | Current status | Evidence boundary |
|---|---|---|
| Exact target identity | PASS | Device properties and firmware identity audit |
| Samsung firmware input provenance | PASS within recorded scope | Archive hashes and extraction checks |
| PIT structure / partition geometry | PASS with scope limits | Static parsing and cross-checks |
| KernelSU Next source integration | PASS, static | Source transformation and hook audits |
| Kernel compile | PASS, compile-only | Multiple successful CI builds |
| KernelSU linked symbols | PASS, static | Archived vmlinux symbol audit |
| Module ABI / CRC comparison | PASS, static | Recorded stock/control comparisons |
| Generated module runtime loading | NOT TESTED | No tablet runtime test |
| DTB / DTBO static structure | PASS | BUILD309 / BUILD310 / C38 |
| DTBO device-side acceptance | NOT TESTED | No device-side application or boot |
| RWE matched PT_LOAD comparison | PASS (static flags) | #378: 18/18 segment permission flags equal; `.text` RWE in both builds |
| Actual runtime memory permissions | NOT TESTED | No runtime page-table measurement |
| Duplicate-export runtime resolution | UNKNOWN | Warnings present in baseline and KSU builds |
| KernelSU Manager handshake | NOT TESTED | No rooted candidate boot |
| 32-bit syscall behavior | NOT TESTED | Static hook checks only |
| Modified boot AVB digest | BLOCKED | Candidate differs from stock signed descriptor |
| Samsung bootloader acceptance | UNKNOWN / BLOCKED | No accepted modified candidate demonstrated |
| Recovery / restore route | NOT VALIDATED | No independently tested recovery procedure |
| Boot stability / suspend / LTE / Wi-Fi / camera / audio | NOT TESTED | No candidate runtime test |
| Installable release package | NOT APPROVED | No approved boot image or installer |

## 5. Remaining work, in priority order

1. Keep the RWE conclusion limited to static ELF evidence. The matched control has the same `RWE` `.text` PT_LOAD flags; do not call the flag harmless without runtime permission evidence.
2. Resolve the modified-boot AVB and Samsung bootloader acceptance question through a legitimate, device-compatible path. Do not bypass verification.
3. Establish an independently validated recovery/restore route for the exact SM-T225 firmware before considering any device-side candidate test.
4. Only after the trust and recovery gates are resolved, define a controlled runtime validation plan for boot, Manager handshake, module loading, 32-bit apps, LTE/Wi-Fi, camera, audio, battery, charging, thermal behavior and suspend/resume.
5. Keep compile-only artifacts clearly labelled and separate from any future release package.

## 6. Safety and scope statement

This project audit records repository, firmware-archive, source-code, CI and read-only device observations. It does not authorize or recommend flashing.

No tablet partition was written as part of the work summarized here. No boot image was installed. No AVB, secure-boot or bootloader verification bypass was performed.

**Final disposition: HOLD / NO-GO for installation.** The project has achieved substantial source-integration, compile and static-validation progress, but has not yet produced a boot-tested or approved installable KernelSU Next kernel for the SM-T225.
