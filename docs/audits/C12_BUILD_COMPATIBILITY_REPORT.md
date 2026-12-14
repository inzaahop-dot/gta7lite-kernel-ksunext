# C12-F — Build compatibility report (KernelSU Next build vs live SM-T225 record)

Date: 2026-12-14
Base commit: `70423cd7dd05cffef4072eb34f9483b9fb7885d0` (C11)
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4, live diagnostic record as in C12_LIVE_DEVICE_REPORT.md

This report compares the recorded KernelSU Next build evidence (C10_KERNEL_BUILD_REPORT.md, C11_BUILD_QUALITY_REVIEW.md) with the supplied live diagnostic record. No kernel was rebuilt, no boot image was created, and nothing was flashed or booted in C12.

## Comparison

| Area | Build / static evidence | Live record | Status | Interpretation |
|---|---|---|---|---|
| Kernel release | CI release `4.19.191-28847731-abT225XXSBEYE4`, vermagic of build modules carries the same release | Kernel `4.19.191-28847731-abT225XXSBEYE4` | PASS (string match) | Necessary identity match only; see section 1 |
| Architecture / platform | ARM64 (`CONFIG_ARM64=y`), `CONFIG_MTK_PLATFORM="mt6765"` | aarch64, platform mt6765 | PASS | Value match |
| Kernel config | Stock embedded config vs CI KernelSU config: exactly six `CONFIG_KSU*` options differ, zero non-KSU changes (C10) | Live `/proc/config.gz` unavailable | PASS (static, AP file vs CI); BLOCKED (live read) | Live config is not directly verified |
| DTBO payload | CI `mt8768t_gta7lite_eur_open_00.dtb` (37,357 B) byte-identical to the AP sole DTBO entry | `dtbo` partition exists (mmcblk0p13); no live hash/size | PASS (static payload identity); UNKNOWN (live content) | Live DTBO contents are not shown equal to the AP/CI payload |
| DTBO trailer / selection | 4,211 B SignerVer02 trailer mapped; signature unvalidated; entry id/rev/custom all zero; no selection rule (BLOCKED in C10/C11) | `dtbo` partition present only | BLOCKED | Live presence does not resolve signature or selection |
| Module ABI (static) | 10 AP vendor `.ko`: 983 `__versions` entries, 0 CRC mismatches vs CI `Module.symvers`, `module_layout=0xa6405d15` | Loaded modules unreadable (`/proc/modules` denied) | PASS (static only); NOT TESTED (runtime) | Static CRC parity does not prove runtime loading; see section 2 |
| Build quality notes | 3 duplicate-export warnings (`tpd_get_boot_mode`, `accdet_read_audio_res`, `accdet_late_init`); one RWE LOAD segment in vmlinux (C11) | No live observation | PARTIAL (recorded static risks) | No live failure is proven; runtime impact NOT TESTED |
| AVB internal consistency | Header hashes MATCH, RSA-4096 signatures Verified OK with embedded key, boot/recovery salted hashes MATCH, five dm-verity roots MATCH (AP files) | `vbmeta`/`vbmeta_system` partitions exist; `avb_version=1.2` reported | PASS (AP internal consistency); UNKNOWN (live contents) | Live vbmeta contents are not shown equal to AP files |
| AVB OEM trust / modified-boot acceptance | No Samsung OEM key/chain or device key-hash record (BLOCKED in C10/C11) | `verifiedbootstate=orange`, `flash.locked=0` reported | BLOCKED | Unlocked-state indication (PARTIAL interpretation) is not acceptance proof; see C12_LIVE_DEVICE_REPORT.md section 4 |
| Boot/recovery partition fit | AP decoded boot 33,554,432 B, recovery 38,797,312 B; AVB prefixes 17,734,160 B / 29,616,656 B | Live block sizes Permission denied | UNKNOWN | Fit against live partition capacities cannot be measured from the live record (secondary PIT capacities are PARTIAL, see live report 3.2) |
| Recovery path | Stock recovery present in AP and AVB-hash MATCH over its prefix; no restore exercised (BLOCKED) | Dedicated `recovery` partition reported | PARTIAL (existence/purpose); BLOCKED (route) | A recovery partition existing does not prove a usable restore route for a modified candidate |
| Runtime / KernelSU manager | Compile-only CI evidence (#346/#349); manager target KernelSU Next Stable 3.4.2 build 33355, UAPI 5 (patched) | Boot completed = 1 for the currently running system; no manager/module test | NOT TESTED | Custom-kernel boot, manager operation and module loading were not tested |

## 1. Kernel release match does not prove boot compatibility

The exact release-string match (`4.19.191-28847731-abT225XXSBEYE4`) on the live device, in the stock kernel banner, and in the CI build/vermagic is a PASS for identity. It does **not** prove that the KernelSU Next build would boot on this device. Missing proofs include, among others: runtime DTB/DTBO selection and application, ramdisk/first-stage behaviour with the modified kernel, Samsung SignerVer02 trailer acceptance for boot/dtbo images, AVB acceptance of modified bytes, dm-verity state, rollback enforcement, partition capacity fit (live sizes UNKNOWN), loaded-module runtime behaviour, and any peripheral/runtime validation. The stock and CI kernel binaries also differ in size/hash (stock decompressed Image 32,518,160 B vs CI decompressed 32,651,264 B in the C10 build audit), so this is a release/config-level match, not binary equivalence.

## 2. Static ABI parity does not prove runtime module compatibility

PASS (static) means the recorded CRC/`__versions` comparison found 0 mismatches. Runtime loading on the live kernel is NOT TESTED: `/proc/modules` and `/sys/module` are Permission denied without root, no module load was attempted, and C12 does not claim the vendor modules load (or fail to load) at runtime. The three duplicate-export warnings and the RWE LOAD segment are recorded build-quality risks (PARTIAL); no live impact is established either way.

## 3. Partition presence does not prove content equivalence

Every listed live partition (`boot`, `recovery`, `dtbo`, `vbmeta`, `vbmeta_system`, `vbmeta_vendor`, `super`, `userdata`) matches an expected name/role, with the `vbmeta_vendor` purpose exception noted in the live report. No live partition size or hash is available, so no live partition is shown byte-identical to its AP counterpart. In particular, the live `dtbo` partition is not shown to contain the AP DTBO payload (with its SignerVer02 trailer), and the live `vbmeta*` partitions are not shown to contain the AP vbmeta images analysed in C9/C10.

## 4. No-root diagnostics are not an incompatibility finding

The Permission denied results and the missing `/proc/config.gz` limit observation (live config, loaded modules, partition sizes, cmdline). They neither support nor refute build compatibility. C12 records them as BLOCKED observability, and no workaround or root attempt was made.

## Result

**PARTIAL static compatibility (release, config parity vs AP stock config, DTBO payload identity, static ABI); runtime, live-content equivalence, DTBO selection/signature, AVB trust and modified-boot acceptance remain BLOCKED / NOT TESTED / UNKNOWN. Overall decision remains HOLD (see C12_REMAINING_BLOCKERS.md).**
