# C8-D — stock component provenance and recovery readiness

Date: 2026-12-13
Recovery status: **BLOCKED** — inventory and hash identity do not demonstrate a tested restore route.

## Main-AP identity

AP path:

`/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`

AP size 5,915,494,525 bytes; SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`. C8 rechecked the AP hash and extracted each compressed member stream with `tar -xOf "$AP" <member> | sha256sum`; the results match the prior AP inventory.

## Component inventory

| Component | AP member size / SHA-256 | Decompressed size / SHA-256 | Provenance and safe use |
|---|---|---|---|
| `boot.img.lz4` | 17,473,492 / `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df` | 33,554,432 / `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` | AP member equals loose `boot.img.lz4` by hash. Full LZ4 test/decode and boot-header extraction passed in C5/C7. Stock reference only; not a restore procedure. |
| `recovery.img.lz4` | 29,303,278 / `ddcf2bf01eed1f34553393d0b394cefaf119e58e9b5be570160f00847dc95da9` | 38,797,312 / `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45` | AP member full LZ4 test/decode passed. Loose `recovery.img` is 6,325,789 bytes, SHA `2cced05aa876b3a343fcea3d25b1fafae2b133f59cabb66570856aa0537c625d`; it does not match the AP output by size or digest and is not a verified substitute. |
| `vbmeta.img.lz4` | 3,399 / `1ca9914b9391b321293f763e6b05903b88daae58866239c96c117170f9568501` | 7,424 / `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852` | AP member full LZ4 test/decode passed; AVB header/signature analysis is limited as described in C12. Not a complete boot-chain recovery set. |
| `vbmeta_system.img.lz4` | 2,707 / `cca1998ecb0e0c9f0c3fb1c934ab228a9bec66a93cf08edfaf3ec7ccc562c565` | 3,648 / `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b` | AP member full LZ4 test/decode passed; C12 reports its embedded-key signature and five logical hashtrees pass against supplied matching images. Samsung trust and modified-boot acceptance are not established. |
| `dtbo.img.lz4` | 15,436 / `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8` | 41,632 / `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` | AP member full LZ4 test/decode passed; one entry equals CI overlay. 4,211-byte trailer and Samsung selection remain unverified. |

The previously recorded LZ4 commands were `lz4 -t "$D/<member>"` and `lz4 -d "$D/<member>" "$D/<output>"`, both exit 0 for these five AP members. C8 independently verified compressed member hashes directly from the AP. The complete decoded outputs are identified by their hashes above; no extracted output was modified.

## Recovery readiness limits

- The AP member streams are traceable to the rehashed main AP and are useful immutable audit baselines.
- The AP recovery member decompresses to the expected 38,797,312-byte stock recovery payload; the separately loose recovery file is a different object.
- C11/C12 report stock AVB metadata checks, including root/system embedded-key signature checks and five logical hashtrees. They do not authenticate the embedded key to a Samsung trust anchor or establish acceptance of a modified boot.
- C93 reports matching PIT geometry and inventory, but no recovery exercise or verified restore procedure for this exact tablet/firmware.
- The active host is TECNO LH7n, not SM-T225. No recovery-mode, Download-mode, bootloader, or target-device action occurred.

Therefore **Recovery: BLOCKED**. These AP-matched originals may be retained as static reference inputs, but they are not designated as proven recovery/rollback materials. No boot image, Odin archive, installer, or flash package was created; no partition was written.
