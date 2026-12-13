# C9-B — DTBO payload identity, trailer and selection

Date: 2026-12-13
Target: SM-T225 BEYE4, MT6765 / MT8768T, one DTBO entry
Scope: read-only analysis; no device write or boot.

## Payload

| Object | Size | SHA-256 |
|---|---:|---|
| AP member `dtbo.img.lz4` | 15,436 | `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8` |
| Decoded `dtbo.img` | 41,632 | `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` |
| Declared FDT table | 37,421 | magic `0xd7b7ab1e`, 1 entry at offset 64 |
| Sole FDT entry | 37,357 | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |
| 4,211-byte tail after `total_size` | 4,211 | `e8a71fa3f22eda0defcc70693a3f940a3183b71c544d67a62eb5275f5a27c5bf` |

The sole entry's `id`, `rev` and all four `custom[]` hardware identifiers are `0`, so the
Android DT table supplies no region discriminator.

## Repository reproduction — PASS

The CI artifact for commit `fcc51e7828e6189e396987470b5054a21d1ff199` contains
`mt8768t_gta7lite_eur_open_00.dtb`: 37,357 bytes, SHA-256
`6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.

That hash is **byte-identical** to the AP's sole DTBO entry. The repository source therefore
reproduces the shipped Samsung DTBO payload exactly; the overlay is not a divergent rebuild.

Decompiling both blobs with `dtc -I dtb -O dts` yields the same root:

```
compatible = "Samsung,Tab-A7-Lite EUR OPEN 00", "Mediatek,MT8768T";
dtbo-hw_rev = <0x00>;
dtbo-hw_rev_end = <0x20>;
```

The CI `dtbo-overlay-audit.txt` records: decompiles, is an overlay (not a base DTB), 61 root
fragments, 9 local-fixup records, Samsung board compatible, MT8768T compatible, hardware
revision metadata, overlay fixups and symbols — all PASS.

The stock boot's embedded base FDT is 407,313 bytes, SHA-256
`9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`, root compatible
`mediatek,MT6765`. MT8768T is the marketing name of the MT6765 family; the AP ships this
exact base/overlay pair, so the differing strings are **not** evidence of a defect. The C8
run additionally recorded 45/45 external fixup symbols resolved and `fdtoverlay` exit 0 for
these exact hashes (offline structural application only).

## 4,211-byte Samsung/MTK trailer — format mapped, signature NOT verified

Trailer structure observed (offsets within the 4,211-byte tail):

| Offset | Content |
|---:|---|
| `0x004` | magic `16 88 58 ad` (little-endian `0xad588816`) |
| `0x00b` | `cert1` |
| `0x8bb` | `cert2` |
| `0xe73` | `SignerVer02` |
| `0xe93` | `T225XXSBEYE4` |
| `0xec3` | `SM-T225_EUR_XX_MKEY` |
| `0xf0f` | `dtbo.img` |
| `0xf73` | 256-byte RSA signature candidate |

The blob also contains the build timestamp `20250513164531` and `SRPTL16A011`. Two DER
certificates are embedded:

- `cert1` at `0x203` (1,709 bytes): serial `0x8DCC21F6BCC0525C`, validity
  2015-06-04 → 2035-06-04, subject `C=AU, ST=Some-State, O=Mediatek`, RSA-2048.
- `cert2` at `0xab3` (957 bytes): same subject style, RSA-2048.

Verification attempt: the certificate SPKI keys were extracted and the 256-byte signature
candidate was tested with `openssl dgst -sha256 -verify` over every plausible byte range
(full tail, tail minus signature, FDT entry, decoded DTBO, DTBO minus trailer). All attempts
failed. A raw RSA public operation (`pow(sig, e, n)`) on the candidate yields no PKCS#1 v1.5
padding block for either key, so the trailer is not a straightforward
RSA/PKCS#1-v1.5/SHA-256 signature over those ranges under either embedded key.

No public documentation of this Samsung/MTK `SignerVer02` container (or of which bytes it
signs and with which key) was available. The trailer is therefore **mapped, not validated**:
**BLOCKED**.

## Selection logic — BLOCKED

AOSP documents that a bootloader may select an overlay using `id`, `rev` and `custom[]`,
or by parsing FDT properties. Those identifier fields are all zero here. No authoritative
Samsung BEYE4 selection rule or region-to-overlay mapping was found, and no device-side
boot log from an SM-T225 was available. The strongest supported statement is:

- the AP's only overlay is byte-identical to the repository's EUR OPEN build (PASS), and
- the SKZ-vs-EUR label contrast is unexplained (BLOCKED), but labels alone do not prove
  incompatibility.

## Result

**PASS (payload reproduction and offline structural application); BLOCKED (trailer
signature and bootloader selection rule).**
