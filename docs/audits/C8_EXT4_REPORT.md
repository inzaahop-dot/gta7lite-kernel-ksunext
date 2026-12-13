# C8-A — SM-T225 BEYE4 ext4 and Android property audit

Date: 2026-12-13
Result: **BLOCKED** — no ext4 filesystem was mounted or modified.

## Exact source identity

Only the main AP supplied for this audit was considered:

`/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`

| Input | Size | SHA-256 | Verification |
|---|---:|---|---|
| Main AP | 5,915,494,525 bytes | `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f` | On-device `stat -c '%s %n' "$AP"; sha256sum "$AP"` |
| AP member `super.img.lz4` | 3,654,747,835 bytes | `4c18da01183e0ce737d3cff103d8f622ae9baf5e74624f41b6430a2364c10f38` | `tar -xOf "$AP" super.img.lz4 \| sha256sum` |
| Decoded Android sparse `super.img` | 5,850,821,896 bytes | `67e60c1bf2ed54cadf58593e6e4bf3d8048b091268ad5013c5605da6e9870c4c` | Earlier full LZ4 decode; see C7 super report |
| Sparse-expanded analysis file | 6,094,323,712 bytes | `e11545c4447b13e56692b6fc700b209329faa44616ee49ffb9d06d06142aa899` | C7 Android sparse conversion and CRC check |

The AP and member hashes were rechecked on the TECNO LH7n for C8. The original AP was read only. The expanded file is a sparse-to-raw analysis representation; Android sparse `DONT_CARE` ranges are zero-filled and do not reproduce omitted original bytes.

## Partition and tool availability

C7 directly parsed checksum-checked LP metadata from the same decoded `super.img`. It describes five unsuffixed linear extents: `system`, `odm`, `product`, `system_ext`, and `vendor`. For each reconstructed extent, the 64-byte read at filesystem offset 1,024 contained ext4 superblock data and `s_magic` bytes `53 ef` at offset 1,080. This confirms ext4 signatures only; it is not a full filesystem check.

The Android shell ran on `TECNO LH7n`, not on the target tablet. The read-only availability probes were:

```sh
for x in lz4 debugfs e2fsck tune2fs fsck.ext4 ext4fuse python3 proot; do
  command -v "$x" || true
done
ls -ld /data/data/com.termux /data/data/com.termux/files/usr/bin
```

No executable path was returned for `debugfs`, `e2fsck`, `tune2fs`, `fsck.ext4`, `ext4fuse`, `python3`, or `proot`. Access to Termux's private executable directory was denied to Android shell (`Permission denied`). `/system/bin/e2fsdroid` was present but is not a read-only filesystem browser; it was not used. `fsck.erofs` was present but is for EROFS, not ext4. The available Android `lpdump --all` / `-s 0` / `-s 1` probes returned exit 66, `Failed to read metadata`; its JSON list disagreed with the directly parsed AP metadata and was excluded as partition evidence.

No ext4 partition was mounted, even read-only: a compatible ext4 reader was not available in the executing shell. No package was installed and no mount or write operation was attempted.

## Requested properties

| Path/property group | Result | Reason |
|---|---|---|
| `/system/build.prop` | **BLOCKED** | No safe ext4 reader was available to enumerate/read the partition. |
| `/vendor/build.prop` | **BLOCKED** | Same limitation. |
| `/product/build.prop` | **BLOCKED** | Same limitation. |
| `/odm/build.prop` | **BLOCKED** | Same limitation. |
| `ro.build.fingerprint`, product name / SKU, platform, Android release | **BLOCKED** | No property file was read; do not infer these from AP filename, LP names, or kernel strings. |
| Vendor API level and kernel compatibility properties | **BLOCKED** | No vendor/product property data was read. |
| Whole-filesystem integrity | **BLOCKED** | ext4 signatures are not a full `e2fsck`/reader validation. |

C12 reports official `avbtool 1.4.0` verification of five `vbmeta_system` hashtrees against supplied logical images and ties that audit to the same sparse-super digest. That is AVB evidence for those source images; it does not expose build properties or substitute for ext4 inspection.

## Conclusion

**EXT4 status: BLOCKED.** The AP-derived super identity, LP metadata and ext4 magic signatures are established, but no requested property values or full ext4 integrity results were obtained. A future read-only pass needs an ARM64 ext4-capable reader with an accessible image file. It must not mount the source writable or alter the AP.
