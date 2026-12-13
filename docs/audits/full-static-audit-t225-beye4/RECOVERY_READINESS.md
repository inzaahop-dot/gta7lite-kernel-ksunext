# Recovery readiness — SM-T225 BEYE4

## Disposition

**NOT READY — HOLD. No candidate image or flash package was created.**

The AP's internal TAR.MD5 footer now validates against its aligned TAR prefix, and the requested LZ4 components plus stock boot sections have been checked. The CI artifact remains compile-only and contains no Android boot image. Static evidence is still insufficient to establish a safe boot or rollback path.

## Readiness gates

| Gate | Result | Evidence / remaining work |
|---|---|---|
| Original package available | **PASS (presence only)** | AP and companion firmware archives exist on the device. |
| Original AP internal integrity | **PASS** | AP size 5,915,494,525; SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`; footer MD5 matches the 5,915,494,400-byte aligned TAR prefix. Independent source authenticity is not established. |
| Stock boot header known | **PASS** | Full LZ4 test/decompression passed. Android boot v2, page size 2,048, kernel/ramdisk/DTB sizes, offsets and cmdline were read from the 33,554,432-byte raw output (SHA `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`). |
| Stock boot sections extracted | **PASS (static)** | Kernel gzip and ramdisk were extracted by header sizes; kernel gzip test passed, raw kernel release/ARM64 magic obtained; ramdisk gzip test and cpio listing passed. Embedded DTB container was hashed but not internally decoded. |
| Recovery candidate matches AP | **BLOCKED** | Loose `recovery.img` is 6,325,789 bytes (SHA `2cced05aa876b3a343fcea3d25b1fafae2b133f59cabb66570856aa0537c625d`); AP `recovery.img.lz4` frame declares 38,797,312 output bytes (compressed AP member SHA `ddcf2bf01eed1f34553393d0b394cefaf119e58e9b5be570160f00847dc95da9`). Matching content was not established. |
| Candidate boot assembled | **NOT DONE / NOT APPROVED** | No `boot.img` was assembled. Build artifact provides standalone kernel `Image.gz` only. |
| Header offsets / stock payload integrity | **PASS (static extraction)** | Kernel, ramdisk and embedded DTB section offsets/sizes are consistent with page alignment and within raw boot bounds; no repack was attempted. |
| Original DTBO decoded | **PASS (payload), WARNING (trailing bytes)** | AP DTBO LZ4 validates; its single 37,357-byte entry hash matches the CI overlay. 4,211 bytes beyond declared table size remain uninterpreted. |
| Original VBMeta decoded | **PASS (LZ4 and AVB0 magic), BLOCKED (verification)** | Both current AP files decompress and begin `AVB0`; descriptors, signatures, key, chain, rollback and partition digests remain unverified. |
| AVB acceptance for modified boot | **BLOCKED** | No authenticated custom signing/enrollment route or bootloader acceptance evidence. Repository C11 notes the stock boot descriptor does not match modified bytes in its previously reviewed candidate. |
| Stock recovery image usable for rollback | **BLOCKED** | A recovery file is present; no recovery/Download-mode restoration route for a modified boot was tested. |
| Bootloader state / rollback index | **BLOCKED** | No device setting/state or rollback counter inspection was performed. |
| Physical runtime validation | **NOT DONE** | No boot attempt, module load, KernelSU runtime, or peripherals testing. |
| Target hardware identity | **BLOCKED** | Android shell reports `TECNO LH7n`, not SM-T225; no physical T225 was connected for this audit. |

## Data required before reconsidering

1. Establish AP provenance against an independently trusted Samsung checksum/source; the matching internal MD5 alone does not authenticate it.
2. Parse the DTBO table's 4,211 trailing bytes and decode the boot's 407,377-byte embedded DTB container; verify overlay/base-tree relationships and selection order.
3. Parse current AP VBMeta and VBMeta_system descriptors, signature algorithms, keys, chains, rollback indexes and partition digests with a trusted AVB verifier. Check exact image relationships without creating a candidate boot image.
4. Reconcile boot header OS version `0x18000195` with system build properties and AP `OS14` label; `super.img.lz4` internals were not examined.
5. Establish and document an exact-device recovery route using validated stock artifacts. The loose `recovery.img` was not proven to match the AP `recovery.img.lz4`; file presence is not proof of rollback.
6. Only after independent review, define a controlled physical validation plan with verified rollback inputs and explicit user authorization. No such plan or test is authorized/performed by this audit.

## Physical-device-only checks

The following cannot be established by this static audit:

- Samsung bootloader acceptance/verified-boot state for a modified image.
- Actual boot success and kernel log/early-init behavior.
- KernelSU driver/daemon/manager handshake and policy behavior.
- Loading of vendor/build modules on the actual firmware.
- Display, touch, Wi-Fi, Bluetooth, modem, audio, cameras, USB, charging, thermal, suspend/resume and storage operation.
- Recovery/Download-mode restoration and rollback behavior.

**Decision:** continue only with read-only DTBO/VBMeta/system-metadata analysis. Do not construct a boot image, package or flash anything. Physical validation still requires the target SM-T225 and a separately authorized plan.

**Input exclusion:** `no recavery/AP.tar` was not used for boot, recovery, DTBO, VBMeta, super, or compatibility analysis. Earlier read-only hash/list commands are excluded; analysis inputs came from the named main AP only.
