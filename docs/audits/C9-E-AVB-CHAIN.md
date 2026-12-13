# C9-E — AVB chain: internal consistency, descriptors and trust anchor

Date: 2026-12-13
Target: SM-T225 BEYE4
Scope: read-only AVB parsing and hashing; no image was signed, flashed or booted.

## VBMeta headers

| Object | Size | SHA-256 | Auth / Aux | Stored hash vs computed | Signature |
|---|---:|---|---|---|---|
| `vbmeta.img` | 7,424 | `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852` | 576 / 6,080 | `beb9d560…dce0ad` **MATCH** | **Verified OK** |
| `vbmeta_system.img` | 3,648 | `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b` | 576 / 2,304 | `e00cb379…8178362` **MATCH** | **Verified OK** |

Both headers: version 1.0, algorithm `SHA256_RSA4096`, rollback index 0, rollback index
location 0, flags 0 (AVB verification enabled; no disable-verity/disable-verification flag),
release string `avbtool 1.2.0`.

The signature was checked with the public key embedded in the header itself (RSA-4096,
public-key SHA-1 `052e62fb1f01fab89b226b38cd8960296a1f5ea6`), reconstructed to DER/PEM:

```sh
openssl dgst -sha256 -verify out/vbmeta-pub.pem \
  -signature out/vbmeta-sig.bin out/vbmeta-signed-blob.bin
# Verified OK
```

`out/avb-verify-both.txt` records both headers. This proves the header hash and signature are
internally consistent with the embedded key. It does **not** prove the key is Samsung's OEM
root of trust.

## Descriptors in `vbmeta.img`

| Partition | Type | Image size | Digest / root | Check |
|---|---|---:|---|---|
| `prism` | chain, rbi 1 | — | key `052e62fb…` | **NOT TESTED** (image not in AP) |
| `optics` | chain, rbi 2 | — | key `052e62fb…` | **NOT TESTED** (image not in AP) |
| `boot` | hash | 17,734,160 | `ac9f7fe0…b9f634` | **PASS** (salted hash) |
| `bootloader` | hash | 256,000 | `1a892d86…63c5a2d` | **NOT TESTED** (image not in AP) |
| `lk` | hash | 1,784,656 | `53f077d4…19d76f` | **NOT TESTED** (image not in AP) |
| `recovery` | hash | 29,616,656 | `255c59d9…f7579dc2` | **PASS** (salted hash) |
| `tee1` | hash | 781,536 | `cca81cd6…04a8b44` | **NOT TESTED** (image not in AP) |
| `odm` | hashtree | 4,194,304 | root `06aac7b4…867fae6` | **PASS** |
| `product` | hashtree | 1,356,644,352 | root `1640e777…603abe3` | **PASS** |
| `system` | hashtree | 3,534,381,056 | root `966a7869…bca4e2` | **PASS** |
| `system_ext` | hashtree | 269,991,936 | root `d802e6f2…a08de2` | **PASS** |
| `vendor` | hashtree | 626,642,944 | root `7b9e930b…85f4ec` | **PASS** |

AVB properties also state `com.android.build.boot.os_version=12`,
`system.os_version=14`, `vendor.os_version=12` and
`security_patch=2025-05-01` for boot/system/vendor, consistent with C9-A's property readback
and the boot header `os_version=0x18000195`.

`vbmeta_system.img` repeats the same five hashtree descriptors (`odm`, `product`, `system`,
`system_ext`, `vendor`) under the same embedded key; all roots match the same values.

## Independent cryptographic checks

- Boot salted hash: first 17,734,160 bytes, salt `af219c23…6ffe9acb` → `ac9f7fe0…b9f634`
  **MATCH** (`out/avb-hash-verify.txt`).
- Recovery salted hash: first 29,616,656 bytes, salt `12d0405a…16a012` → `255c59d9…f7579dc2`
  **MATCH**.
- dm-verity roots recomputed independently from the extracted data blocks, with each
  descriptor's salt, block size 4,096 and parameters (`out/verity-root-check.txt`):

```
odm         data_blocks=1024    depth=3 root 06aac7b4...867fae6 MATCH
product     data_blocks=331212  depth=4 root 1640e777...603abe3 MATCH
system      data_blocks=862886  depth=4 root 966a7869...bca4e2 MATCH
system_ext  data_blocks=65916   depth=4 root d802e6f2...a08de2 MATCH
vendor      data_blocks=152989  depth=4 root 7b9e930b...85f4ec MATCH
```

The extracted ext4 block counts equal the AVB image sizes exactly (C9-A), so these checks
cover the complete AVB-described data regions.

## Scope limits

- **DTBO has no AVB hash descriptor.** DTBO integrity is therefore not covered by `vbmeta`;
  it depends on the Samsung/MTK trailer, which was mapped but not validated (C9-B).
- `bootloader`, `lk`, `tee1`, `prism` and `optics` images are not contained in this AP, so
  their descriptors are **NOT TESTED**.
- The embedded AVB key proves only internal consistency. No Samsung OEM public key,
  certificate chain or device-side verified-boot record was available, so the trust anchor
  and modified-boot acceptance remain **BLOCKED**.
- No AVB signing, unlocking, `--disable-verity`, `--disable-verification` or flashing was
  performed.

## Result

**PASS (AVB internal consistency: header hash, signature, boot/recovery salted hashes and all
five dm-verity roots); BLOCKED (OEM trust anchor, DTBO coverage, descriptors for images not
present in the AP).**
