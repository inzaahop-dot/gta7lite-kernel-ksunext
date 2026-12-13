# C10 — Slot layout reconciliation (LP metadata vs Android boot slots)

Date: 2026-12-13
Inputs: LP metadata dump (`lpdump`), super.ext4 partition geometry, boot image header v2 (`name=SRPTL16A011`), VBMeta descriptor names, build.prop readback.

## LP metadata (from `lpdump`, metadata version 10.0)

- Metadata size: 668 bytes (max 65,536).
- **Metadata slot count: 2** (two copies of the metadata table). This is a statement about metadata copies, not about Android boot slots.
- Block device table: block device `super`, first sector 2048, size 6,094,323,712 bytes.
- Group table: `default`, `main`.

### Partition table (all unsuffixed)

| Name | Group | Attributes | Extent |
|---|---|---|---|
| `system` | main | readonly | linear, super, 0..7,013,927 (7,013,928 sectors) |
| `odm` | main | readonly | linear, super, 0..8,495 (8,496 sectors) |
| `product` | main | readonly | linear, super, 0..2,692,351 (2,692,352 sectors) |
| `system_ext` | main | readonly | linear, super, 0..535,951 (535,952 sectors) |
| `vendor` | main | readonly | linear, super, 0..1,243,703 (1,243,704 sectors) |

Extents map onto the `super` block device offsets shown by `lpdump` (e.g. system super offset 2,048; odm 7,016,448; product 7,026,688; system_ext 9,719,808; vendor 10,256,384).

## Boot-side evidence

- Boot image header v2: `name=SRPTL16A011`, no slot suffix fields.
- VBMeta (vbmeta.img) descriptors use unsuffixed names: `boot`, `bootloader`, `lk`, `recovery`, `tee1`, plus chain partitions `prism` and `optics`; hash/hashtree partitions `odm`, `product`, `system`, `system_ext`, `vendor`.
- The AVB hash descriptor for `recovery` has image size 29,616,656, which equals the decoded recovery image size; a dedicated recovery component exists.
- `build.prop` readback: `ro.boot.dynamic_partitions=true`; no `ro.boot.slot_suffix`, no `ro.build.ab_update`, no virtual A/B property anywhere in the five `build.prop` files or `vendor.ro.prop`.
- No `boot_a`, `boot_b`, `vendor_a`, `vendor_b`, `_a`, `_b` partition or descriptor names exist in the LP metadata, the super block device, the boot header, or the VBMeta descriptors.

## Slot layout conclusion

- **Status: A-only** (static evidence only).
- Evidence for A-only: no A/B slot suffixes in LP metadata or in any boot-side component name; a dedicated recovery partition is present (AVB hash descriptor for `recovery`, image size equal to the recovery image); no virtual A/B property.
- Evidence that does **not** imply A/B: the LP metadata declares 2 metadata slot copies. This is a metadata-copy count and is not treated as A/B evidence.
- No evidence for "Virtual A/B" (no virtual partition/slot properties).
- Runtime confirmation (which slot is active on the device) is **NOT TESTED**; no SM-T225 is connected (host shell reports TECNO LH7n).

## Limits

- LP metadata slot count = 2 must not be read as two A/B slots.
- Absence of suffix evidence plus a dedicated recovery partition supports A-only, but it is still an inference from static artifacts only.
