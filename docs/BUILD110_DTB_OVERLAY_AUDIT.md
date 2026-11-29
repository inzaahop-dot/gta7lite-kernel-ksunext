# SM-T225 BEYE4 DTB artifact audit

Status: **HOLD — the Build #110 structural candidate places an overlay where the stock base DTB belongs. It is not suitable for device testing.**

## Inputs inspected

- Stock boot image: `boot.img`, SHA-256 `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`.
- Build #110 kernel: `Image.gz`, SHA-256 `6926f7af38f56753a512e857c29f3aad74bf386a233190448ae490e7334a35a2`.
- Build #110 DTB-named output: `mt8768t_gta7lite_eur_open_00.dtb`, 37,357 bytes, SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.
- Build #110 structural candidate: SHA-256 `e36416e2aef0ba7a048d768196f80b4cf2d30cf448e9019160f08d7f52c21c42`.

## Findings

1. The stock boot image is Android boot header v2, page size 2048.
2. The stock boot DTB payload is 407,377 bytes. Its FDT magic begins 64 bytes into that payload; the FDT total size is 407,313 bytes.
3. The Build #110 DTB-named output is a valid FDT of 37,357 bytes, but its structure contains numerous `fragment@N` nodes with `__overlay__` children, plus `__symbols__`. This is the structural signature of a device-tree overlay, not a standalone full base device tree.
4. The overlay's strings include the board label `Samsung,Tab-A7-Lite EUR OPEN 00` and platform label `Mediatek,MT8768T`. The latter label alone is not treated as proof of a wrong target; the decisive issue is the overlay structure.
5. The prior Build #65 structural audit records this same overlay SHA-256 as the build DTBO overlay and states that it matches a stock DTBO entry. That report records stock `dtbo.img` SHA-256 `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`. This is useful prior evidence, but the stock DTBO bytes/table were not independently re-parsed in the current Build #110 audit.
6. The Build #110 structural candidate's boot header reports a 37,357-byte DTB at offset 17,371,136, and those bytes hash exactly to the overlay above. Therefore this candidate places the overlay in the boot image's base-DTB slot instead of preserving the 407,377-byte stock base DTB.
7. The ramdisk in the candidate does match the stock ramdisk byte-for-byte (1,480,439 bytes; SHA-256 `13cc409d423b1f3033437d5a4d3e2776ed684f895c199a1efb9d0bfbbf029529`). That positive check does not remedy the incorrect DTB placement.
8. Correcting the DTB placement does not make the current kernel fit in the original protected payload area: with the Build #110 kernel, unchanged stock ramdisk, and original 407,377-byte base DTB, the calculated payload end is 17,778,513, while embedded AVB metadata begins at 17,735,680. This exceeds that boundary by 42,833 bytes. This is a layout constraint, not an AVB workaround recommendation.
9. The earlier 327,187-byte free-space figure applied only when the 37,357-byte overlay was incorrectly treated as the base DTB. It must not be used as evidence that a correctly composed boot image fits.

## CSC clarification for SKZ

The device's installed CSC is **SKZ (Kazakhstan)**. The `eur_open` token in the Samsung OSRC DTS target name is not, by itself, evidence that the kernel was built for the EUR CSC.

For firmware PDA `T225XXSBEYE4`, public firmware indexes group SKZ and EUR in the same multi-region OXM package and list the same AP archive name (`AP_T225XXSBEYE4_...`). The CSC package is separate from AP. This supports treating the DTS target string as a shared board/source naming convention rather than a CSC selector.

Evidence:
- https://samfirm.shop/build/T225XXSBEYE4 — lists SKZ and EUR in the same OXM package group with the same AP archive.
- https://samfw.com/firmware/SM-T225/SKZ/T225XXSBEYE4 — confirms the exact SKZ firmware PDA and CSC.

This resolves the **name-only regional concern**, not the device-tree validation gate. The source DTB output remains a DT overlay, not a base DTB. Exact compatibility still requires comparing the stock SKZ/BEYE4 boot DTB and DTBO contents against the source overlay and confirming the relevant board properties. Do not infer this from the `eur_open` filename alone.

## Exact SKZ stock DTBO comparison (Build #122)

The stock `boot.img` and `dtbo.img` supplied for this BEYE4 target were independently parsed against the Build #122 DTB-named output:

- Stock `dtbo.img` SHA-256: `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`.
- DT table: magic `0xd7b7ab1e`, total size 37,421 bytes, header size 32, entry size 32, exactly **one** entry.
- The sole entry begins at offset 64, is 37,357 bytes, and has SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.
- Build #122 `mt8768t_gta7lite_eur_open_00.dtb` is byte-for-byte identical to that sole stock DTBO entry.
- Stock boot base-DTB payload is separate: 407,377 bytes at offset 17,326,080, with SHA-256 `3088df2ca4cd90a15bf5ab7e51dc70f80567411e7b1ca75c9970a64a9c456504`; its FDT magic starts 64 bytes into the payload.

Build #122 size check against the same stock boot image: `Image.gz` is 15,886,143 bytes. Preserving the stock 1,480,439-byte ramdisk and 407,377-byte base DTB places the replacement payload end at 17,776,465. The AVB footer points to embedded vbmeta at offset 17,735,680, so the payload still exceeds the protected payload boundary by **40,785 bytes**. The kernel is smaller than Build #110, but not small enough to fit.

**Conclusion:** the `EUR OPEN 00` overlay is not an unrelated EU overlay accidentally introduced by this build. It is the exact sole overlay already present in the supplied SKZ/BEYE4 stock `dtbo.img`. The earlier concern about the filename indicating the wrong CSC is resolved. However, the overlay must remain in the DTBO role; it must not replace the stock base DTB in `boot.img`. This confirms source-artifact identity, not successful boot or AVB acceptance.

## Required correction

- Do not use the Build #110 structural candidate for device testing.
- Preserve the original BEYE4 base DTB in any future boot-image analysis.
- Treat the Build #110 DTB-named output as a DT overlay candidate associated with the stock DTBO path, not as the boot image's base DTB.
- The current Build #110 kernel payload needs a separately validated size/layout solution before even a non-flashable boot-image assembly can be considered.
- Before any future DTBO packaging decision, independently compare the exact overlay against the stock BEYE4 DTBO table and verify its entry metadata/compatibility.
- Keep the boot-image/AVB release gate closed. This audit does not validate AVB, Samsung bootloader acceptance, or runtime boot.

## Safety boundary

This is a read-only source/artifact audit. No partition was read or written on the tablet, no image was modified, and no flashable package is approved.
