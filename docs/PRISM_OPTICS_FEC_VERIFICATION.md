# PRISM / OPTICS AVB FEC and hashtree verification

Date: 2026-11-30  
Target firmware: SM-T225 / T225XXSBEYE4  
Scope: read-only validation of the PRISM and OPTICS child-partition data, hashtrees, and FEC correction.

## Result

**PASS — both stored hashtrees exactly match a fresh reconstruction after AOSP-compatible FEC correction of data block 0.** The calculated root digests match the signed child-vbmeta hashtree descriptor digests.

This resolves the previously open first-leaf mismatch for these two images. It does not complete the entire firmware AVB chain or authorize installation of the modified kernel.

## Exact inputs and descriptor geometry

| Field | PRISM | OPTICS |
|---|---:|---:|
| Raw image size | 369,098,752 | 20,971,520 |
| Data image size | 363,188,224 | 20,557,824 |
| Hashtree size | 2,867,200 | 167,936 |
| FEC offset | 366,055,424 | 20,725,760 |
| FEC size | 2,899,968 | 163,840 |
| FEC roots | 2 | 2 |
| Data blocks | 88,669 | 5,019 |
| Interleave rounds | 354 | 20 |
| Salt | `839d578a7c3fb67067cf5656f40e023ac96e7ad91448e2cf201d51019d1778c0` | `6727b0441ea866864be507f6c010024b42a3f890e0bd8359b09b6cdd24ca1ec5` |
| Signed root digest | `dd8fa0947bef3e4ab8b69b1d3a2fbf186ff1aa98e2b9fe43293209da19e53794` | `fdf3ce468b94c47d54dfbf5192f8878cd268dfc6639922cb8924e591854347ad` |

The supplied archive contains both sparse and raw forms. The raw images used here have SHA-256:
- PRISM: `ae4846183be4aa9550e1e2150d5891729394e301e6f489d59e4602e59ac66843`
- OPTICS: `dd72607968e947875438b600eec12dcc48d117d9884199c419fc840de6db6545`

## Method

The read-only helper `tools/verify_avb_fec_hashtree.py` follows the AOSP `libfec` parameters and interleave mapping:
- GF(2^8), primitive polynomial `0x11d`;
- Reed-Solomon with 255 symbols and two parity roots;
- AOSP `fec_ecc_interleave` mapping;
- one-error correction per RS codeword for the identified data block.

For each image, the script reconstructs the suspect 4096-byte data block in memory. It then rebuilds every data-block digest and all levels of the Merkle tree, comparing the resulting tree byte-for-byte with the stored tree and comparing the root against the signed descriptor.

AOSP references:
- [AOSP libfec ECC parameters and interleave mapping](https://android.googlesource.com/platform/system/extras/+/main/libfec/include/fec/ecc.h)
- [AOSP libfec block reconstruction and Reed-Solomon decoding](https://android.googlesource.com/platform/system/extras/+/main/libfec/fec_read.cpp)

## Reproduction

Run against the full raw partition images:

```bash
python3 tools/verify_avb_fec_hashtree.py \
  --image prism.raw.img \
  --data-size 363188224 --tree-size 2867200 \
  --fec-offset 366055424 --fec-size 2899968 \
  --salt 839d578a7c3fb67067cf5656f40e023ac96e7ad91448e2cf201d51019d1778c0 \
  --expected-root dd8fa0947bef3e4ab8b69b1d3a2fbf186ff1aa98e2b9fe43293209da19e53794

python3 tools/verify_avb_fec_hashtree.py \
  --image optics.raw.img \
  --data-size 20557824 --tree-size 167936 \
  --fec-offset 20725760 --fec-size 163840 \
  --salt 6727b0441ea866864be507f6c010024b42a3f890e0bd8359b09b6cdd24ca1ec5 \
  --expected-root fdf3ce468b94c47d54dfbf5192f8878cd268dfc6639922cb8924e591854347ad
```

## Verified output

| Result | PRISM | OPTICS |
|---|---:|---:|
| Corrected bytes in data block 0 | 255 | 255 |
| Other symbols corrected in those codewords | 0 | 0 |
| Unchanged codewords | 3,841 | 3,841 |
| Uncorrectable codewords | 0 | 0 |
| Reconstructed tree size | 2,867,200 | 167,936 |
| Full stored tree byte-for-byte match | PASS | PASS |
| Calculated root matches signed descriptor | PASS | PASS |

The first leaf hash after correction matches the stored first leaf. Every other data block is hashed directly from the raw image. The reconstructed complete hashtree is byte-identical to the stored tree in both images.

## Scope limits

This result verifies the PRISM and OPTICS hashtree/FEC data for the exact raw images and descriptor parameters above. It does **not**:
- verify every AP/BL/CP/CSC/HOME_CSC archive member;
- verify all root-vbmeta hash targets or logical partitions in `super.img`;
- prove the device's hardware root of trust accepts modified boot images;
- provide a Samsung signing key or create an OEM signature;
- prove bootloader acceptance, recovery, or device runtime stability.

The modified KernelSU boot candidate remains unauthenticated by the stock boot descriptor. Overall release status remains **HOLD — DO NOT FLASH**.


## Synthetic FEC regression tests — 2026-12-01

The decoder now has a CI-backed synthetic end-to-end regression test in addition to the single-codeword tests. It constructs a small protected data-plus-hashtree image, generates the two-root RS parity for each byte position, corrupts 255 symbols in data block 0, and runs the same `rebuild_tree()` path used by the command-line verifier.

Verified in GitHub Actions:
- [AVB FEC unit-test run #2](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46699893947) — success.
- [AVB FEC unit-test run #1](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46699880633) — success.
- Five tests pass: single-symbol correction at data/parity positions, unchanged codeword, invalid codeword length, synthetic block reconstruction with 255 corrected bytes and byte-identical hashtree, and rejection of inconsistent FEC geometry.

**Scope distinction:** these CI tests validate the decoder and full block/tree reconstruction against synthetic test data. They do not download or independently rerun the PRISM and OPTICS raw-image checks in CI. The PRISM/OPTICS values above remain a separate read-only audit result for the exact raw-image hashes and descriptor geometry listed in this report.
