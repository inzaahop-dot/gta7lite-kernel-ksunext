# C9-F — stock recovery image and restore readiness

Date: 2026-12-13
Scope: read-only inspection of the stock AP recovery component; no recovery boot, no flash.

## Stock recovery image

| Object | Size | SHA-256 |
|---|---:|---|
| AP member `recovery.img.lz4` | 29,303,278 | `ddcf2bf01eed1f34553393d0b394cefaf119e58e9b5be570160f00847dc95da9` |
| Decoded `recovery.img` | 38,797,312 | `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45` |

Boot-image header parse of the decoded recovery image:

| Field | Value |
|---|---|
| Magic | `ANDROID!` |
| Header version | 2 |
| `os_version` | `0x18000195` → Android 12, patch 2025-05 (matches AVB props) |
| Page size | 2,048 |
| Kernel size / SHA-256 | 15,842,433 / `f31da5ca3c72b62b766f4896f0afcea5057c136501dd2544b57eb6b5cd1b973b` |
| Ramdisk size / SHA-256 | 13,323,412 / `dddde7ee5316b9e457da17250c4de1adcded115751495e0f05c48df3c88275c3` (gzip) |
| Second stage | 0 |
| `recovery_dtbo` / DTB | none declared in this header |

The recovery kernel is the **same** kernel payload as the stock boot image
(`kernel.gz` SHA-256 `f31da5ca…` in both), so boot and recovery share the stock 4.19.191
kernel and differ only in ramdisk.

## AVB coverage of recovery — PASS

`vbmeta.img` contains a hash descriptor for `recovery`: image size 29,616,656 bytes, salt
`12d0405a70d0c9ccdaaf40a93bd71223f9749979be363060ae367ef63016a012`, digest
`255c59d9b334409a44120f8708c91fead387f86d9470a90f55ad0bacf7579dc2`.

Independent recomputation of the salted hash over the first 29,616,656 bytes of the decoded
recovery image matched exactly (`out/avb-hash-verify.txt`):

```
decoded/recovery.img prefix 29616656: salted 255c59d9...dc2 expected 255c59d9...dc2 MATCH
```

So the shipped recovery payload is the exact object described by the stock `vbmeta`.

## Excluded object

A separately present loose `recovery.img` (6,325,789 bytes, SHA-256
`2cced05aa876b3a343fcea3d25b1fafae2b133f59cabb66570856aa0537c625d`) does not match the AP
output in size or hash. It was not used and is not a verified rollback image.

## Restore readiness

- The stock recovery image and the stock boot image are complete, hash-identified AP members
  covered by the stock AVB metadata.
- A restore would require Samsung's signed firmware through Download/Odin mode (at minimum
  the AP; a full restore normally uses BL + AP + CP + CSC). Samsung's bootloader enforces
  signature checks; no unsigned image was built or proposed here.
- No recovery boot, Download-mode session, PIT write, or restore exercise was performed on
  an SM-T225. The available host is a TECNO LH7n.
- Therefore the existence of correct stock origins is **not** a tested restore route.

## Result

**PASS (stock recovery payload integrity and AVB coverage); BLOCKED (restore route not
exercised; no target device).**
