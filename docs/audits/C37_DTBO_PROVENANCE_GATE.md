# C37 — DTBO provenance and target-variant gate

**Status:** STATIC EVIDENCE REVIEWED; VARIANT PROVENANCE UNRESOLVED; HOLD / NO-GO
**Target:** Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite, live CSC SKZ
**Firmware context:** Android 14, build T225XXSBEYE4

## 1. Evidence reviewed

The following values were recorded during the earlier offline AP/DTBO examination and are carried forward as evidence. This report does not claim a new extraction from the tablet.

| Item | Recorded evidence |
|---|---|
| Stock AP archive | AP_T225XXSBEYE4...tar.md5; SHA-256 `a235b591456b61e9368a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f` |
| AP DTBO member | `dtbo.img.lz4`; SHA-256 `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8` |
| Decoded DTBO | 41,632 bytes; SHA-256 `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` |
| DT table payload | 37,357 bytes; SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |
| DTBO compatible labels | `Samsung,Tab-A7-Lite EUR OPEN 00`; `Mediatek,MT8768T` |
| Stock base FDT | 407,313 bytes; SHA-256 `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`; root compatible `mediatek,MT6765` |
| Live device identity | SM-T225 / gta7lite / gta7litexx; CSC SKZ; build T225XXSBEYE4 |

## 2. Structural checks already recorded

- The DTBO table header and single entry were parsed successfully.
- The overlay payload hash matches the CI overlay artifact previously named `mt8768t_gta7lite_eur_open_00.dtb`.
- A prior offline `fdtoverlay` application against the exact recorded stock base-FDT and overlay hashes exited successfully.
- 45 of 45 external fixup names were resolved in that offline structural test.

These results show that the overlay is structurally parseable and its fixups can be applied to the tested base tree. They do not prove that the overlay describes the correct physical board, regional SKU, panel, touch controller, modem, sensors, power rails, or GPIO wiring.

## 3. Variant and provenance concerns

### 3.1 Regional label

The overlay identifies itself as `EUR OPEN 00`, while the live device reports CSC `SKZ`. The AP filename and parent archive context previously examined do not independently establish a documented mapping from this EUR OPEN overlay to the SKZ sales code. The exact PIT/CSC mapping was not preserved as a complete independently reviewable evidence set.

**Finding:** regional equivalence is UNKNOWN. A successful FDT overlay operation is not evidence that EUR OPEN 00 is interchangeable with SKZ.

### 3.2 Platform labels

The overlay compatible string includes `Mediatek,MT8768T`; the extracted stock base FDT root reports `mediatek,MT6765`, consistent with the live Android hardware properties. These labels are not enough by themselves to conclude incompatibility: vendor trees can contain aliases or board-specific compatibility layers. However, the difference requires an authoritative board-level explanation before treating the overlay as target-matched.

**Finding:** platform identity mapping is UNKNOWN; no semantic compatibility claim is made.

### 3.3 Trailer and signature provenance

The DTBO contains a nonzero trailer after the DT table's declared total size. Earlier static inspection identified certificate-like containers, DER certificate data, `SignerVer02` metadata, and a signature-sized block. The certificates were not identified as Samsung production certificates, and candidate RSA checks did not validate the trailer. No public format specification or authoritative verification key was established.

**Finding:** trailer format and signature validity are UNVERIFIED. The presence of certificate material is not proof of authenticity or acceptance by the device.

### 3.4 AVB boundary

Earlier AP analysis found no AVB descriptor covering DTBO. This means the examined vbmeta descriptor set did not provide a direct DTBO hash assertion. It does not imply that Download Mode, the bootloader, or a vendor-specific mechanism will accept an arbitrary DTBO.

**Finding:** AVB descriptor coverage does not resolve DTBO trust or variant provenance.

## 4. C37 gate results

| Gate | Result |
|---|---|
| DTBO structure parses | PASS (prior static evidence) |
| Overlay fixups apply to recorded base FDT | PASS (prior offline test) |
| Exact regional mapping EUR OPEN 00 to SKZ | UNKNOWN |
| Platform/board mapping MT8768T to this SKZ target | UNKNOWN |
| DTBO trailer/signature validation | UNVERIFIED |
| Device-side DTBO acceptance | NOT TESTED |
| Runtime hardware compatibility | NOT TESTED |

## 5. Decision

**C37: HOLD.** The current evidence is insufficient to approve this overlay for the SKZ SM-T225. Structural application is a limited static result, not a hardware compatibility test. The mismatch in regional labels and unresolved platform mapping remain open blockers; signature provenance is also unresolved.

Overall KernelSU Next project status remains **HOLD / NO-GO for installation**. No partition writes, Odin operations, boot-image installation, or device-side experiments are authorized by this report.

## 6. Safe next evidence

The next useful work is documentary and read-only: obtain an authoritative Samsung firmware/CSC mapping or a known-good stock DTBO provenance record for the exact SM-T225 SKZ build, and independently document the board compatibility relationship between the DTBO entry and the live target. If that evidence cannot be found, retain the stock DTBO as the only target-proven reference and leave the custom overlay unapproved.

## 7. Privacy

No serial number, DID, or other unique device identifier is included.