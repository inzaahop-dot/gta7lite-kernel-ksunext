# Full static compatibility audit — Samsung SM-T225 BEYE4 + KernelSU Next

**Audit date:** 2026-12-13

**Target firmware:** `T225XXSBEYE4` / AP `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`

**Build under review:** [GitHub Actions run 49133980306](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49133980306), commit `fcc51e7828e6189e396987470b5054a21d1ff199`

**Artifact:** `t225-beye4-kernelsu-compile-only`, artifact ID `16685363195`

**Scope:** offline/static compatibility and provenance only. No kernel build was run during this audit; no firmware source file was modified; no boot image or flash package was created; no device partition was read or written.

## Executive disposition

**HOLD — static build compatibility evidence is positive but insufficient for boot or installation readiness.**

The exact AP archive is present on the TECNO host. Its 125-byte suffix is a correctly formatted Samsung-style TAR.MD5 footer, and the MD5 of the exact 512-byte-aligned TAR prefix matches the footer. The AP is internally checksum-consistent; authenticity against an independent trusted Samsung source is still unverified.

The five requested AP members (boot, recovery, DTBO, VBMeta, VBMeta_system) were extracted to a temporary directory on the host. Full LZ4 tests and decompressions passed, with output lengths matching their frame declarations. The boot raw image, kernel gzip stream, ramdisk gzip stream, and embedded config were extracted and checked. A material new result is that the current AP's DTBO table contains one 37,357-byte overlay whose SHA-256 exactly matches the CI overlay artifact. Static metadata/config alignment is stronger than previously established, but none of these checks proves device boot or AVB acceptance.

The build artifact itself passes the recorded compile-only checks: ARM64 `Image.gz`, expected kernel release, MT6765 platform config, target board/MT8768T DT overlay, nine AArch64 modules with matching vermagic, and byte-identical `Module.symvers` to the workflow's stock-config control. These are not a physical boot test, not a proof that the exact SKZ overlay is selected by Samsung's boot chain, and not a proof of AVB acceptance.

### Overall checks

| Test | Result | Evidence / limitation |
|---|---|---|
| A. Firmware files available | **PASS** | AP, boot, recovery, BL/CP/CSC/HOME_CSC and optics files were listed and SHA-256 hashed on Android. |
| B. AP TAR listing | **PASS** | `tar -tf` and `tar -tvf` listed the AP members and their sizes. |
| B. Appended TAR.MD5 verification | **PASS** | AP size `5,915,494,525`; suffix length 125; aligned TAR prefix length `5,915,494,400`; computed MD5 `acc020a7f93f9e6f0d812e7a9b89bf39` matches footer. No independent source-authenticity check. |
| C. Requested AP component extraction | **PASS** | Five named members extracted from only the main AP into `/data/local/tmp/t225-offline-audit-20261213/`; each extracted SHA matches its AP-member SHA. |
| D. Full LZ4 frame validation | **PASS** | `lz4 -t` and `lz4 -d` exit 0 for all five; actual decompressed sizes match frame declarations. |
| D. Stock boot image and sections | **PASS (static structure)** | Full 33,554,432-byte boot output SHA recorded; boot header v2 and page/component offsets checked; kernel and ramdisk extracted and validated. No repack was made. |
| E. Current AP DTBO entry | **PASS (identity)/WARNING (trailing bytes)** | Valid `d7b7ab1e` DT table has one 37,357-byte FDT entry, SHA identical to CI overlay. 4,211 bytes beyond declared table `total_size` remain uninterpreted. |
| E. Current AP VBMeta payloads | **PASS (decompression/magic), BLOCKED (AVB validation)** | Both LZ4 frames pass; raw payloads begin `AVB0`. Signatures, descriptors, chain, trusted key, and rollback policy were not verified. |
| F. CI artifact provenance and checks | **PASS** | Run succeeded; downloaded artifact hashes match its recorded output hashes. |
| G. Original-kernel comparison | **PASS (static extraction)/WARNING (distinct binaries)** | Stock kernel gzip integrity, ARM64 Image magic, release string, raw size/hash, and embedded config were checked. Stock and CI raw kernel hashes differ; direct runtime equivalence is not claimed. |
| H. Architecture/platform/version/config alignment | **PASS (static evidence)/WARNING** | Stock and CI images are ARM64 and report the same release; normalized stock-vs-CI config diff has no non-KSU symbol changes. Boot header OS field still decodes Android 12.0.0 / 2025-05 despite AP `OS14` label. |
| I. Compatible boot image packaging | **BLOCKED / NOT APPROVED** | No exact full-image comparison, AVB decision, verified signing path, or safe tested recovery route. No package was made. |
| J. Physical recovery/runtime proof | **BLOCKED** | Requires controlled physical-device testing; none was performed. |

## Confirmed positive evidence

- CI run `49133980306` completed successfully at commit `fcc51e7828e6189e396987470b5054a21d1ff199` on `work/t225-beye4-c106-compile-preflight`.
- Build artifact `Image.gz` is 15,868,693 bytes, gzip integrity passes, decompressed kernel image is 32,651,264 bytes, and ARM64 Image magic is present at offset `0x38`.
- Build release: `4.19.191-28847731-abT225XXSBEYE4`.
- Build config includes `CONFIG_ARM64=y`, `CONFIG_MTK_PLATFORM="mt6765"`, `CONFIG_MODULES=y`, `CONFIG_MODVERSIONS=y`, `CONFIG_KSU=y`, and `CONFIG_KSU_MANUAL_HOOK=y`.
- Stock-config and KSU `Module.symvers` files are byte-identical (12,601 rows); `modules.order` is also byte-identical to the stock-config control. The recorded CRC report has no missing symbols and no shared CRC mismatches.
- Nine generated modules are ELF64 AArch64 and have vermagic `4.19.191-28847731-abT225XXSBEYE4`. This does not establish that the exact firmware loads them or that their runtime dependencies are satisfied.
- The CI workflow manifest explicitly states compile-only and no boot image/flashable package.
- The downloaded artifact's `module-preflight-summary.txt` (SHA-256 `f7067f05be86435528f509149a6b64340a46aad1f657aa8b161d09e53d2afa74`) reports nine ARM64 modules and matching vermagic; each archived `.ko` SHA-256 and its `readelf` result are listed in `KERNEL_COMPARISON.md`.

## Issues and unresolved compatibility questions

1. **AP source authenticity remains unverified (WARNING):** The internal footer now validates, but MD5 is not a trusted signature and no independent trusted Samsung checksum/source was compared. An earlier report's mismatch value `1ba402198e8cfd987829e8d3ee86b8e2` is superseded; it was not reproduced against the unchanged AP SHA.
2. **Boot header OS-version discrepancy (WARNING):** Android boot header `os_version=0x18000195` conventionally decodes as Android 12.0.0 with patch level 2025-05. This differs from the AP filename's `OS14` and the build's Android 14 target label. It may be stale header metadata; the exact system build identity was not read from `super.img`.
3. **Board/region and DTBO selection (WARNING):** The AP's sole extracted overlay entry is byte-identical to the CI artifact labeled `EUR OPEN 00` (same 37,357-byte size and SHA-256). The AP filename is SKZ; exact bootloader selection/order and hardware behavior still need proof. The DT table declares 37,421 bytes within a 41,632-byte decompressed payload; the remaining 4,211 bytes are not interpreted.
4. **AVB acceptance (BLOCKED):** Current VBMeta payloads are correctly decompressed and begin with `AVB0`, but their descriptors, signatures, key, chain, rollback index, and boot-image digest acceptance were not validated with a trusted AVB verifier/key set.
5. **Stock vs CI kernel content differs:** Stock raw kernel is 32,518,160 bytes, SHA-256 `a4be3803f1be533ad91e70be1be99a30c0f470bac2e0e6bc672e852ccb417eb5`; CI raw Image is 32,651,264 bytes, SHA-256 `9b1bc8f748afbda863505f01e27c9eaf6bc2e489c048198e006a5f5f6813fdc1`. The release string and architecture match, but hashes and sizes differ. This is expected for a different build and does not alone establish compatibility or incompatibility.
6. **Static build warnings:** Artifact `duplicate-export-warnings.txt` (SHA-256 `4c634c3f51840cb41ae10922240439f5cd60ecde459428a10590eb5307fee309`) reports duplicate exports for `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`. `vmlinux-program-headers.txt` (SHA-256 `99bfee5806f3b4153a7cb279283c37301190a4b51894340845f349cf48d2016a`) lists an RWE LOAD segment. These static warnings do not alone prove a boot failure; they require review, and no claim that they are harmless is made here.

## Final conclusion

**Confirmed:** internal AP TAR.MD5; five requested LZ4 frame checksums and decompressed sizes; stock boot v2 structure; stock kernel/ramdisk extraction and gzip integrity; ARM64 stock kernel and release; embedded stock config; no non-KSU symbol differences between extracted stock config and CI config; and exact hash identity between the AP DTBO entry and CI overlay.

**Not confirmed:** AP authenticity from an independent Samsung source; the meaning of DTBO trailing bytes; embedded boot DTB container contents; VBMeta signatures/descriptors/chain/rollback checks; actual bootloader overlay selection; modified-boot AVB acceptance; module loading; actual boot, KernelSU startup, peripherals, or exact-device recovery.

**No confirmed kernel-versus-stock binary incompatibility was found.** The binaries are demonstrably distinct, while architecture, release, and normalized non-KSU config align. That static alignment is not sufficient proof of compatibility. The OS-version field remains a metadata warning.

**Next stage:** continue only with read-only integrity reconciliation and exact-image structural analysis. Do **not** create or flash a candidate image. Physical tablet tests are needed for bootloader acceptance, kernel boot, KernelSU runtime, module loading, peripheral behavior, and recovery/restore.

Supporting files: [compatibility matrix](COMPATIBILITY_MATRIX.md), [boot image report](BOOT_IMAGE_REPORT.md), [kernel comparison](KERNEL_COMPARISON.md), [recovery readiness](RECOVERY_READINESS.md), [hash inventory](SHA256SUMS.txt).

## Provenance and command evidence index

Every firmware file hash below is from the exact absolute path shown in `SHA256SUMS.txt`, calculated on Android with `sha256sum`. The AP member hashes are from `tar -xOf "$AP" MEMBER | sha256sum`; the TAR listing and size values are from `tar -tvf "$AP"`. The device did **not** identify as an SM-T225: live `getprop ro.product.model` returned `TECNO LH7n`, while `getprop ro.build.fingerprint` returned `TECNO/LH7n-RU/TECNO-LH7n:14/UP1A.231005.007/250416V782:user/release-keys`. These are live system-property command results (no standalone file SHA applies); therefore no physical tablet, boot, recovery, or runtime claim is made.

| Conclusion | Input file and SHA-256 | Command/result |
|---|---|---|
| Named AP is readable as a TAR and lists boot, recovery, super, userdata, vbmeta, dtbo, verified firmware and FOTA members. | AP file, `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f` | `tar -tf "$AP"` and `tar -tvf "$AP"` exited 0; exact names/sizes in `BOOT_IMAGE_REPORT.md`. |
| AP TAR.MD5 footer matches the exact aligned TAR prefix. | AP SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`, 5,915,494,525 bytes. | `tail -c 125 "$AP" \| xxd -g 1` → 32 hex chars + two spaces + basename + newline; `stat -c %s "$AP"`; `expr 5915494525 % 512` → 125; `expr 5915494400 % 512` → 0; `head -c 5915494400 "$AP" \| md5sum` → `acc020a7f93f9e6f0d812e7a9b89bf39`, equals footer; `tar -tf "$AP"` exit 0, 15 entries. |
| Loose boot file equals AP boot member byte-for-byte by SHA-256. | Loose boot and AP member both `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df`. | `sha256sum "$BOOT"` and `tar -xOf "$AP" boot.img.lz4 \| sha256sum` returned identical digests. |
| Boot's first LZ4 block exposes a valid Android header v2. | `boot.img.lz4`, SHA above. | `xxd -l 32 "$BOOT"` → LZ4 magic; `od -An -tx4 -j 15 -N 4 "$BOOT"` → `80100000` (stored 1 MiB block); `dd ... skip=19 ... \| xxd` → `ANDROID!`; `od` of header words → kernel 15,842,433; page 2,048; version 2. |
| Boot header says Android 12.0.0 / 2025-05 under standard bit-field decoding. | Same `boot.img.lz4` SHA. | Header `os_version` raw word `0x18000195` from `dd ... \| od`; decode: major `(word >> 25) & 0x7f = 12`, minor `(word >> 18) & 0x7f = 0`, patch `(word >> 11) & 0x7f = 0`, year `2000 + ((word >> 4) & 0x7f) = 2025`, month `word & 0xf = 5`. This is a metadata warning, not a proof of OS incompatibility. |
| All five requested AP LZ4 members fully validate and decompress. | Compressed AP member hashes are listed in `BOOT_IMAGE_REPORT.md`; raw output hashes are also listed there. | Per member: `tar -xOf "$AP" "$member" > "$D/$member"`; `sha256sum`; `"$D/lz4" -t "$D/$member"` → exit 0; `"$D/lz4" -d "$D/$member" "$D/$raw"` → exit 0; `stat -c %s "$D/$raw"` matches declared frame content size. |
| Stock kernel gzip stream, ARM64 header and release are confirmed. | AP `boot.img.lz4` SHA `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df`; raw boot SHA `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`; extracted `kernel.gz` SHA `f31da5ca3c72b62b766f4896f0afcea5057c136501dd2544b57eb6b5cd1b973b`; uncompressed kernel SHA `a4be3803f1be533ad91e70be1be99a30c0f470bac2e0e6bc672e852ccb417eb5`. | `lz4 -t`, `lz4 -d`; `dd` section extraction by header offsets; `gzip -t "$D/kernel.gz"` → exit 0; `gzip -dc ...`; `xxd -p -s 56 -l 4` → `41524d64`; `strings` → exact BEYE4 release. |
| Extracted stock kernel config aligns with CI except for KSU additions. | `stock.config` 158,701 bytes, SHA `f5bd65e8a5afd0aafefcd66923f13ab752c4b531e8a34ad3e57017f735adf984`; CI configs and hashes in `SHA256SUMS.txt`. | `grep -aob 'IKCFG_ST\|IKCFG_ED'`; bounded `dd` extraction; `gzip -t` → exit 0; normalize CONFIG assignments with `grep ... | sort`; `diff -u` vs CI stock baseline shows only explicit `# CONFIG_KSU is not set`; vs CI KSU config shows six KSU-only entries, no non-KSU changes. |
| The exact AP DTBO entry equals the CI overlay artifact. | Raw `dtbo.img.raw`: 41,632 bytes, SHA `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`; extracted entry: 37,357 bytes, SHA `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`. | Decode LZ4 then inspect `d7b7ab1e` header (`total_size=37421`, one entry at offset64/size37357); `dd ... skip=64 count=37357`; `sha256sum` equals CI `mt8768t_gta7lite_eur_open_00.dtb`. Trailing 4,211 bytes unparsed. |
| Correct AP VBMeta outputs begin with AVB magic. | `vbmeta.img.raw` SHA `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852`; system SHA `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b`. | Exact member SHA check, `lz4 -t`, `lz4 -d`, `xxd -l 4` → `AVB0`; AVB signatures/descriptors not yet parsed or verified. |
| CI run and artifact describe a compile-only build. | Artifact outputs: `Image.gz` `23b46ba318c6f96c4a394223492ab1267e8a4d5f9dd950ed5d28655dfb5133dc`; build manifest/hash file recorded in downloaded artifact `manifest.txt` / `build-output-sha256.txt`. | `gh run view 49133980306 ... --json ...` → `completed/success`, head commit `fcc51e...`; artifact downloaded with `gh run download`; `sha256sum -c` against `build-output-sha256.txt` → all three outputs OK; `manifest.txt` states no boot/flash package. |
| Build kernel is ARM64 and carries the expected release. | CI artifact `Image.gz` SHA above; decompressed audit Image SHA `9b1bc8f748afbda863505f01e27c9eaf6bc2e489c048198e006a5f5f6813fdc1`. | `gzip -t Image.gz` → exit 0; Python header parse → magic `ARMd`, image size 32,651,264; banner `Linux version 4.19.191-28847731-abT225XXSBEYE4`. |
| Build FDT is a target overlay identified with EUR OPEN 00 / MT8768T. | CI file `mt8768t_gta7lite_eur_open_00.dtb`, `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`. | FDT header parser → magic `0xd00dfeed`, totalsize 37,357, version 17; `strings` finds `Samsung,Tab-A7-Lite EUR OPEN 00` and `Mediatek,MT8768T`; CI `dtbo-overlay-audit.txt` classifies overlay, not base DTB. |
| Build KSU Module.symvers matches its stock-config control. | `Module.symvers` and `Module.symvers-stock-baseline`, each SHA `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`. | `cmp Module.symvers Module.symvers-stock-baseline` → exit 0; CI CRC audit → 12,601 exports, no missing names/shared CRC mismatch. |
| KernelSU build options differ from stock control only in six KSU options. | CI `kernel-config` SHA `635706796289b723ce5ad748a5024e07ca0078081ba05ca8723cf67399f45009`; stock-control `kernel-config-stock-baseline` SHA `f3c1abb890b372979932b3f629e821790f4d7b01438792115107bea9fd70252c`. | `stock-vs-build-config-diff.txt` → six differences, all KSU-prefixed; `stock-vs-kernelsu-config-parity.txt` → unexpected non-KSU changes 0. |
| CI artifact declares compile-only scope and no boot/flash package. | `manifest.txt`, SHA-256 `714cec9a70b86ac8c32f37d702efbc827bf439093b358e6e42b2ce6e80d28d9d`; `build-output-sha256.txt`, SHA-256 `ddfa28811b67eb7319bf7b5f3f6aec0e9c6d332b174e4b8d11941eb8e47b21ba`. | `cat manifest.txt` → compile-only, no boot image or flashable package; `sha256sum -c build-output-sha256.txt` from the artifact's parent → all three recorded outputs verified. |
| CI reports duplicate module exports. | `duplicate-export-warnings.txt`, SHA-256 `4c634c3f51840cb41ae10922240439f5cd60ecde459428a10590eb5307fee309`. | `cat duplicate-export-warnings.txt` → warnings for `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`; no runtime inference. |
| Static program-header report lists an RWE LOAD segment. | `vmlinux-program-headers.txt`, SHA-256 `99bfee5806f3b4153a7cb279283c37301190a4b51894340845f349cf48d2016a`. | `grep -n 'LOAD.*RWE' vmlinux-program-headers.txt` → LOAD at offset `0x010800` marked `RWE`; no runtime permission claim. |

All five requested LZ4 components were decoded on the Android host after matching their extracted compressed-member SHA-256 values to the main AP. LZ4 test/decompression returned zero and the actual output lengths matched the frame-declared content sizes. The raw DTBO entry and VBMeta magic are now evidence from those verified outputs. This does **not** validate AVB signatures/descriptors or prove bootloader acceptance.

The user designated `no recavery/AP.tar` as out of scope. It was not used for any command or evidence in this update. All component extraction commands named only the main AP archive above; the separate archive is excluded from this report and hash manifest. A previous manual VBMeta text transfer had the wrong SHA and its derived output remains rejected; the current `AVB0` observation comes from a separately extracted AP member whose SHA matches the AP and whose complete LZ4 frame passed testing.

The Android command environment reports `TECNO LH7n` (live `getprop ro.product.model`) and a TECNO Android 14 fingerprint; it is not the SM-T225. No tablet-specific state is inferred from commands executed on that device.
