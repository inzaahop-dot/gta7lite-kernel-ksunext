# C9-G — final target compatibility blockers

Date: 2026-12-13
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 (`gta7lite`), T225XXSBEYE4, Android 14,
vendor API 31, MT6765
Scope: read-only static audit. No build artifact was flashed, no partition was written, no
Odin package or boot image was produced. No AVB/Samsung Verified Boot bypass was attempted.

## Consolidated gate table

| Gate | Status | Evidence |
|---|---|---|
| Main AP identity and internal integrity | **PASS (internal), BLOCKED (authenticity)** | 5,915,494,525 bytes, SHA-256 `a235b591…eb2b8f`; footer MD5 `acc020a7…9bf39` equals MD5 of the 5,915,494,400-byte tar body (C9-A). No trusted external reference. |
| Target OS / product identity | **PASS** | Ext4 readback: SM-T225 / gta7lite / gta7litexx, Android 14, `UP1A.231005.007.T225XXSBEYE4`, patch 2025-05-01, vendor API 31, `ro.board.platform=mt6765` (C9-A). |
| `super` / LP metadata / ext4 | **PASS** | LP metadata v10, 2 slots, 5 readonly linear extents; ext4 magic `0xEF53`; block count × 4,096 equals AVB image size for all five partitions (C9-A). |
| DTBO payload vs repository | **PASS** | CI-built `mt8768t_gta7lite_eur_open_00.dtb` 37,357 bytes SHA-256 `6356171b…3992b3e31` is byte-identical to the AP's sole DTBO entry (C9-B). |
| DTBO trailer signature | **BLOCKED** | 4,211-byte Samsung/MTK `SignerVer02` trailer mapped (`cert1`/`cert2`, `SM-T225_EUR_XX_MKEY`, `T225XXSBEYE4`, `20250513164531`, `SRPTL16A011`); RSA verification with both embedded RSA-2048 keys failed over all plausible ranges; no public format/verifier (C9-B). |
| DTBO selection / SKZ-EUR | **BLOCKED** | Entry `id`/`rev`/`custom[]` all zero; no authoritative Samsung selection rule or device-side boot log. Payload is stock-identical, labels alone do not prove incompatibility (C9-B). |
| Kernel configuration parity | **PASS** | Device stock config SHA-256 `f5bd65e8…5f984` vs CI config `63570679…f45009`: exactly six `CONFIG_KSU*` additions, zero other changes; CI control build confirms KSU is the only delta (C9-C). |
| Kernel ABI (static) | **PASS (static), NOT TESTED (runtime)** | CI `Module.symvers` SHA-256 `c9121ab5…16fd3b`, 12,601 symbols, 0 CRC mismatches; four Samsung vendor modules from the AP vendor partition (661 `__versions` entries) show vermagic `4.19.191-28847731-abT225XXSBEYE4 SMP preempt mod_unload modversions aarch64` and `module_layout=0xa6405d15`, 0 CRC mismatches (C9-D). |
| AVB internal consistency | **PASS** | `vbmeta` and `vbmeta_system` header hashes MATCH and RSA-4096 signatures verify with the embedded key (`052e62fb…1f5ea6`); boot/recovery salted hashes MATCH; five dm-verity roots MATCH (C9-E). |
| AVB OEM trust anchor | **BLOCKED** | Only the embedded key is available; no Samsung OEM certificate/chain and no device-side verified-boot record (C9-E). |
| AVB descriptors not present in AP | **NOT TESTED** | `bootloader` (256,000), `lk` (1,784,656), `tee1` (781,536), chain partitions `prism` and `optics` — images are not in this AP (C9-E). |
| Stock recovery image | **PASS (integrity), BLOCKED (route)** | 38,797,312-byte recovery SHA-256 `bffdd1b2…4434f45`; AVB hash MATCH; same kernel as boot (`f31da5ca…`); no restore exercise on SM-T225 (C9-F). |
| Boot / runtime / KernelSU manager | **NOT TESTED** | No boot image was built and no target device was used. Host is TECNO LH7n, not SM-T225. |
| Modified-boot acceptance | **BLOCKED** | No signed custom boot candidate and no Samsung acceptance evidence. |
| Overall | **HOLD** | Static artifacts do not prove bootloader acceptance or SM-T225 runtime behavior. |

## Blockers closed in C9

| C8 blocker | C9 status | Basis |
|---|---|---|
| EXT4 / Android properties **BLOCKED** | **CLOSED → PASS** | Ext4 images extracted from the verified `super`; `build.prop` read directly with `debugfs`; full product/OS identity obtained (C9-A). |
| DTBO payload identity only partial | **CLOSED → PASS** | Repository-built DTBO is byte-identical to the AP entry (C9-B). |
| Kernel config parity on a controlled baseline | **RECONFIRMED → PASS** | Device-embedded stock config differs only by the six KSU options (C9-C). |
| Module ABI only self-built | **CLOSED → PASS (static)** | Samsung's own vendor modules match the build's symbol CRCs exactly (C9-D). |
| AVB checks limited to reported C12 results | **CLOSED → PASS (internal)** | Header hash/signature, boot/recovery salted hashes and all five verity roots independently recomputed (C9-E). |

## Remaining blockers

1. **AP origin authenticity** — footer/checksum consistency is internal only; no trusted
   Samsung reference or signature on the `.tar.md5` container was verified.
2. **DTBO trailer signature and selection** — proprietary `SignerVer02` container not
   verifiable offline; SKZ-vs-EUR selection rule unknown.
3. **AVB OEM trust anchor** — embedded key only; Samsung root and device verified-boot state
   unknown.
4. **Descriptors for `bootloader`, `lk`, `tee1`, `prism`, `optics`** — images absent from
   this AP, so their digests cannot be checked.
5. **Modified-boot acceptance** — no signed custom boot image; Samsung bootloader policy not
   established.
6. **Recovery/restore route** — stock recovery is intact and AVB-covered, but no restore was
   exercised on an SM-T225.
7. **Runtime** — no boot, KernelSU manager connection, module load or peripheral test on the
   target device.

## New evidence produced by C9

- AP footer MD5 equals the tar-body MD5 (`acc020a7…`), proving container integrity.
- Direct ext4 readback of product identity and the exact block-count/AVB-size equality for
  all five logical partitions.
- DTBO payload byte-identity between the repository build and the shipped AP entry.
- Samsung vendor-module symbol-CRC agreement with the KernelSU build (661 entries, 0
  mismatches, `module_layout=0xa6405d15`).
- Independent AVB header-hash and RSA-signature verification with the embedded key, plus
  independent recomputation of the boot/recovery salted hashes and all five dm-verity roots.
- Recovery image header/kernel identity and AVB coverage.

## Checks not performed, and why

| Check | Reason |
|---|---|
| Any flash, partition write, Odin package, boot image, AVB/Samsung bypass | Explicitly out of scope; read-only audit. |
| Bootloader / Download-mode / recovery exercise on SM-T225 | No SM-T225 is connected; host is TECNO LH7n. |
| Samsung OEM trust-anchor verification | No Samsung public key/certificate chain or trusted reference available. |
| Verification of `bootloader`, `lk`, `tee1`, `prism`, `optics` digests | Those images are not contained in the AP. |
| Runtime module load / KernelSU operation | Requires a booted target device. |
| DTBO trailer signature verification | No public specification or matching verifier; all attempted RSA checks failed. |
| AP authenticity against a second trusted source | Not available in this environment. |

## Final status

**HOLD.** `READY TO FLASH` is **not** assigned. C9 closes the EXT4/property, DTBO payload,
config-parity and static-ABI gaps and confirms AVB internal consistency, but the OEM trust
anchor, DTBO trailer/selection, missing partition descriptors, modified-boot acceptance and
runtime behavior remain unproven.

## Safest next step

Continue read-only. The highest-value next evidence, in order, is:

1. A **read-only device record from a real SM-T225** (Download-mode product/CSC/warranty
   fields, or an authorized `getprop`/boot log) to resolve the CSC/region and verified-boot
   state without writing anything.
2. A **second independent source** for the same BEYE4 AP to cross-check the SHA-256
   (cross-source consistency; still not an OEM trust anchor).
3. If full restore readiness is required, hash-check the matching **BL/CP/CSC** packages;
   do not build or flash anything.

No partition write, unlock, AVB bypass or boot attempt should be made on the basis of this
report.
