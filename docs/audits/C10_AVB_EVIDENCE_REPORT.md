# C10 — AVB evidence precision

Date: 2026-12-13
Inputs: `decoded/vbmeta.img` (7,424 bytes, SHA-256 `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852`), `decoded/vbmeta_system.img` (3,648 bytes, SHA-256 `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b`).

## 1. Reproducible checks (all PASS)

Both vbmeta files: version 1.0, algorithm `SHA256_RSA4096`, auth block 576 bytes, auxiliary block 6,080 (vbmeta.img) / 2,304 (vbmeta_system.img), rollback index 0, rollback index location 0, flags 0, release string `avbtool 1.2.0`.

vbmeta.img:
- stored header hash `beb9d560cc8ec347813243042f743da1d94b46e100d8801e947978a1d5dce0ad`; computed MATCH; signature Verified OK with the embedded public key (public-key SHA-1 `052e62fb1f01fab89b226b38cd8960296a1f5ea6`); descriptors SHA-256 `e407818f53cfc45c2c95fc62f8d25eedef115ab3397b4436b2f0ddd510f308e4` (5040 bytes).

vbmeta_system.img:
- stored header hash `e00cb37922046ea47d6bd65bbe180e93c2dc124aa2ad3c9178ce8efa38178362`; computed MATCH; signature Verified OK with the same embedded public key; descriptors SHA-256 `657b01de315ce0baf99636871d62ec40535d453c005da76997a4983cef0535f2` (1272 bytes).

## 2. Descriptors

vbmeta.img descriptors:
- chain partition `prism`, rollback index location 1, public key SHA-1 `052e62fb…1f5ea6`.
- chain partition `optics`, rollback index location 2, public key SHA-1 `052e62fb…1f5ea6`.
- hash descriptor `boot`: image size 17,734,160, salt `af219c23…`, digest `ac9f7fe0…b9f634`.
- hash descriptor `bootloader`: image size 256,000.
- hash descriptor `lk`: image size 1,784,656.
- hash descriptor `recovery`: image size 29,616,656, salt `12d0405a…`, digest `255c59d9…f7579dc2`.
- hash descriptor `tee1`: image size 781,536.
- hashtree descriptors for `odm` (4,194,304), `product` (1,356,644,352), `system` (3,534,381,056), `system_ext` (269,991,936), `vendor` (626,642,944), each with a root digest (all five MATCH; see section 3).

vbmeta_system.img repeats the same five hashtree descriptors (odm, product, system, system_ext, vendor) under the same embedded key.

## 3. Image hash / verity recomputation

- Boot salted hash: prefix 17,734,160 bytes, salt `af219c23…`, digest `ac9f7fe0f1ff49ec2646c81b5ce19e035cda9ab5d09fe2f5b5afc43052b9f634` — MATCH.
- Recovery salted hash: prefix 29,616,656 bytes, salt `12d0405a…`, digest `255c59d9b334409a44120f8708c91fead387f86d9470a90f55ad0bacf7579dc2` — MATCH.
- dm-verity roots recomputed independently from extracted data blocks (data blocks only, 4,096-byte blocks, descriptor salts); all five MATCH:
  - odm: `06aac7b479e3aa15705b0fa82f409920690d85b8bfeadc163a7abe3db867fae6`
  - product: `1640e777f22c0984d7c2b931d1800e7a7e981015964a7030e38f3d09f603abe3`
  - system: `966a78691a117188263a7e5f0d15a1a077499697b0b5cce1bbfe340aebbca4e2`
  - system_ext: `d802e6f2b3bb1f3046e4b58f26386f1111d5adce12ab3dab751b07ea78a08de2`
  - vendor: `7b9e930baa26dfa88cf6a357ba279bc54a98f527c031e1dcd47aed801085f4ec`

## 4. What the embedded key proves

- The embedded key is carried inside the vbmeta files. The checks above (header hash, RSA-4096 signature, descriptor digest checks, salted image hashes, verity roots) are self-consistent with that key.
- This proves **internal consistency** of the vbmeta and the boot/recovery image digests against the descriptors, not that the key is the Samsung's OEM root of trust.

## 5. Scope limits

- The DTBO has no AVB descriptor; it is not covered by these checks. Its trailer (SignerVer02) is unvalidated (see C10_DTBO_TRAILER_REPORT.md).
- Descriptors for `bootloader`, `lk`, `tee1`, `prism`, `optics` are present in vbmeta, but the images are not in this AP, so those digests cannot be checked.
- The in-image vbmeta (2,112 bytes) embedded in boot/recovery after the AVB image_size covers only the `boot` (and analogously the recovery) hash descriptor; it is a different object from the 7,424-byte `vbmeta.img`.

## 6. Needed for an OEM trust anchor

- The Samsung OEM AVB public key / certificate chain, or a device-side verified-boot record (e.g. the key hash recorded by the bootloader). Without it, the OEM trust anchor and modified-boot acceptance remain unestablished.

## Failed check note

An ad-hoc scraper (`out/avb-hash-verify.txt`) misparsed the AVB footer and reported bogus hash values; the results above come from `avbtool` and the independent parser in `out/avb_verify.py`, which agree (MATCH / Verified OK).
