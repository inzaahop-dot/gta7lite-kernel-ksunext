# C7-B — SM-T225 BEYE4 DTBO audit

## Source and decode

Only the main AP was used:

`/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`

AP SHA-256: `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`. The member was extracted with:

```sh
tar -xOf "$AP" dtbo.img.lz4 > "$D/dtbo.img.lz4"
sha256sum "$D/dtbo.img.lz4"
lz4 -t "$D/dtbo.img.lz4"
lz4 -d "$D/dtbo.img.lz4" "$D/dtbo.img"
sha256sum "$D/dtbo.img"
```

| Object | Size | SHA-256 | Result |
|---|---:|---|---|
| AP member `dtbo.img.lz4` | 15,436 bytes | `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8` | PASS, frame tested and decompressed |
| Decoded `dtbo.img` | 41,632 bytes | `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` | PASS |
| Entry payload at byte offset 64, length 37,357 | 37,357 bytes | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` | PASS |

## Android DT table

The 32-byte big-endian table header parses as:

| Field | Value |
|---|---:|
| Magic | `0xd7b7ab1e` |
| `total_size` | 37,421 (`0x922d`) |
| Header size | 32 |
| Entry size | 32 |
| Entry count | 1 |
| Entries offset | 32 |
| Page size | 2,048 |
| Version | 0 |

The single entry begins at byte 64, has size 37,357 (`0x91ed`), and has `id=0`, `rev=0`, and all four custom fields zero. No board ID or revision match can be established from those entry fields.

The file is 4,211 bytes longer than the table's `total_size`. This tail is not zero padding: it contains nonzero data and readable `cert1`, `cert2`, `Mediatek`, and certificate-like date/subject strings. No matching vendor parser or signature-validation result was available, so its exact structure and cryptographic meaning remain **BLOCKED**. The tail has not been used as evidence of signature validity or bootloader acceptance. `AVB-HEX-DUMP.txt` was excluded and was not read.

## Entry identity and compatibility evidence

The entry's compatible strings include:

- `Samsung,Tab-A7-Lite EUR OPEN 00`
- `Mediatek,MT8768T`

The extracted payload hash exactly matches the CI overlay `mt8768t_gta7lite_eur_open_00.dtb` hash recorded in C8/C9. This is byte identity, not merely a matching filename. The AP basename identifies the SKZ firmware package while the only DTBO entry advertises an EUR OPEN board compatible; that is a **region-label discrepancy requiring resolution**, not proof by itself that the entry is unusable.

The stock base FDT was extracted from the main AP boot's Android DT table at offset 64, using the table entry's declared size 407,313:

```sh
dd if="$D/embedded-dtb.exact" of="$D/stock-base-fdt.dtb" \
  bs=1 skip=64 count=407313
sha256sum "$D/stock-base-fdt.dtb"
```

Observed result: 407,313 bytes, SHA-256 `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`; header magic `d0 0d fe ed`; its strings include `MT6765` and `mediatek,MT6765`. This is byte-for-byte the base FDT hash recorded in C8/C9. C8 records 45/45 external fixup names resolved and successful offline `fdtoverlay` application (exit 0) using that base hash and the same overlay hash. That supports offline structural compatibility for those exact files, but does not prove which overlay Samsung selects or how its boot chain applies it.

## Findings

- **PASS:** exact AP DTBO frame decoding and table parse; one overlay entry; payload byte-identical to the recorded CI EUR overlay.
- **PASS:** AP stock base FDT hash matches C8/C9's stock/CI MT6765 base; prior offline overlay application and 45/45 symbol-name resolution are applicable to those same hashes.
- **WARNING:** SKZ AP naming versus EUR OPEN overlay compatible requires authoritative regional/board selection evidence.
- **BLOCKED:** meaning/validation of the nonzero 4,211-byte vendor-specific tail, Samsung DTBO selection/order, and physical-device DTBO behavior.

No DTBO, boot image, partition, or original AP file was changed.
