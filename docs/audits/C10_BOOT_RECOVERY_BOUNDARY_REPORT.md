# C10 — Boot / recovery image boundary map

Date: 2026-12-13
Inputs: decoded `boot.img` (33,554,432 bytes, SHA-256 `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`) and decoded `recovery.img` (38,797,312 bytes, SHA-256 `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45`). No image was modified, no image was generated.

## Method

- Boot header (Android `ANDROID!` header, version 2, page size 2,048) parsed field by field; section offsets taken from header fields, padded lengths to the 2,048-byte page.
- The AVB descriptor `image_size` (boot 17,734,160; recovery 29,616,656) and the `avbtool info_image` footer values were used as boundaries.
- The bytes after the last component (`content_end`) and after the AVB `image_size` were classified by direct byte inspection (all-zero check, magic strings, `avbtool` footer parse).

## Boot image ranges

| Offset | Length | SHA-256 | Type | Determination method | Confidence |
|---:|---:|---|---|---|---|
| 0 | 2,048 | `da56190fd6090934a37a184810f15545683e835799224caa5e81c19e939fefd8` | Android boot header v2 (2048-byte first page) | header field parse | high |
| 2,048 | 15,842,433 (padded 15,843,328) | declared `f31da5ca…b5cd1b973b`; padded `2673a6e3…0149` | kernel.gz (15,842,433 declared; 895 pad bytes zero) | header `kernel_size`, page padding | high |
| 15,845,376 | 1,480,439 (padded 1,480,704) | declared `13cc409d…0bfbbf029529`; padded `32297d8e…8f235b` | ramdisk (gzip) | header `ramdisk_size`, page padding | high |
| 17,326,080 | 407,377 (padded 407,552) | `3088df2ca4cd90a15bf5ab7e51dc70f80567411e7b1ca75c9970a64a9c456504` | dtb-section: 64-byte DTBO table header (magic `d7b7ab1e`, total_size 407,377) + base FDT 407,313 (FDT sha `9ac06b5f…c5db52`) | byte parse of table header + FDT header | high |
| 17,733,632 | 528 | `18a16596ca2235c85438f3c22b7cc094cfe50c7948f9f0c28ee86470e7102c29` | Samsung `SignerVer02` trailer (16-byte `SEANDROIDENFORCE` magic + 256-byte SignerVer02 metadata block + 256-byte signature) | magic strings, nonzero scan | medium (semantic role not specified by public spec) |
| 17,734,160 | 1,520 | `be3f3d5517d4a3b8c7e9c08513aeb806cf86832bdc452d8f06a29fdc11ff695c` | zero padding (all 1,520 bytes zero) | all-zero check | high |
| 17,735,680 | 2,112 | `66f0174cf23ea03292b2cd3a701ac52394e7424f5b70601e28cbe489db934d06` | in-image AVB0 vbmeta (2,112 bytes; contains the boot hash descriptor only; differs from the 7,424-byte `vbmeta.img`) | `avbtool info_image` footer values | medium (object identity inferred from `AVB0` magic + avbtool report) |
| 33,554,368 | 64 | `5590fa7eb652d44b68ae29eebfa2e29b4828818bb4cac17055e50da0719ff611` | AVB footer (64 bytes) | `avbtool info_image` | medium |

- Boot `content_end` (page-aligned end of header/kernel/ramdisk/dtb-section) = 17,733,632.
- Boot AVB `image_size` = 17,734,160, so the AVB-covered prefix ends inside the SignerVer02 trailer (at 17,733,632 + 528 = 17,734,160).
- The AVB salted hash therefore covers header…dtb-section plus the 528-byte trailer.

## Recovery image ranges

| Offset | Length | SHA-256 | Type | Determination method | Confidence |
|---:|---:|---|---|---|---|
| 0 | 2,048 | `9e1835f4e870f2d23b8b4f0170487059826eaea796891059bc8c8b1295f6e2fe` | Android boot header v2 | header parse | high |
| 2,048 | 15,842,433 (padded 15,843,328) | `f31da5ca…` (kernel, same as boot) | kernel.gz | header | high |
| 15,845,376 | 13,323,412 (padded 13,324,288) | declared `dddde7ee…c88275c3`; padded `f493c219…b` | ramdisk (gzip; differs from boot ramdisk) | header | high |
| 29,169,664 | 37,421 | `7d47631584f68e4b7bb3617cace238ab1aef017ff5bc794fbbc96da32f50349f` | recovery_dtbo (declared 37,421; equals `dtbo.img[0:37421]`) | header `recovery_dtbo_size/offset` | high |
| 29,208,576 | 407,377 (padded 407,552) | `3088df2c…` (same as boot dtb-section) | dtb-section (64-byte DTBO table header + base FDT 407,313) | byte parse | high |
| 29,616,128 | 528 | `1260e3ef8c7567dc1a42fcf7b823b40b9c9421290216d1f30fca38e9b6857324` | Samsung `SignerVer02` trailer (same structure as boot; metadata names `recovery.img`) | magic strings | medium |
| 29,616,656 | 1,520 | `be3f3d5517d4a3b8c7e9c08513aeb806cf86832bdc452d8f06a29fdc11ff695c` | zero padding | all-zero check | high |
| 29,618,176 | 2,112 | `46b0e0987fe34e522022062d6ffbb9d0d0f31049d4f91af5cc6a79d613400bc3` | in-image AVB0 vbmeta (2,112 bytes) | `avbtool` | medium |
| 38,797,248 | 64 | `6c730ef4a8408ea6c317e546ece7c43b7beb88c71d19b9d45d5f7cc2f93a88a6` | AVB footer (64) | `avbtool` | medium |

## Interpretation

- The boot/recovery file layout is fully explained by the boot header fields plus page alignment; no unexplained gap exists between the last component and the AVB `image_size`.
- The AVB `image_size` ends before the end of the file: the file continues with a 1,520-byte zero gap, then the in-image vbmeta (2,112 bytes) and the 64-byte footer.
- The 528-byte SignerVer02 trailer lies *inside* the AVB `image_size` for both boot and recovery.
- Bytes after the in-image vbmeta (up to the file end) are zero except the 64-byte AVB footer.
- The dtb-section content was decomposed as a 64-byte DTBO table header followed by the base FDT (407,313 bytes); the FDT slice hash matches the known base FDT hash `9ac06b5f…c5db52`, confirming the decomposition.

## Recovery image size clarification (C11 correction)

- The full decoded recovery image is **38,797,312 bytes** (file size).
- The AVB descriptor `image_size` for `recovery` is **29,616,656 bytes**.
- The AVB-hashed prefix is the first 29,616,656 bytes of the recovery image; bytes [29,616,656, 38,797,312) (9,180,656 bytes) lie outside the AVB hash coverage: a 1,520-byte zero gap, the in-image vbmeta (2,112 bytes), the 64-byte AVB footer, and zero padding.

## What the AVB descriptor does and does not cover

- The AVB hash descriptor for `boot` covers the first 17,734,160 bytes of the boot image (MATCH, salted hash).
- The AVB hash descriptor for `recovery` covers the first 29,616,656 bytes (MATCH).
- These checks do not validate the SignerVer02 trailer, the in-image vbmeta, the AVB footer, or the trailing zero padding; they are covered only by their own hashes here.
- The DTBO table inside the recovery image is byte-identical to the first 37,421 bytes of the AP `dtbo.img`.
