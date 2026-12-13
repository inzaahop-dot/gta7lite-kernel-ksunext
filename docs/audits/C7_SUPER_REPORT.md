# C7-A — SM-T225 BEYE4 SUPER audit

## Scope and evidence source

Read-only inspection on the TECNO LH7n of the main AP only:

`/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`

The AP SHA-256 is `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f` (5,915,494,525 bytes). Its aligned TAR prefix and appended MD5 were previously verified in the full static audit. That establishes internal archive consistency, not Samsung provenance. No file was read from `no recavery/AP.tar`; `AVB-HEX-DUMP.txt` was excluded.

## Component and decompression

| Check | Source / command | Observed value | Result |
|---|---|---|---|
| Extract AP member | `tar -xOf "$AP" super.img.lz4 > "$D/super.img.lz4"` | Main AP member | PASS |
| Source member identity | `sha256sum "$D/super.img.lz4"` | 3,654,747,835 bytes; SHA-256 `4c18da01183e0ce737d3cff103d8f622ae9baf5e74624f41b6430a2364c10f38` | PASS |
| Full LZ4 frame test | `lz4 -t "$D/super.img.lz4"` | Completed successfully | PASS |
| Decompress frame | `lz4 -d "$D/super.img.lz4" "$D/super.img"` | 5,850,821,896 bytes; SHA-256 `67e60c1bf2ed54cadf58593e6e4bf3d8048b091268ad5013c5605da6e9870c4c` | PASS |
| Android sparse structure | Parse sparse header and chunks | Block size 4,096; 0x16b400 blocks; 105 chunks | PASS |
| Sparse conversion | `simg2raw "$D/super.img" "$D/super.raw"` | Converter: `PASS chunks=105 bytes=6094323712 crc32=a310ac2b`; output 6,094,323,712 bytes; SHA-256 `e11545c4447b13e56692b6fc700b209329faa44616ee49ffb9d06d06142aa899` | PASS |

Sparse conversion reproduces the represented RAW chunks and validates the sparse image's declared CRC. It fills Android sparse `DONT_CARE` ranges with zeros; that reconstructed output is not evidence of the original values in omitted ranges. C12 separately reports five main logical-partition hashtrees verified against the same sparse-super SHA above; it reports `prism` and `optics` hashtree checks inconclusive because of `DONT_CARE` data.

## LP metadata

The raw image contains Android LP geometry at offsets 4,096 and 8,192. The geometry magic is `gDla`, structure size 52, metadata maximum 65,536 bytes, two metadata slots, and logical block size 4,096 bytes.

Four metadata copies at offsets 12,288, 77,824, 143,360, and 208,896 contain LP metadata magic `0x414c5030` (ASCII bytes `0PLA`) and the same table SHA-256:
`e6affc64da21821815d4e4811a25f22d3c1777b74e112efecf3c382ffceaeb6d`.
The parsed header is LP metadata major 10, minor 0, header size 128, table size 540. The header checksum matched after zeroing its checksum field. Table descriptors: five partitions (52-byte entries), five extents (24-byte entries), two groups (48-byte entries), and one block device (64-byte entry).

### Partition map

Extent size is sector count × 512 bytes. All five listed partitions have one linear extent, source device 0, and group index 1 (`main`). Their names are unsuffixed; these entries do not show A/B-suffixed partitions.

| Logical partition | Start sector | Extent sectors | Allocated bytes | Group |
|---|---:|---:|---:|---|
| `system` | 2,048 | 7,013,928 | 3,591,131,136 | `main` |
| `odm` | 7,016,448 | 8,496 | 4,349,952 | `main` |
| `product` | 7,026,688 | 2,692,352 | 1,378,484,224 | `main` |
| `system_ext` | 9,719,808 | 535,952 | 274,407,424 | `main` |
| `vendor` | 10,256,384 | 1,243,704 | 636,776,448 | `main` |

The `main` group maximum is `0x16b000000` = 6,090,129,408 bytes. The block-device size is `0x16b400000` = 6,094,323,712 bytes, with 4,096-byte alignment and first logical sector 2,048. Metadata reports two metadata slots; that fact alone does not establish A/B partitioning. The five extent allocations total 5,885,149,184 bytes.

### Filesystem signatures and properties

At each listed extent start, the bytes at filesystem offset 1,024 contain an ext4 superblock and `s_magic` bytes `53 ef` at offset 1,080. The read-only probe was:

```sh
dd if="$D/super.raw" bs=512 skip=<start_sector> count=3 |
  dd bs=1 skip=1024 count=64 | xxd -g1
```

This confirms ext4 signatures in all five reconstructed partition ranges; it is not a full ext4 integrity check. `debugfs`, `tune2fs`, and a usable `e2fsck` were unavailable in the phone shell. The available `lpdump --all` and `lpdump -s 0/1` returned exit 66 (`Failed to read metadata`). `lpdump -j` emitted six names, including `vendor_dlkm` and `odm_dlkm`, that do not match the five entries in the directly parsed AP metadata, so its JSON output was not treated as AP evidence. Consequently, system/vendor/product/odm properties and filesystem-wide consistency remain **BLOCKED** rather than inferred from names or metadata.

## Assessment

- **PASS:** exact main-AP `super.img.lz4` member hash, full LZ4 decompression, sparse header/chunk validation, and raw sparse conversion.
- **PASS:** LP geometry, checksum-checked metadata tables, five unsuffixed linear logical partitions, group/device bounds, and ext4 magic at each listed extent.
- **BLOCKED:** reading Android properties and independently checking complete ext4 filesystems with a compatible reader.
- **WARNING:** sparse `DONT_CARE` reconstruction cannot establish omitted original bytes. C12's five verified main partition hashtrees apply to the same `super.img` digest; `prism`/`optics` remain inconclusive there.
- **Not established:** Samsung AP authenticity, partition selection by the bootloader, or any device boot/runtime behavior.

No partition or original AP bytes were modified. No boot image or flash package was created.
