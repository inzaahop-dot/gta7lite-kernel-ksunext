# SM-T225 BEYE4 boot-image / AVB audit

Status: **HOLD — no flashable boot image is approved.**

This note records the boundary between the successful kernel build and an unverified boot-chain modification. It is intentionally not a flashing or AVB-bypass procedure.

## Known facts for this target

- Device: Samsung Galaxy Tab A7 Lite LTE, SM-T225 / gta7lite.
- Firmware target: Android 14, T225XXSBEYE4.
- The tablet reports an unlocked boot state (`ro.boot.flash.locked=0`, `ro.boot.verifiedbootstate=orange`).
- The stock boot image is Android boot image v2 and contains an AVB footer.
- The standalone stock vbmeta is AVB 1.0, RSA-2048/SHA-256, and contains a hash descriptor for the stock boot image.
- The structural Build #110 candidate reuses the stock footer / embedded metadata after replacing the kernel. Its descriptor therefore still describes the stock boot payload, not the modified candidate.
- The compile workflow is compile-only. A successful kernel compile and ABI comparison do not establish bootloader acceptance or successful runtime boot.

## Cryptographic conclusion

A hash descriptor authenticates the bytes of the image it describes. Changing the kernel changes the boot-image bytes and invalidates the old descriptor. Keeping the old footer does not update that descriptor.

A valid replacement signature requires a signing key trusted by the device, or a device-specific documented boot path that accepts the modified image without that OEM signature. This repository does not possess Samsung's private signing key, and this audit has not established that BEYE4 accepts this particular modified boot image in its current unlocked configuration.

The orange verified-boot state proves the bootloader is reporting an unlocked state. It does **not**, by itself, prove which AVB checks are skipped for each partition or that this candidate will boot.

## Evidence boundaries

- SM-T225 community projects document custom recovery / GSI setups and publish separate AVB-related files. Those workflows are not proof that a kernel-only modified boot image is accepted on stock BEYE4.
- Reports for SM-T227U are not interchangeable with SM-T225. Model, region, bootloader and firmware differences matter.
- TWRP starting successfully is not evidence that the normal boot path will accept a modified boot image.
- No real-device boot test of this Build #110 candidate has been recorded.

## Release gate

Do not label or distribute a candidate as flashable until all of the following are independently established:

1. The image format, header, offsets, ramdisk and DTB are validated against the exact stock target.
2. The AVB relationship for the exact BEYE4 boot chain is understood and supported by target-specific evidence.
3. The final image is produced through a documented, reproducible and device-compatible path.
4. The resulting artifact is clearly identified by SHA-256 and build provenance.
5. A safe recovery path and a verified stock restoration package are available before any real-device test.
6. Runtime boot, storage, radio, display, touch, thermal and KernelSU behavior are tested on the exact SM-T225 firmware.

Until these gates pass, all modified boot images remain **structural research artifacts — NOT FLASHABLE**.

## Current decision

Keep the stock boot image and all partition contents unchanged. Continue compile, ABI, source and image-structure validation independently of AVB. Do not silently strip the footer, rewrite vbmeta flags, or reuse the stock signature as if it authenticated the modified image.
