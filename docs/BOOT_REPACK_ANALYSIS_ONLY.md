# SM-T225 BEYE4 boot repack audit

**Release gate: HOLD — no flashable image is approved.**

This project has a reproducible structural Android boot v2 repacker. It is not an AVB bypass, signing tool, Odin package builder, or flashing procedure.

## Pinned stock inputs

- Target: Samsung Galaxy Tab A7 Lite LTE, SM-T225 / gta7lite, Android 14, T225XXSBEYE4, CSC SKZ.
- Stock boot.img: 33,554,432 bytes; SHA-256 cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6.
- Stock dtbo.img: SHA-256 e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db.
- Boot format: Android boot header v2, page size 2048, header size 1660.
- Stock ramdisk: 1,480,439 bytes; SHA-256 13cc409d423b1f3033437d5a4d3e2776ed684f895c199a1efb9d0bfbbf029529.
- Stock boot base-DTB container: offset 17,326,080, size 407,377; SHA-256 3088df2ca4cd90a15bf5ab7e51dc70f80567411e7b1ca75c9970a64a9c456504.
- The built mt8768t_gta7lite_eur_open_00.dtb is a DTBO overlay, not a base DTB. It was independently matched byte-for-byte to the sole entry in the pinned stock dtbo.img. It must remain in the DTBO role; the boot image retains the stock base-DTB container.

## Repacker guarantees

tools/repack_android_boot_v2_analysis.py:

1. Accepts only the pinned BEYE4 stock boot and stock DTBO hashes.
2. Verifies the stock Android boot ID against the original kernel, ramdisk and base DTB.
3. Verifies the replacement is gzip-compressed ARM64 Linux Image.
4. Preserves the stock ramdisk, stock base-DTB container and 703-byte trailing stock metadata exactly.
5. Updates the boot header kernel size and recomputes the Android boot ID.
6. Verifies the compiled DTBO overlay against the stock DTBO table; never places that overlay in the boot base-DTB slot.
7. Removes stale embedded vbmeta/footer rather than pretending the original OEM signature authenticates modified bytes.
8. Reads the candidate back and verifies the kernel, ramdisk, DTB, trailing metadata and new boot ID.

## AVB limitation

The stock boot contains an AVB 1.0 footer and embedded vbmeta. The standalone stock vbmeta has a salted SHA-256 hash descriptor for the original boot payload. Any kernel replacement changes the authenticated bytes, so the stock descriptor/signature cannot authenticate the candidate.

The candidate payload also extends beyond the original embedded-vbmeta offset for the current kernel builds. Preserving the old metadata would overlap the repacked payload and would still leave an invalid signature. No trusted Samsung signing key is available, and exact BEYE4 Samsung unlocked-bootloader acceptance has not been established.

Therefore the output is always named ANALYSIS_ONLY_NOT_FLASHABLE. It is a structural research artifact, not permission to write it to the tablet.

## Earlier candidate rejection

The old Build #110 structural candidate is not usable: it placed the DTBO overlay in the boot base-DTB slot, retained a stale boot ID, and retained stale AVB metadata. Do not use it.

## Remaining release gates

- Establish the exact BEYE4 bootloader/AVB policy using target-specific evidence.
- Obtain and verify a recovery/restore path before any device test.
- Verify the exact stock vendor module-load list and vendor_dlkm contents; the stock baseline has three duplicate-export warnings in optional MT6359 modules, while the target configuration selects MT6357 drivers.
- Complete runtime validation of boot, storage, display, touch, radio, audio, battery and thermal behavior on the exact SM-T225 firmware.

Until those gates are independently closed, no candidate is approved for flashing.
