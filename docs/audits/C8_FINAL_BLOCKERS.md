# C8 — final static compatibility blockers

Date: 2026-12-13
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 (`gta7lite`), user-identified T225XXSBEYE4 / SKZ / MT6765 / Android 14
Host: TECNO LH7n, Android 14
Scope: read-only analysis only. No device or firmware writes.

## Status summary

| Gate | Status | Basis |
|---|---|---|
| EXT4 / Android properties | **BLOCKED** | LP metadata and ext4 magic are known, but no ext4 reader was available in the Android shell; no property file was read. |
| DTBO trailer | **BLOCKED** | 4,211 bytes are outside the declared AOSP DT table; `cert1` / `cert2` strings do not identify or validate a signature. |
| SKZ / EUR OPEN | **BLOCKED** | AP entry equals CI EUR overlay, but no Samsung SKZ-to-overlay selection evidence was found. |
| Recovery readiness | **BLOCKED** | Stock AP components and hashes are inventoried; exact-device restore route and recovery exercise are absent. |
| Overall | **HOLD** | Static artifacts are not proof of Samsung bootloader acceptance or SM-T225 runtime compatibility. |

`READY FOR NEXT AUDIT` is **not assigned** as a positive compatibility or installation status. Further offline source research may continue, but the unresolved gates keep the release disposition on HOLD.

## C8-E evidence reconciliation

Each item below is tied to the listed file identities. Local `sha256sum` values and hashes recorded in the verified CI/AP audit manifest are provenance identifiers, not external authenticity claims.

| Item | Result, source and hash | Command / evidence | Confidence and remaining limit |
|---|---|---|---|
| Stock kernel | **PASS (identity/static)**. Main-AP `boot.img.lz4` SHA `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df`; decoded boot SHA `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`; extracted `kernel.gz` SHA `f31da5ca3c72b62b766f4896f0afcea5057c136501dd2544b57eb6b5cd1b973b`; raw Image SHA `a4be3803f1be533ad91e70be1be99a30c0f470bac2e0e6bc672e852ccb417eb5`. | `tar -xOf`, `lz4 -t/-d`, header-sized `dd`, `gzip -t`, `gzip -dc`, ARM64 magic/release inspection; details in `BOOT_IMAGE_REPORT.md`. | High confidence for extracted bytes from this AP; no kernel boot or device runtime. |
| CI `Image.gz` | **PASS (artifact identity), WARNING (different binary)**. Run `49133980306`, commit `fcc51e7828e6189e396987470b5054a21d1ff199`; `Image.gz` SHA `23b46ba318c6f96c4a394223492ab1267e8a4d5f9dd950ed5d28655dfb5133dc`; raw Image SHA `9b1bc8f748afbda863505f01e27c9eaf6bc2e489c048198e006a5f5f6813fdc1`. | Artifact `sha256sum`, `gzip -t/-dc`, Image magic and release inspection, documented in `KERNEL_COMPARISON.md`. | ARM64 and release match stock, hashes/sizes differ. Build success is not boot compatibility. |
| KernelSU Next hooks | **PASS (static CI scope only)**. CI artifact validation report `c106-manual-hook-validation.txt` SHA `0f38d3e7e5449ed21687df67166893199284afaaca4b95d35b36da49affae78f`; pinned KernelSU Next commit `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`. | Artifact checks recorded for C106 manual-hook validation (native/compat stat, return handlers and selected hooks); see `SHA256SUMS.txt` and CI run manifest. | Static integration/compile evidence only. No syscall runtime, policy or manager behavior on T225. |
| Stock kernel config | **PASS (normalized parity baseline)**. Embedded stock config SHA `f5bd65e8a5afd0aafefcd66923f13ab752c4b531e8a34ad3e57017f735adf984`; CI stock-baseline config SHA `f3c1abb890b372979932b3f629e821790f4d7b01438792115107bea9fd70252c`; CI KSU config SHA `635706796289b723ce5ad748a5024e07ca0078081ba05ca8723cf67399f45009`. | `gzip -t` for embedded config; normalized `CONFIG_*` extraction/sort and `diff -u` in `KERNEL_COMPARISON.md`. | Six KSU setting differences, zero normalized non-KSU differences recorded. No runtime proof. |
| `Module.symvers` | **PASS (byte identity to stock baseline)**. `Module.symvers` SHA `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b` (699,151 bytes); stock-baseline counterpart same SHA. | `sha256sum` and `cmp`; 12,601 exports and zero shared CRC mismatches are recorded in the build audit. | Strong static ABI evidence; does not prove exact module set in active firmware or successful module loads. |
| Super / logical partitions | **PASS (metadata and ext4 signatures), BLOCKED (properties)**. AP `super.img.lz4` SHA `4c18da01183e0ce737d3cff103d8f622ae9baf5e74624f41b6430a2364c10f38`; decoded sparse super SHA `67e60c1bf2ed54cadf58593e6e4bf3d8048b091268ad5013c5605da6e9870c4c`; LP table SHA `e6affc64da21821815d4e4811a25f22d3c1777b74e112efecf3c382ffceaeb6d`. | AP member `tar -xOf ... \| sha256sum`; prior `lz4 -t/-d`, sparse header/CRC converter, LP metadata parsing and ext4 `53 ef` probes; C12 `avbtool verify_image` reports 5/5 logical hashtrees pass against matching images. | Exact static structure evidence; properties were not read. Sparse `DONT_CARE` and C12 prism/optics uncertainty remain. |
| Stock base FDT | **PASS (hash/compatible)**. AP-extracted base FDT 407,313 bytes, SHA `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`; root includes `mediatek,MT6765`. | Header-aware extraction from embedded Android DT table, `sha256sum`, FDT magic/string inspection; C8/C9 byte comparison. | High confidence for this AP base FDT; not evidence of bootloader overlay selection. |
| Stock DTBO / CI overlay | **PASS (payload identity), BLOCKED (selection)**. DTBO member SHA `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8`; decoded DTBO SHA `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`; entry and CI overlay SHA `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`. | Main-AP member `sha256sum`, previous full LZ4 validation and Android DT table parse; C8 records offline `fdtoverlay` exit 0 and 45/45 external fixup names. | Byte identity and offline structural application confirmed. SKZ/EUR mapping and vendor trailer validation remain blocked. |
| AVB evidence | **PASS (reported local checks), BLOCKED (trust/modified boot)**. `vbmeta.img` SHA `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852`; `vbmeta_system.img` SHA `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b`; same sparse-super hash above. | C12 uses official `avbtool 1.4.0`: embedded-key root/system signatures and five logical partition hashtrees pass. | No independent Samsung trust anchor; prism/optics original trees inconclusive due to DONT_CARE; modified boot acceptance unknown. |
| Recovery components | **PASS (AP member provenance), BLOCKED (restoration)**. Five AP compressed-member hashes and output hashes are tabulated in `C8_RECOVERY_REPORT.md`; loose recovery differs from AP recovery output (6,325,789 / `2cced05a...` vs 38,797,312 / `bffdd1b2...`). | `tar -xOf "$AP" <member> \| sha256sum`; prior `lz4 -t/-d`; C93 recovery-path gate. | Static originals are not a tested recovery route; no SM-T225 recovery or restore operation was performed. |

## Remaining blockers

1. Read-only ext4 access to the four requested property files and independent property/partition identity confirmation.
2. Device-specific structure and cryptographic validation of the 4,211-byte DTBO tail.
3. An authoritative Samsung source or exact bootloader evidence establishing whether SKZ BEYE4 selects/accepts this EUR OPEN-labelled overlay.
4. An independently authenticated AVB trust chain and a legitimate modified-image acceptance path; no verification bypass is considered.
5. A verified exact-device recovery/restore route and later physical runtime evidence under separately authorized procedures.

## Safety and disposition

The AP member is internally consistent and its hashes were rechecked; this does not authenticate Samsung provenance. `no recavery/AP.tar` was not used. `AVB-HEX-DUMP.txt` was excluded and not read. No original files, kernel sources, defconfig or partitions were changed. No `boot.img`, Odin archive, installer, or other installation package was created. No flashing or build was performed.

**Final decision: EXT4 BLOCKED; DTBO TRAILER BLOCKED; SKZ/EUR BLOCKED; RECOVERY BLOCKED; OVERALL HOLD.** Continue only with non-destructive evidence collection. This is not authorization to package or install.
