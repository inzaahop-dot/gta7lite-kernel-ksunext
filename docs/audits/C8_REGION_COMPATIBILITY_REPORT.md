# C8-C — SKZ / EUR OPEN DTBO compatibility evidence

Date: 2026-12-13
Result: **BLOCKED** — exact Samsung selection and regional equivalence are unconfirmed.

## Exact image identities

Main AP SHA-256: `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`. AP `dtbo.img.lz4` member SHA-256: `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8`. Its decoded 41,632-byte DTBO SHA-256 is `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`.

The only Android DT table entry is at byte offset 64, length 37,357, SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`. Its compatible strings include:

- `Samsung,Tab-A7-Lite EUR OPEN 00`
- `Mediatek,MT8768T`

The stock boot's embedded base FDT is 407,313 bytes, SHA-256 `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`; its root compatible includes `mediatek,MT6765`. C8/C9 report that hash is byte-identical to the source-built MT6765 base FDT. The public kernel tree at commit [`4497b6897b9d97053bcd99c2551ef2356cb69278`](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/arch/arm64/boot/dts/mediatek/mt8768t_gta7lite_eur_open_00.dts) contains the `mt8768t_gta7lite_eur_open_00` board overlay source. C8 records 45/45 external symbol-name fixups resolved and offline `fdtoverlay` exit 0 for the exact base and overlay hashes. This supports static base/overlay structural application only.

The AP filename contains `T225XXSBEYE4`; the user identifies its sales region as SKZ. The AP contains one DTBO entry with an EUR OPEN compatible string. That is an observed label contrast. It is not, without selection logic, proof of either regional compatibility or incompatibility.

## What the public selection documentation says

The official AOSP [DTBO partition format documentation](https://source.android.com/docs/core/architecture/dto/partitions) says entry `id`, `rev`, and `custom[0..3]` are optional hardware identifiers a bootloader can use to select a DTB/DTBO. If those fields are insufficient, the bootloader may parse the FDT/DTBO for further properties. The AOSP [multiple-DT documentation](https://source.android.com/docs/core/architecture/dto/multiple) describes a generic process: identify the SoC and select a base DT, then identify the board and select compatible overlays. This documents the format/model, **not Samsung's proprietary SM-T225 selection implementation**.

The AP entry's `id`, `rev`, and four custom values are all zero. Those fields therefore supply no positive SKZ-vs-EUR discriminator. The FDT compatible is available for a loader that parses the payload, but no exact BEYE4 Samsung bootloader code or authoritative region-to-overlay mapping was identified in the inspected source. AOSP docs do not prove which predicate Samsung uses, whether it considers firmware CSC, how a match is handled, or which candidate is applied.

## Evidence matrix

| Question | Evidence and command | Result / confidence |
|---|---|---|
| Does AP DTBO entry equal CI overlay? | Entry hash `6356171b...b3e31`; same hash recorded for `mt8768t_gta7lite_eur_open_00.dtb` in CI artifact; compare `sha256sum` values. | **PASS, high confidence for byte identity.** Not a selection result. |
| Does base FDT align with MT6765? | Extracted AP FDT SHA `9ac06b5f...5db52`; header magic and strings; C8/C9 source-built base has same SHA. | **PASS, high confidence for this FDT identity.** |
| Can this overlay structurally apply to that base offline? | C8 records 45/45 external fixups and `fdtoverlay` exit 0 for those exact hashes. | **PASS, static host result.** Not bootloader/runtime proof. |
| Are Android table hardware-ID fields informative? | C7 parsed the sole entry: `id=0`, `rev=0`, all `custom[] = 0`. | **PASS, field values confirmed;** no region discriminator in those fields. |
| Is EUR OPEN officially confirmed for this SKZ firmware? | No authoritative Samsung source or exact bootloader selection rule found in available public evidence. | **BLOCKED.** |
| Does MT6765 vs MT8768T itself prove mismatch? | C9 documents base MT6765 + MT8768T board overlay; hashes and offline application match. | **No mismatch established;** hardware/runtime compatibility remains unproven. |

## Decision

**SKZ/EUR status: BLOCKED.** The strongest supported statement is that this AP's only overlay is byte-identical to the CI EUR OPEN overlay and structurally applies offline to the matching MT6765 base. No authoritative proof shows that an SKZ bootloader selects or accepts that overlay. Conversely, labels alone do not prove it is incompatible. Required evidence is an exact-device Samsung selection rule, an authoritative Samsung/OSRC mapping for this BEYE4 package, or device-side read-only boot logs identifying the selected entry. No device write or boot test was performed.
