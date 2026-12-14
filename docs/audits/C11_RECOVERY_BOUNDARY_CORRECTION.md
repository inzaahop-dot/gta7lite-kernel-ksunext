# C11 — Recovery image-size correction

Date: 2026-12-13
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4.

## Correction

The C10 boot/recovery boundary report stated the recovery layout but did not state the recovery image-size relationship explicitly. This report corrects the wording.

- Full decoded recovery image: **38,797,312 bytes** (file size).
- AVB descriptor `image_size` for `recovery`: **29,616,656 bytes**.
- The AVB-hashed prefix is the first **29,616,656 bytes** of the recovery image (salted hash MATCH over that prefix).
- Bytes [29,616,656, 38,797,312) — 9,180,656 bytes — lie **outside** the AVB hash coverage:
  - 1,520 zero bytes (gap between the AVB `image_size` and the in-image vbmeta offset),
  - the in-image vbmeta (2,112 bytes) at offset 29,618,176,
  - the 64-byte AVB footer at offset 38,797,248,
  - zero padding between the vbmeta end and the file end.
- The same relationship applies to the boot image: full decoded boot = 33,554,432 bytes; AVB `image_size` = 17,734,160 bytes; bytes [17,734,160, 33,554,432) = 15,820,272 bytes lie outside AVB coverage.

## Evidence

- Recovery file size: 38,797,312 bytes (decoded `recovery.img`).
- AVB `image_size` for `recovery`: 29,616,656 bytes (avbtool `info_image` and vbmeta recovery hash descriptor).
- In-image vbmeta offset: 29,618,176 (2,112 bytes); footer offset: 38,797,248 (64 bytes).

## Consequence

A MATCH of the AVB salted hash over the first 29,616,656 bytes does **not** validate the trailing 9,180,656 bytes. Those bytes are only structurally characterized (zero gap, vbmeta, footer); no AVB descriptor covers them.
