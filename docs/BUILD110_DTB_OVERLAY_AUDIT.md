# SM-T225 BEYE4 DTB artifact audit

Status: **HOLD — the Build #110 overlay must not be substituted for the stock base DTB in boot.img.**

## Inputs inspected

- Stock boot image: `boot.img`, SHA-256 `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`.
- Build #110 kernel: `Image.gz`, SHA-256 `6926f7af38f56753a512e857c29f3aad74bf386a233190448ae490e7334a35a2`.
- Build #110 DTB-named output: `mt8768t_gta7lite_eur_open_00.dtb`, 37,357 bytes, SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.

## Findings

1. The stock boot image is Android boot header v2, page size 2048.
2. The stock boot DTB payload is 407,377 bytes. Its FDT magic begins 64 bytes into that payload; the FDT total size is 407,313 bytes.
3. The Build #110 DTB-named output is a valid FDT of 37,357 bytes, but its structure contains numerous `fragment@N` nodes with `__overlay__` children, plus `__symbols__`. This is the structural signature of a device-tree overlay, not a standalone full base device tree.
4. The overlay's strings include the board label `Samsung,Tab-A7-Lite EUR OPEN 00` and platform label `Mediatek,MT8768T`. The latter label alone is not treated as proof of a wrong target; the decisive issue is the overlay structure.
5. The prior Build #65 structural audit records this same overlay SHA-256 as the build DTBO overlay and states that it matches a stock DTBO entry. That report records stock `dtbo.img` SHA-256 `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`. This is useful prior evidence, but the stock DTBO bytes/table were not independently re-parsed in the current Build #110 audit.
6. The compile workflow exports this overlay-named artifact beside `Image.gz`. It does not establish that the artifact should replace the base DTB in `boot.img`.
7. A prior layout-only calculation showed that the kernel plus this overlay-sized file would fit before the embedded AVB metadata. That geometric fit does **not** make the overlay a valid replacement for the base DTB.

## Required correction

- Preserve the original BEYE4 base DTB in `boot.img`.
- Treat the Build #110 DTB-named output as a DT overlay candidate associated with the stock DTBO path, not as the boot image's base DTB.
- Before any future DTBO packaging decision, independently compare the exact overlay against the stock BEYE4 DTBO table and verify its entry metadata/compatibility.
- Keep the boot-image/AVB release gate closed. This audit does not validate AVB, Samsung bootloader acceptance, or runtime boot.

## Safety boundary

This is a read-only source/artifact audit. No partition was read or written on the tablet, no image was modified, and no flashable package is approved.
