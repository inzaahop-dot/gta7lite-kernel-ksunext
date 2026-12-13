# C8-B — SM-T225 BEYE4 DTBO trailer audit

Date: 2026-12-13
Result: **BLOCKED** — trailer format and signature validity are not established.

## Exact DTBO source

Only `dtbo.img.lz4` from the main AP was used. The AP SHA-256 is `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`.

| Object | Size | SHA-256 |
|---|---:|---|
| Main-AP member `dtbo.img.lz4` | 15,436 bytes | `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8` |
| Fully decoded `dtbo.img` | 41,632 bytes | `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` |
| Sole DTBO FDT entry | 37,357 bytes | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |

The first hash was rechecked with `tar -xOf "$AP" dtbo.img.lz4 | sha256sum`. C7 recorded full `lz4 -t` and decode success. The decoded image hash is from that exact AP member.

## Standard table boundary and trailing bytes

The big-endian Android table header in this `dtbo.img` reports magic `0xd7b7ab1e`, `total_size=37,421` (`0x922d`), 32-byte header, 32-byte entry, one entry at offset 32, page size 2,048, version 0. The entry begins at byte 64 and has size 37,357.

The decoded file is 41,632 bytes, leaving **4,211 bytes** starting at offset **37,421** outside the declared Android `total_size`. The C7 read-only probes were:

```sh
dd if="$D/dtbo.img" bs=1 skip=37421 count=4211 2>/dev/null | xxd -g1
dd if="$D/dtbo.img" bs=1 skip=37421 count=4211 2>/dev/null | toybox strings -n 4
```

The tail is nonzero. Its first 32 bytes were observed as:

```text
00 00 00 88 16 88 58 ad 06 00 00 63 65 72 74 31
00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
00 00 00 00 00 00 00 78 56 34 12 ff ff ff 89 16
```

`strings` also yielded `cert1`, `cert2`, `Mediatek`, `Some-State`, and certificate-like date/subject strings. These observations identify bytes and strings only; field boundaries, algorithms, chain semantics and signature coverage have not been decoded. No separate trailer-only digest was recorded; all observations are tied to the complete decoded DTBO SHA above.

## Format/source research

The AOSP [DTB/DTBO partition format](https://source.android.com/docs/core/architecture/dto/partitions) defines `total_size` as including the standard header, entries and DTB/DTBO payloads. Its documented table ends at that declared size and provides no MediaTek `cert1`/`cert2` trailer structure. AOSP specifies the standard table magic/fields and `mkdtimg dump`, but this is not a validator for Samsung's extra bytes.

The exact-string public-source search for `cert1`, `cert2`, Samsung and MediaTek did not identify a Samsung SM-T225/BEYE4 trailer parser, signing specification or matching validator. General MediaTek secure-boot discussions are not device- or format-specific and were not used to identify these bytes. No OpenSSL certificate verification was attempted because the trailer's encoding, certificate boundaries, signed range, algorithm and trust root are unknown.

| Check | Result |
|---|---|
| Main-AP DTBO member hash and prior full LZ4 decode | **PASS** |
| Android DT table parsing and tail boundary | **PASS** |
| Vendor trailer structure / `cert1`, `cert2` semantics | **BLOCKED** |
| Trailer cryptographic signature verification | **BLOCKED** |
| Samsung bootloader acceptance based on this trailer | **BLOCKED** |

The presence of certificate-like strings does **not** establish a valid certificate, signature, chain, trusted key or boot acceptance. `AVB-HEX-DUMP.txt` was excluded and not read.
