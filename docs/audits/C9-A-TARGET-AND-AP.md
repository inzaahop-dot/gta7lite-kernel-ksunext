# C9-A — target identity, AP integrity, super/LP and ext4 properties

Date: 2026-12-13
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 (`gta7lite`), firmware T225XXSBEYE4
Scope: read-only. No partition was mounted or written, no device was flashed.

## Source AP

`/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`

| Property | Value |
|---|---|
| Size | 5,915,494,525 bytes |
| SHA-256 | `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f` |

Only this main AP was used. `no recavery/AP.tar` and `AVB-HEX-DUMP.txt` were not read or used.

## AP footer MD5 — internal consistency PASS

The final 125 bytes are the Samsung/Odin footer: 32 ASCII hex characters, two spaces, the
exact `.tar` basename (90 characters) and a newline.

```sh
N=$(stat -c %s "$AP")                       # 5915494525
MB=$(awk "BEGIN{printf \"%d\", $N/1048576}") # 5641
REM=$(awk "BEGIN{printf \"%d\", $N%1048576}")# 477309
tail -c 125 "$AP" | head -c 32              # stored footer digest
{ dd if="$AP" bs=1048576 count=$MB;
  dd if="$AP" bs=1048576 skip=$MB | head -c $((REM-125)); } | md5sum
```

| Check | Value |
|---|---|
| Stored footer MD5 | `acc020a7f93f9e6f0d812e7a9b89bf39` |
| MD5 of the first 5,915,494,400 bytes (tar body) | `acc020a7f93f9e6f0d812e7a9b89bf39` |
| Result | **MATCH** |

This proves the archive body is internally consistent with its footer. It is **not** proof of
Samsung origin or of a trusted signature; no externally trusted reference was compared
(**authenticity BLOCKED**).

## AP members used

Member hashes were recomputed after extraction from the AP; each transfer to the analysis
chroot was verified byte-for-byte before use.

| Member | Size | SHA-256 |
|---|---:|---|
| `boot.img.lz4` | 17,473,492 | `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df` |
| `dtbo.img.lz4` | 15,436 | `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8` |
| `recovery.img.lz4` | 29,303,278 | `ddcf2bf01eed1f34553393d0b394cefaf119e58e9b5be570160f00847dc95da9` |
| `vbmeta.img.lz4` | 3,399 | `1ca9914b9391b321293f763e6b05903b88daae58866239c96c117170f9568501` |
| `vbmeta_system.img.lz4` | 2,707 | `cca1998ecb0e0c9f0c3fb1c934ab228a9bec66a93cf08edfaf3ec7ccc562c565` |
| `super.img.lz4` | 3,654,747,835 | `4c18da01183e0ce737d3cff103d8f622ae9baf5e74624f41b6430a2364c10f38` |

Decoded images (full LZ4 frame decode, `lz4 -t`/`lz4 -d` exit 0):

| Image | Size | SHA-256 |
|---|---:|---|
| `boot.img` | 33,554,432 | `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` |
| `dtbo.img` | 41,632 | `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` |
| `recovery.img` | 38,797,312 | `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45` |
| `vbmeta.img` | 7,424 | `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852` |
| `vbmeta_system.img` | 3,648 | `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b` |

`super.img.lz4` was decoded to a 5,850,821,896-byte Android sparse image and validated by
`lz4`; `simg2img` expanded it to `super.raw` (6,094,323,712 bytes, SHA-256
`e11545c4447b13e56692b6fc700b209329faa44616ee49ffb9d06d06142aa899`).

## LP metadata (read-only parse)

`lpdump` on `super.raw`: metadata version 10.0, max size 65,536, slot count 2, header flags
none, group `main` maximum 6,090,129,408 bytes, block device `super` first sector 2,048,
size 6,094,323,712 bytes.

| Partition | Group | Extent (sectors) | Extent start | Bytes |
|---|---|---|---:|---:|
| `system` | main | 0..7,013,927 | 2,048 | 3,591,131,136 |
| `odm` | main | 0..8,495 | 7,016,448 | 4,349,952 |
| `product` | main | 0..2,692,351 | 7,026,688 | 1,378,484,224 |
| `system_ext` | main | 0..535,951 | 9,719,808 | 274,407,424 |
| `vendor` | main | 0..1,243,703 | 10,256,384 | 636,776,448 |

All five partitions are `readonly`, single linear extents, unsuffixed (slot A layout), no
`_a`/`_b` suffixes in the metadata.

## ext4 filesystems and property readback — PASS

Each partition was extracted with `lpunpack` from the verified `super.raw`. All five images
carry ext4 magic `0xEF53` at filesystem offset 1,080. The ext4 block count of each image
multiplied by 4,096 equals exactly the AVB `Image Size` of the matching hashtree descriptor,
which shows the extracted data region is the complete partition data region described by AVB:

| Partition | ext4 blocks | blocks × 4,096 | AVB image size |
|---|---:|---:|---:|
| `system` | 862,886 | 3,534,381,056 | 3,534,381,056 |
| `vendor` | 152,989 | 626,642,944 | 626,642,944 |
| `odm` | 1,024 | 4,194,304 | 4,194,304 |
| `system_ext` | 65,916 | 269,991,936 | 269,991,936 |
| `product` | 331,212 | 1,356,644,352 | 1,356,644,352 |

Property files were read directly from the ext4 images with `debugfs` (`-R "cat /system/build.prop"`
etc.), read-only, no mount:

| Property | Value | Source |
|---|---|---|
| `ro.product.<partition>.model` / `.device` / `.name` | `SM-T225` / `gta7lite` / `gta7litexx` — identical in system, vendor, product and odm | system / vendor / product / odm |
| `ro.build.version.release` / `sdk` | `14` / `34` | system, product |
| `ro.build.id` / `ro.build.display.id` | `UP1A.231005.007` / `UP1A.231005.007.T225XXSBEYE4` | system |
| `ro.build.version.incremental` | `T225XXSBEYE4` | system |
| `ro.build.version.security_patch` | `2025-05-01` | system |
| `ro.build.date` | `Tue May 13 16:26:16 KST 2025` | system |
| `ro.build.type` / `ro.build.tags` | `user` / `release-keys` | system |
| `ro.build.flavor` / `ro.build.2ndbrand` | `gta7litexx-user` / `true` | system |
| `ro.system.build.fingerprint` | `samsung/gta7litexx/gta7lite:14/UP1A.231005.007/T225XXSBEYE4:user/release-keys` | system |
| `ro.product.build.fingerprint` | `samsung/gta7litexx/gta7lite:14/UP1A.231005.007/T225XXSBEYE4:user/release-keys` | product |
| `ro.vendor.build.fingerprint` | `samsung/gta7litexx/gta7lite:12/SP1A.210812.016/T225XXSBEYE4:user/release-keys` | vendor |
| `ro.odm.build.fingerprint` | `samsung/gta7litexx/gta7lite:12/SP1A.210812.016/T225XXSBEYE4:user/release-keys` | odm |
| `ro.vendor.build.version.sdk` / `ro.odm.build.version.sdk` | `31` / `31` | vendor / odm |
| `ro.board.platform` | `mt6765` | vendor |
| `ro.product.board` | `gta7lite` | vendor |

No `ro.build.*csc*`, `skz`, or region property was found in the five property files; the
SKZ label comes only from the AP path (`SAMFW.COM_SM-T225_SKZ_...`). Region selection
therefore remains a bootloader question (C9-B), not a property question.

## Host caveat

The analysis host was a TECNO LH7n (Android shell uid 2000), not an SM-T225. All target
identity above comes from the AP payload, not from the host. No target bootloader,
verified-boot decision or runtime behavior was observed.

## Result

**PASS (target identity and AP internal integrity); PASS (ext4 readback and property
identity); BLOCKED (AP origin authenticity without a trusted external reference).**
