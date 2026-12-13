# Stock boot image report — SM-T225 T225XXSBEYE4

## Inputs and integrity

- Firmware directory: `/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/`
- AP archive: `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`
- AP size: **5,915,494,525 bytes**
- AP SHA-256: `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`
- Loose `boot.img.lz4`: **17,473,492 bytes**, SHA-256 `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df`
- AP member `boot.img.lz4`: same size and same SHA-256 as the loose file.
- `tar -tf` / `tar -tvf` succeeded and enumerated the AP archive.

## Firmware-directory inventory

Entries below are files in the requested firmware directory whose path, size and SHA-256 were read-only checked on the Android shell. Only the named main AP supplied boot, recovery, DTBO, VBMeta and super component data; the companion BL/CP/CSC files were inventory-only. The separate `no recavery/AP.tar` is explicitly **excluded** from compatibility, extraction, boot, DTBO, VBMeta, super, and recovery analysis.

History review found earlier read-only inventory commands did hash that separate archive and list its TAR members. No component was extracted from it or used in the analysis; those archive-specific inventory results are excluded from this report and from `SHA256SUMS.txt`. All AP component extraction commands in this audit used the exact named `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5` as the input path. No later checks use the excluded archive.

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5` | 5,915,494,525 | `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f` |
| `BL_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 2,150,510 | `540b93db4277de720ec0b5e8875f14b205ffe2fb4664c61885fab3a390814a29` |
| `CP_T225XXSBEYE4_CP30255425_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 30,341,228 | `e8c586aa7e4fa0f3bfb586df0dbeb97e47ce2d34602bbb642938b95c5ac6776d` |
| `CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 212,060,262 | `e3e34a64f0865c4b6227bdb216b64a09a49b4f652591f04a00b5b8f23e40fb93` |
| `HOME_CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5` | 212,029,547 | `79475e5c7f04d05f40c8908f82e46fd1f6f9df769a6f4e28fe35b9731d4a9ba0` |
| `boot.img.lz4` | 17,473,492 | `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df` |
| `recovery.img` | 6,325,789 | `2cced05aa876b3a343fcea3d25b1fafae2b133f59cabb66570856aa0537c625d` |
| `optics.img` | 2,314,376 | `dd4f6ad7067d46a956cdfdceaa8f87540d3f75fc3778658627931487b518b0f8` |
| `optics.img.lz4` | 381,827 | `3be48f2590e6f9303b9dfe0487afafb256058de52780a79de2a99b543155adb6` |
| `_FirmwareInfo_Samfw.com.txt` | 719 | `80daa81f48e8928827f804a34156f9d7cf2df2d7dc6160748d3b4296c674146f` |
### TAR.MD5 result: PASS (footer consistency)

The last 125 bytes are exactly the checksum suffix: 32 lowercase hexadecimal characters, two spaces, the expected AP basename with `.tar`, and one newline. There are no bytes after that newline:

```text
acc020a7f93f9e6f0d812e7a9b89bf39  AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar
```

The AP is 5,915,494,525 bytes (`size % 512 = 125`), so the suffix begins at byte offset 5,915,494,400. That offset is 512-byte aligned (`offset % 512 = 0`). `head -c 5915494400 "$AP" | md5sum` returned `acc020a7f93f9e6f0d812e7a9b89bf39`, exactly matching the footer. `tar -tf "$AP"` exited 0 and listed 15 entries; the last 1,024 bytes of the aligned TAR prefix were zero terminator blocks. **PASS:** the footer verifies the exact aligned TAR prefix. This is an internal checksum, not a cryptographic signature or proof that the AP came from Samsung. No independent trusted mirror checksum was obtained, and the archive was not uploaded elsewhere.

**Correction:** an earlier version of this report recorded `1ba402198e8cfd987829e8d3ee86b8e2` and called the footer a failure. That result cannot be reproduced against the current file: its size and SHA-256 are unchanged, and the exact boundary-based calculation above matches the footer. The earlier FAIL was erroneous; its cause is not established.

## Android boot header fields

`boot.img.lz4` begins with LZ4 frame magic `04 22 4d 18`. Its first block-size word is `0x80100000`: high bit set means the first block is uncompressed, with length `0x00100000` (1,048,576 bytes). Its first bytes are `ANDROID!`. The complete frame was subsequently tested and decompressed with the temporary LZ4 v1.10.0 ARM64 static decoder described below.

The frame sizes below were read from the headers and then independently compared with the actual output lengths after full-frame decompression. For each member, `lz4 -t` exited 0 (including frame content-checksum validation where present), and `lz4 -d` exited 0:

| AP member | `xxd -l 16` result | Compressed-member SHA-256 | LZ4 declared content size | Result |
|---|---|---|---:|---|
| `boot.img.lz4` | `04224d186c600000000200000000b600` | `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df` | 33,554,432 (`0x02000000`) | Actual output 33,554,432; **PASS** |
| `recovery.img.lz4` | `04224d186c600000500200000000a000` | `ddcf2bf01eed1f34553393d0b394cefaf119e58e9b5be570160f00847dc95da9` | 38,797,312 (`0x02500000`) | Actual output 38,797,312; **PASS** |
| `vbmeta.img.lz4` | `04224d186c40001d000000000000802c` | `1ca9914b9391b321293f763e6b05903b88daae58866239c96c117170f9568501` | 7,424 (`0x1d00`) | Actual output 7,424; **PASS** |
| `dtbo.img.lz4` | `04224d186c40a0a20000000000002031` | `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8` | 41,632 (`0xa2a0`) | Actual output 41,632; **PASS** |
| `vbmeta_system.img.lz4` | `04224d186c40400e000000000000d878` | `cca1998ecb0e0c9f0c3fb1c934ab228a9bec66a93cf08edfaf3ec7ccc562c565` | 3,648 (`0x0e40`) | Actual output 3,648; **PASS** |

| Field | Observed value | Status |
|---|---:|---|
| Android boot magic | `ANDROID!` | **PASS** |
| Header version | `2` | **PASS** |
| Header size | 1,660 bytes | **PASS** |
| Page size | 2,048 bytes | **PASS** |
| Kernel size | 15,842,433 bytes | **PASS** |
| Kernel load address | `0x40080000` | **PASS** |
| Ramdisk size | 1,480,439 bytes | **PASS** |
| Ramdisk load address | `0x51b00000` | **PASS** |
| Second-stage size | 0 | **PASS** |
| Tags address | `0x47880000` | **PASS** |
| Recovery DTBO size / offset | 0 / 0 | **PASS** |
| Embedded DTB size / address | 407,377 bytes / `0x47880000` | **PASS** |
| Product name | `SRPTL16A011` | **PASS** |
| OS version raw field | `0x18000195` | **PASS (raw value)** |
| OS version interpretation | Android 12.0.0, patch level 2025-05 under standard Android encoding | **WARNING** |
| Kernel payload prefix | gzip magic `1f 8b 08` at boot-image offset 2,048 | **PASS (prefix only)** |

The header OS-version field's major version appears to encode Android 12 although the AP basename carries `OS14` and CI targets Android 14. This is a metadata discrepancy to reconcile against `super.img` build properties; it is not, by itself, proof that the kernel or firmware is incompatible.

### Full LZ4 extraction results

The AP members were extracted with `tar -xOf "$AP" "$member" > "$D/$member"` into `/data/local/tmp/t225-offline-audit-20261213/`, not into the firmware directory. The extracted compressed hashes match the AP-member hashes. Each was tested using `"$D/lz4" -t "$D/$member"` and decompressed using `"$D/lz4" -d "$D/$member" "$D/$output"`; both commands returned exit code 0 for each member.

| AP member | Extracted LZ4 size / SHA-256 | Decompressed size / SHA-256 | Result |
|---|---|---|---|
| `boot.img.lz4` | 17,473,492 / `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df` | 33,554,432 / `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` | **PASS** |
| `recovery.img.lz4` | 29,303,278 / `ddcf2bf01eed1f34553393d0b394cefaf119e58e9b5be570160f00847dc95da9` | 38,797,312 / `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45` | **PASS** |
| `dtbo.img.lz4` | 15,436 / `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8` | 41,632 / `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` | **PASS** |
| `vbmeta.img.lz4` | 3,399 / `1ca9914b9391b321293f763e6b05903b88daae58866239c96c117170f9568501` | 7,424 / `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852` | **PASS** |
| `vbmeta_system.img.lz4` | 2,707 / `cca1998ecb0e0c9f0c3fb1c934ab228a9bec66a93cf08edfaf3ec7ccc562c565` | 3,648 / `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b` | **PASS** |

Tool provenance: `lz4` was absent from Android's executable PATH. LZ4 v1.10.0 source archive from `https://github.com/lz4/lz4/archive/refs/tags/v1.10.0.tar.gz` had SHA-256 `537512904744b35e232912055ccf8ec66d768639ff3abe5788d90d792ec5f48b` (387,114 bytes). It was built as a static ARM64 executable with `make -C programs lz4-release LDFLAGS=-static`; the resulting 896,784-byte binary SHA-256 is `c536c0f0f6c035ae8c3c078b332402a64aaf14947ccb3e6d070a3d935e1ac66d`. Its `--version` output was `*** lz4 v1.10.0 64-bit multithread`; the same hash was verified after transfer to the Android temporary directory. No original firmware file was overwritten.

### Boot section extraction and stock-kernel checks

`boot.img.raw` is 33,554,432 bytes, SHA-256 `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`. Header magic/version/page-size and component sizes were read with `xxd` and `od` from that verified raw output. Using page size 2,048 and the header sizes, section boundaries are:

| Section | Offset | Header size | Page-aligned span | Extracted result |
|---|---:|---:|---:|---|
| Kernel | 2,048 | 15,842,433 | 15,843,328 | `kernel.gz`, SHA-256 `f31da5ca3c72b62b766f4896f0afcea5057c136501dd2544b57eb6b5cd1b973b` |
| Ramdisk | 15,845,376 | 1,480,439 | 1,480,704 | `ramdisk.img`, SHA-256 `13cc409d423b1f3033437d5a4d3e2776ed684f895c199a1efb9d0bfbbf029529` |
| Embedded DTB container | 17,326,080 | 407,377 | 407,552 | `embedded-dtb.img`, SHA-256 `3088df2ca4cd90a15bf5ab7e51dc70f80567411e7b1ca75c9970a64a9c456504` |

The extracted `kernel.gz` is exactly the header-declared 15,842,433 bytes. `gzip -t "$D/kernel.gz"` exited 0; `gzip -dc "$D/kernel.gz" > "$D/kernel.uncompressed"` produced 32,518,160 bytes, SHA-256 `a4be3803f1be533ad91e70be1be99a30c0f470bac2e0e6bc672e852ccb417eb5`. `xxd -p -s 56 -l 4 "$D/kernel.uncompressed"` returned `41524d64` (`ARMd`), and `strings` returned:

```text
Linux version 4.19.191-28847731-abT225XXSBEYE4 (dpi@SWDM8605) ... #1 SMP PREEMPT Tue May 13 16:25:03 KST 2025
```

The ramdisk blob passed `gzip -t`; its decompressed newc cpio payload is 3,260,416 bytes, SHA-256 `89da2eb213c3812fdee7b240fea3e01397258fe97d928a3ce0698935e1d39b96`. `cpio -it < "$D/ramdisk.cpio"` exited 0 and listed 15 entries. The embedded DTB container's bytes were hashed, but its internal container was not decoded in this pass.

The stock kernel contains `IKCFG_ST` at offset 17,937,528 and `IKCFG_ED` at 17,973,420. The compressed config was extracted from those bounded markers, passed `gzip -t`, and expanded to 158,701 bytes, SHA-256 `f5bd65e8a5afd0aafefcd66923f13ab752c4b531e8a34ad3e57017f735adf984` (5,877 lines). It includes `CONFIG_ARM64=y`, `CONFIG_MTK_PLATFORM="mt6765"`, `CONFIG_MODULES=y`, `CONFIG_MODVERSIONS=y`, and `CONFIG_LOCALVERSION=""`.

The stock and CI configs were compared after sorting only active and disabled `CONFIG_*` assignments (to ignore source-order/comment differences), then using `diff -u`. Against the CI stock baseline (158,741 bytes, SHA-256 `f3c1abb890b372979932b3f629e821790f4d7b01438792115107bea9fd70252c`), the only normalized difference is that the baseline explicitly contains `# CONFIG_KSU is not set`, which is absent from the embedded stock config. Against the CI KernelSU config (158,909 bytes, SHA-256 `635706796289b723ce5ad748a5024e07ca0078081ba05ca8723cf67399f45009`), the normalized diff contains six changed KSU entries and no non-KSU symbol changes: `CONFIG_KSU=y`, `CONFIG_KSU_MANUAL_HOOK=y`, and four KSU options disabled. `diff` returned 1 for these expected content differences; other exit codes were treated as errors.

### Current AP DTBO and VBMeta values

The decompressed `dtbo.img.raw` begins with Android DT table magic `d7b7ab1e`. Its big-endian header reports `total_size=37,421`, `header_size=32`, `entry_size=32`, `entry_count=1`, `entries_offset=32`, `page_size=2,048`, `version=0`. The sole entry is `dt_size=37,357`, `dt_offset=64`; extracting exactly that entry produced a 37,357-byte FDT with SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`. This is an exact SHA-256 match to CI artifact `mt8768t_gta7lite_eur_open_00.dtb` (same size/hash). The frame output is 41,632 bytes, 4,211 bytes longer than the DT table's `total_size`; those trailing bytes were not identified and remain a structural follow-up item. The matching overlay hash confirms byte identity, not bootloader selection or runtime application.

The correctly extracted `vbmeta.img.raw` (7,424 bytes, SHA-256 `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852`) and `vbmeta_system.img.raw` (3,648 bytes, SHA-256 `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b`) both begin with `AVB0`. This confirms the magic after the AP-member SHA and LZ4 frame checks; **BLOCKED:** signature verification, descriptor/chain interpretation, trusted-key validation, rollback policy, and digest checks were not run.

The loose directory also contains `recovery.img` (6,325,789 bytes, SHA-256 `2cced05aa876b3a343fcea3d25b1fafae2b133f59cabb66570856aa0537c625d`), whereas the AP's `recovery.img.lz4` frame declares 38,797,312 decompressed bytes. **BLOCKED:** the loose recovery file was not proven to be a decompression of this AP member and must not be used as a matching substitute.

### Boot command line (from header)

```text
bootopt=64S3,32N2,64N2 androidboot.tag=TabA7lite_Huaqin_BSP_20210408174009 loop.max_part=7
```

This is the header cmdline field only. Bootconfig, DT-provided arguments, bootloader-added arguments, and runtime `/proc/cmdline` were not inspected.

## AP archive member inventory

Sizes are those reported by `tar -tvf`; hashes are SHA-256 of extracted/streamed member bytes where listed.

| AP member | Size (bytes) | SHA-256 | Status |
|---|---:|---|---|
| `boot.img.lz4` | 17,473,492 | `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df` | **PASS** member/loose match |
| `recovery.img.lz4` | 29,303,278 | `ddcf2bf01eed1f34553393d0b394cefaf119e58e9b5be570160f00847dc95da9` | **PASS** hash |
| `super.img.lz4` | 3,654,747,835 | `4c18da01183e0ce737d3cff103d8f622ae9baf5e74624f41b6430a2364c10f38` | **PASS** hash; internals not decoded |
| `userdata.img.lz4` | 1,125,537,541 | `4ab55e12272eb5a1cbefabcbdaab9c1e28809a01f212cb33e9c95c6c5cc8d546` | **PASS** hash; not decoded |
| `vbmeta.img.lz4` | 3,399 | `1ca9914b9391b321293f763e6b05903b88daae58866239c96c117170f9568501` | **PASS** hash; AVB parsing blocked |
| `dtbo.img.lz4` | 15,436 | `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8` | **PASS** hash; overlay parsing blocked |
| `gz-verified.img.lz4` | 1,118,557 | `cfd803a08986f40758afbbbed970639e5e6a3e883155e7484450c9037d6375ba` | **PASS** hash |
| `spmfw-verified.img.lz4` | 12,037 | `d0afcb243ba99e9c88d592a23b3a595de113837b270abdaa676b70cf8fd5e387` | **PASS** hash |
| `scp-verified.img.lz4` | 171,332 | `5f6cb08182493e6d80699a6b0fa3afa6df4e6d8e0dfe0b2ac953ee5e26307452` | **PASS** hash |
| `sspm-verified.img.lz4` | 429,944 | `d4877ceb7f74600734473eea2dab3e743f451beda51f22f0664c5157d786f620` | **PASS** hash |
| `tee-verified.img.lz4` | 412,111 | `6029b2f4b86d0f0fc9ec8a07aa2a1a44c26e8b84deeeca7f9a4b7f65b9ec3689` | **PASS** hash |
| `tzar.img.lz4` | 2,401,798 | `6b5a54f9d8f7e4cf288222460b1c91a02f068c267e917e6e696ef9a651057e67` | **PASS** hash |
| `vbmeta_system.img.lz4` | 2,707 | `cca1998ecb0e0c9f0c3fb1c934ab228a9bec66a93cf08edfaf3ec7ccc562c565` | **PASS** hash; AVB parsing blocked |
| `meta-data/fota.zip` | 1,083,846,510 | `bf1413761b61caa473394e679765998e65a15082622a042197d751d0f4b531da` | **PASS** hash |

## Extraction and tooling boundary

The Android shell ran on `TECNO LH7n`. `/system/bin/tar`, `gzip`, and `sha256sum` were available; an `lz4` executable was not. A static AArch64 LZ4 v1.10.0 binary was built from the upstream source archive and copied into `/data/local/tmp/t225-offline-audit-20261213/`. The exact AP members were extracted with `tar -xOf` into that temporary directory, checked against their AP-member SHA-256 values, tested with `lz4 -t`, and decompressed there. Original firmware files were not overwritten. The AP SHA-256 was rechecked after extraction and remained `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`.

The temporary LZ4 transfer and config-comparison bundle were generated solely to run offline tools on the host. No firmware file was uploaded to a third-party service. The separate `no recavery/AP.tar` was not used for any command or evidence in this update.

The Android shell identity returned `getprop ro.product.model` = `TECNO LH7n`, `getprop ro.build.fingerprint` = `TECNO/LH7n-RU/TECNO-LH7n:14/UP1A.231005.007/250416V782:user/release-keys`, and `uname -a` = `Linux localhost 5.10.209-android12-9-00016-g7c6bbcca33e1-ab12029497 ... aarch64`. These are live command results, not file-backed firmware evidence. **BLOCKED:** the connected physical device is not the target SM-T225; no physical T225 properties or runtime results are available.

### Rejected earlier VBMeta transfer

An earlier text-transfer attempt yielded local SHA-256 `180a550cc4d4e6e9afa6e2e32195d39a67b67579ce00e9fca167b589a1419e09`, not the exact AP member's `1ca9914b9391b321293f763e6b05903b88daae58866239c96c117170f9568501`; its apparent `AVB0` output remains rejected. The later result above is independent: exact AP member extracted on the Android host, matching input SHA, full LZ4 test/decompression, and raw output hash recorded. Only the raw `AVB0` magic is accepted from that verified extraction; no AVB signature or descriptor conclusion is inferred.

**Remaining BLOCKED:** decoding the 4,211 trailing bytes beyond the DT table's declared size; interpreting the embedded boot DTB container; full AVB descriptors/signatures/chains/trusted-key and rollback verification; `super.img.lz4` internals and system build properties; actual SM-T225 bootloader/runtime behavior and recovery readiness.

### Exact command record

The Android commands below ran on the TECNO LH7n. `$AP` was set to the exact main AP path printed in the evidence index; `$D=/data/local/tmp/t225-offline-audit-20261213`. No command referenced the excluded archive.

```sh
stat -c 'size=%s bytes path=%n' "$AP"
sha256sum "$AP"
tail -c 125 "$AP" | xxd -g 1
expr 5915494525 % 512
expr 5915494400 % 512
head -c 5915494400 "$AP" | md5sum
tar -tf "$AP" >/dev/null
tar -tf "$AP" | wc -l
```

For each of `boot.img.lz4 recovery.img.lz4 dtbo.img.lz4 vbmeta.img.lz4 vbmeta_system.img.lz4`:

```sh
tar -xOf "$AP" "$f" > "$D/$f"
stat -c '%n %s bytes' "$D/$f"
sha256sum "$D/$f"
xxd -p -l 16 "$D/$f"
"$D/lz4" -t "$D/$f"
"$D/lz4" -d "$D/$f" "$D/${f%.lz4}.raw"
stat -c '%n %s bytes' "$D/${f%.lz4}.raw"
sha256sum "$D/${f%.lz4}.raw"
```

Boot-section commands (sizes and page counts are from the verified v2 header):

```sh
dd if="$D/boot.img.raw" of="$D/kernel.aligned" bs=2048 skip=1 count=7736
head -c 15842433 "$D/kernel.aligned" > "$D/kernel.gz"
dd if="$D/boot.img.raw" of="$D/ramdisk.aligned" bs=2048 skip=7737 count=723
head -c 1480439 "$D/ramdisk.aligned" > "$D/ramdisk.img"
dd if="$D/boot.img.raw" of="$D/embedded-dtb.aligned" bs=2048 skip=8460 count=199
head -c 407377 "$D/embedded-dtb.aligned" > "$D/embedded-dtb.img"
gzip -t "$D/kernel.gz"
gzip -dc "$D/kernel.gz" > "$D/kernel.uncompressed"
xxd -p -s 56 -l 4 "$D/kernel.uncompressed"
toybox strings "$D/kernel.uncompressed" | grep -m 1 'Linux version '
gzip -t "$D/ramdisk.img"
gzip -dc "$D/ramdisk.img" > "$D/ramdisk.cpio"
cpio -it < "$D/ramdisk.cpio" > "$D/ramdisk-cpio-list.txt"
```

The embedded config markers were located with `toybox grep -aob 'IKCFG_ST\|IKCFG_ED' "$D/kernel.uncompressed"`; the bounded gzip bytes were extracted with `dd if="$D/kernel.uncompressed" bs=4096 skip=4379 2>/dev/null | tail -c +1153 | head -c 35884 > "$D/stock-config.gz"`, then `gzip -t "$D/stock-config.gz"` and `gzip -dc "$D/stock-config.gz" > "$D/stock.config"`. For semantic comparison, active/disabled config assignments were filtered with `grep -E '^(CONFIG_[A-Za-z0-9_]+=|# CONFIG_[A-Za-z0-9_]+ is not set)'`, sorted, and compared using `diff -u`. Exit code 1 represented expected differences; other nonzero codes were errors.
