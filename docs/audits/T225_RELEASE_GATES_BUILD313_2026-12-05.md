# SM-T225 KernelSU Next — release gates (Build #313, 2026-12-05)

## Current disposition

**HOLD — DO NOT FLASH.**

Build #313 is the latest successful compile-only result. Compilation and the recorded static preflight pass, but no modified boot image has been produced, authenticated, accepted by the Samsung bootloader, or tested on the tablet. This document supersedes the older Build #310 gate matrix for current status; it does not erase the historical Build #310 evidence.

## Gate matrix

| Gate | Status | Evidence / remaining work |
|---|---|---|
| Exact target identity | PASS | SM-T225 LTE / gta7lite, Android 14, firmware T225XXSBEYE4, MT6765, Linux 4.19.191. |
| Samsung source inputs | PASS | Pinned Samsung OSRC base and T225 BEYE4 delta are downloaded and hash-checked by the build workflow. |
| CSC archive integrity | PASS | Original Download.7z SHA-256 and extracted CSC SHA-256 verified; appended CSC TAR.MD5 digest matches the 212,060,160-byte TAR payload. |
| PIT extraction and structure | PASS | One regular GTA7LITE_EUR_OPEN.pit found in CSC; 7,932 bytes, 56 entries; SHA-256 recorded in the [PIT geometry audit](T225_REAL_PIT_GEOMETRY_2026-12-03.md). |
| Partition geometry | PASS WITH SCOPE LIMIT | Device-specific 512-byte sector interpretation cross-checked against stock image lengths and contiguous ordinary partition boundaries. Does not prove AVB or bootloader policy. |
| Kernel compilation | PASS — BUILD #313 | [Run #313](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47557314652), all 34 steps successful. |
| Kernel image format / release | PASS — BUILD #313 | Image.gz integrity, ARM64 header and exact release `4.19.191-28847731-abT225XXSBEYE4` validated. |
| Kernel config parity | PASS — BUILD #313 | Exactly six KSU-related differences; zero unexpected non-KSU changes. |
| Kernel module ABI | PASS — BUILD #313 | 12,601 exports; zero missing symbols; zero CRC mismatches; module_layout symbol types match. |
| Module static preflight | PASS — BUILD #313 | Nine ARM64 modules; target vermagic matches. Runtime module loading is not claimed. |
| Stock vendor module comparison | PASS — STATIC INVENTORY ONLY | The audited stock vendor set has ten modules. Only `trace_mmstat.ko` overlaps the nine Build #313 outputs. Keep the stock vendor module set unchanged; the other eight build outputs are not an approved replacement bundle. |
| Duplicate-export warnings | REVIEW NOTE | `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init` remain reported. The optional MT6359 module providers are absent from the audited stock vendor module set; do not add those modules on the basis of compilation alone. |
| DTB / DTBO static checks | PASS — BUILD #313 | Compiled target DTB archived; DTBO overlay structure, Samsung / MT8768T compatibles, fragments, fixups and symbols passed static checks. Device-side application is not tested. |
| Embedded kernel headers | PASS — BUILD #313 | CONFIG_IKHEADERS archive present; 8,798 entries; deterministic archive audit passed. |
| Boot-chain input inventory | PARTIAL | Stock boot, recovery, DTBO, vbmeta and vbmeta_system sizes and SHA-256 values are recorded in [the boot-chain input inventory](T225_BOOT_CHAIN_INPUT_INVENTORY_2026-12-05.md). PIT geometry identifies vbmeta_vendor, but no payload was found in the extracted image set; the user also reports none in the AP archive. |
| Stock firmware AVB baseline | SELECTED CHECKS PREVIOUSLY REPORTED PASS | Earlier offline validation records vbmeta and vbmeta_system signatures self-verifying against their embedded keys, plus salted SHA-256 matches for stock boot (17,734,160-byte coverage) and recovery (29,616,656-byte coverage). Embedded-key self-verification does not prove Samsung trust. System/vendor hashtree verification was not performed because the logical images were absent from that earlier input set. See the expanded [boot-chain inventory](T225_BOOT_CHAIN_INPUT_INVENTORY_2026-12-05.md). |
| Modified KernelSU boot AVB authentication | NOT RUN / BLOCKED | Build #313 is compile-only and no candidate boot image was produced. Replacing the kernel changes bytes covered by the stock boot descriptor; stock descriptors cannot be assumed to authenticate modified bytes. No Samsung signing key or device-confirmed custom-key enrollment path is established. |
| Samsung bootloader acceptance | UNKNOWN / NOT TESTED | An unlocked bootloader alone does not establish acceptance of a modified image on this exact firmware. |
| Runtime boot and stability | NOT TESTED | No KernelSU candidate has been booted on the tablet. Suspend/resume, LTE, Wi-Fi, camera, audio, charging, touch and recovery runtime validation are absent. |
| Recovery path | NOT VALIDATED | No independently tested recovery procedure for this exact modified image is established. |
| Installable package | NOT APPROVED | Build #313 contains compile outputs and evidence only. No rebuilt boot image, authenticated package, or flashable installer is approved. |

## Build #313 immutable compile baseline

- Branch: `work/t225-beye4-lld-validation`
- Commit: `c06c6b0cdb7e674641ae8568dfd4807dc3ea9e41`
- Post-build report: [T225_BUILD313_POSTBUILD_AUDIT_2026-12-05.md](T225_BUILD313_POSTBUILD_AUDIT_2026-12-05.md)
- Artifact: `t225-beye4-kernelsu-compile-only`
- Artifact size: 35,268,956 bytes
- Artifact SHA-256: `8a6fea101789a64d6d55780658d3037e2367b63823e0d532561bbcce013b7416`
- KernelSU Next source: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`
- Manager target: KernelSU Next Stable 3.4.2, build 33355, UAPI 5
- Toolchain: pinned AOSP Clang r383902
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`

### Build size evidence

- Stock-config control Image.gz: 15,809,842 bytes
- KernelSU Image.gz: 15,869,254 bytes
- Compressed delta: +59,412 bytes
- Decompressed delta: +196,608 bytes

These values are a build-size comparison, not proof of partition fit or bootloader acceptance.

### Build #313 generated module inventory

Nine compile outputs:

- `sdhci-pltfm.ko`
- `sdhci.ko`
- `mt6359_battery.ko`
- `8250_of.ko`
- `dummy_hcd.ko`
- `trace_mmstat.ko`
- `tcp_htcp.ko`
- `tcp_westwood.ko`
- `mt6359-accdet.ko`

The previously audited stock vendor module inventory contains:

- `trace_mmstat.ko`
- `bt_drv_connac1x.ko`
- `wmt_drv.ko`
- `connfem.ko`
- `fmradio_drv_mt6631.ko`
- `gps_drv.ko`
- `wmt_chrdev_wifi.ko`
- `wlan_drv_gen4m.ko`
- `fpsgo.ko`
- `met.ko`

Only `trace_mmstat.ko` intersects. Preserve the stock vendor module set; do not install the other eight generated modules based only on their presence in the build artifact. The `sdhci-pltfm` module metadata names `sdhci` as a dependency, but that does not make either module part of the stock load set.

## Verified archive values retained from the prior gate audit

- `Download.7z` SHA-256: `e7faa0898e3c7612a2fc4c9323d5cd56d81f39b80927cd3d2440a93c29f87399`
- CSC TAR.MD5 member SHA-256: `e3e34a64f0865c4b6227bdb216b64a09a49b4f652591f04a00b5b8f23e40fb93`
- CSC footer MD5 (expected = computed): `293c4d9fb6e2c0bd7679bef4e92038a8`
- CSC TAR payload length used for MD5: `212060160` bytes
- PIT SHA-256: `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`

## Remaining release gates

1. Resolve the missing vbmeta_vendor payload from an authorized stock source, or obtain authoritative evidence of the actual partition contents; the supplied extracted image set and the user-reported AP archive inspection did not contain it. Until then, the read-only chain reconciliation remains partial.
2. When the tablet is available, collect exposed boot-state properties and boot/vbmeta partition metadata using the inspected read-only [evidence collector](../../tools/t225-readonly-boot-evidence.sh). This does not read partition contents or replace the missing vbmeta_vendor payload.
3. Establish a legitimate, device-compatible image verification/signing path. Do not treat the stock AVB baseline as authentication of modified bytes.
4. Establish how the exact Samsung bootloader policy treats a candidate image without disabling or bypassing verification.
5. Independently validate a recovery route before considering any device-side test.
6. Keep all runtime validation separate from static build evidence; no boot or module-load success is claimed.
7. Only then assess whether a reproducible, integrity-checked release package can be approved.

## Scope and safety boundary

All evidence summarized here is repository, archive, or CI analysis. No device partition was read or written during these checks. No flashing or bootloader operation was performed. **Do not flash Build #313 or treat it as a device-ready package.**


## Follow-up to live boot-chain metadata collection — 2026-12-05 23:54 MSK

The current-branch read-only collector was run on the SM-T225. It resolved `vbmeta_vendor` to `/dev/block/mmcblk0p41`, alongside the existing `boot`, `vbmeta`, `vbmeta_system`, `recovery`, `dtbo`, and `super` nodes.

This updates the **partition-node existence** portion of the boot-chain inventory gate: the live by-name node for `vbmeta_vendor` is confirmed present. It does not close the **payload/content** portion of that gate. The collector could not obtain live partition sizes (sysfs unavailable; `blockdev --getsize64` denied/unavailable) and intentionally did not read partition contents. The 64 KiB value remains sourced from the PIT geometry audit, not a live size measurement.

The standalone `vbmeta_vendor.img` payload remains absent from the previously inspected firmware image set and user-reported AP archive listing. No live AVB metadata from the `vbmeta_vendor` partition has been inspected, and no new cryptographic verification was performed.

### Gate status refinement

| Gate | Updated status | Scope |
|---|---|---|
| Live `vbmeta_vendor` by-name node | CONFIRMED PRESENT | Resolves to `/dev/block/mmcblk0p41` in the ordinary-shell by-name directory. |
| Live partition size | UNAVAILABLE | sysfs and `blockdev` metadata paths did not return a size. |
| Live `vbmeta_vendor` contents / AVB chain | NOT READ / NOT VERIFIED | No partition contents were accessed. |
| Standalone `vbmeta_vendor.img` firmware input | STILL MISSING | No payload was found in the previously inspected archive inputs. |
| Modified KernelSU boot authentication / bootloader acceptance | NOT RUN / UNKNOWN | No candidate boot image or legitimate signing path is established. |

The overall disposition remains **HOLD — DO NOT FLASH**. No compile workflow was run, no device partition was read or written, and no device setting was changed.
