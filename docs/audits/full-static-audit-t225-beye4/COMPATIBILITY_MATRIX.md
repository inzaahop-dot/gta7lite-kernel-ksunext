# Compatibility matrix — SM-T225 BEYE4 / KernelSU Next (C12-F update of the C10 matrix)

Statuses use only: PASS, PARTIAL, BLOCKED, UNKNOWN, NOT TESTED.
Overall status uses only: HOLD, BLOCKED, READY FOR NEXT AUDIT.

| # | Area | Status | Interpretation |
|---|---|---|---|
| 1 | AP identity | PASS | Main AP basename includes `T225XXSBEYE4`; size 5,915,494,525 bytes; SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`; internal TAR.MD5 footer equals tar-body MD5 `acc020a7f93f9e6f0d812e7a9b89bf39`. |
| 2 | AP authenticity | BLOCKED | No trusted Samsung checksum/signature source was compared. |
| 3 | Android identity | PASS | Ext4 readback: SM-T225 / gta7lite, Android 14, `UP1A.231005.007.T225XXSBEYE4`, patch 2025-05-01, vendor API 31, `ro.board.platform=mt6765`. C12-F: supplied live fingerprint `samsung/gta7litexx/gta7lite:14/UP1A.231005.007/T225XXSBEYE4:user/release-keys` matches the ext4 fingerprint exactly; live Android 14 / API 34 is system-side, vendor API 31 (separate property) is not contradicted and the live vendor API value was not supplied (UNKNOWN). |
| 4 | CSC identity | PASS | C12-F: the supplied live diagnostic record reports CSC SKZ, matching the SKZ token in the AP basename (identity match upgraded from C10/C11 naming-only PARTIAL). This is identity only: BL/CP/CSC package files remain not re-verified (recorded sizes/hashes only); package provenance stays BLOCKED (row 2). |
| 5 | LP metadata | PASS | LP metadata v10, 2 metadata copies, five readonly linear partitions (system, odm, product, system_ext, vendor); groups `default`, `main`. |
| 6 | Slot layout | PARTIAL | No `_a`/`_b` names, dedicated recovery partition, no virtual A/B properties; status A-only is a static inference only. C12-F: supplied live partition names are likewise unsuffixed with a dedicated `recovery` partition and dm-mounted logical partitions, supporting the inference; no live slot property was supplied and the live list is not stated exhaustive, so PARTIAL is retained. |
| 7 | DTBO payload identity | PASS | AP sole DTBO entry (37,357 bytes, SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`) is byte-identical to CI `mt8768t_gta7lite_eur_open_00.dtb`. |
| 8 | DTBO trailer signature | BLOCKED | Trailer mapped (SignerVer02, cert1, cert2, 4,211 bytes) but no public spec; all RSA candidate checks failed. |
| 9 | DTBO selection | BLOCKED | Entry `id`/`rev`/`custom[]` all zero; no authoritative Samsung selection rule found. |
| 10 | Kernel config | PASS | Device stock config vs CI config differs by exactly the six `CONFIG_KSU*` options; zero non-KSU changes. |
| 11 | Kernel build reproducibility | PASS | Recorded CI runs (#346/#349) show identical vmlinux, Image.gz, DTBO and Module.symvers hashes; C10 did not re-run CI. |
| 12 | Kernel ABI | PASS | Static only: all 10 AP vendor `.ko` files (983 `__versions` entries, 0 CRC mismatches, `module_layout=0xa6405d15`). Runtime load NOT TESTED; C12-F live `/proc/modules` and `/sys/module` are Permission denied (no root), so loaded modules cannot be inspected (BLOCKED observability, not an incompatibility finding). |
| 13 | AVB internal consistency | PASS | vbmeta/vbmeta_system header hashes MATCH, RSA-4096 signatures Verified OK with embedded key; boot/recovery salted hashes MATCH; five dm-verity roots MATCH. |
| 14 | AVB OEM trust anchor | BLOCKED | Only the embedded key is available; no Samsung OEM certificate/chain. C12-F adds a reported live verified-boot record (`ro.boot.verifiedbootstate=orange`, `ro.boot.flash.locked=0`, `ro.boot.avb_version=1.2`): values PASS as reported, unlocked interpretation only PARTIAL (standard nomenclature, Samsung policy UNKNOWN). This does not establish the OEM trust anchor or modified-image acceptance. |
| 15 | Boot image boundaries | PASS | Full region map (header, kernel, ramdisk, dtb-section, 528-byte SignerVer02 trailer, AVB image_size, vbmeta, footer). |
| 16 | Recovery image boundaries | PASS | Full region map including recovery_dtbo (37,421 B) and dtb-section (407,377 B). C11 correction: full decoded recovery is 38,797,312 B while the AVB descriptor image_size is 29,616,656 B; the trailing 9,180,656 B (1,520 B zero gap + 2,112 B in-image vbmeta + 64 B footer + zeros) lies outside AVB hash coverage. |
| 17 | Recovery provenance | PARTIAL | Stock recovery present in AP and AVB-covered (prefix) with same kernel as boot; BL/CP/CSC not verified. C12-F: a dedicated live `recovery` partition (mmcblk0p39) is reported — existence/purpose PASS, live contents UNKNOWN (no size/hash obtainable). |
| 18 | Restore readiness | BLOCKED | No restore exercised on SM-T225; no Odin/Download-mode session. |
| 19 | Modified boot acceptance | BLOCKED | No signed custom boot candidate; no Samsung acceptance evidence. |
| 20 | Runtime | NOT TESTED | No boot or runtime test of the KernelSU Next build on target. C12-F supplied record reports boot completed = 1 for the currently running system (stock identity values); that does not test the custom kernel, and loaded-image contents remain UNKNOWN. |
| 21 | KernelSU manager operation | NOT TESTED | No manager connection or policy operation test. |
| 22 | Module runtime loading | NOT TESTED | No module load test. |

| 23 | Live device identity (C12-F) | PASS | Supplied live model/device/product/build/fingerprint match C9/C10 ext4 readback exactly; kernel release `4.19.191-28847731-abT225XXSBEYE4`, aarch64 and mt6765 match stock banner/config values (string/value level only). Snapshot was supplied for C12-F, not re-measured on the shell host (tablet is not this device). |
| 24 | Live partition names vs AP/LP/AVB (C12-F) | PARTIAL | Listed live partitions match AP members / AVB descriptors / LP logical names by purpose: boot p38, recovery p39, dtbo p13, vbmeta p14, vbmeta_system p40, super p45, userdata p51; dm-mounted odm/product/system_ext/vendor match LP names (live mounted `system` UNKNOWN, not explicitly listed). `vbmeta_vendor` p41 present live but purpose/content/chain UNKNOWN (no AP member, no such descriptor in analysed vbmeta images). |
| 25 | Live partition contents vs AP (C12-F) | UNKNOWN | No live partition size or hash is available (`/sys/class/block/*/size` Permission denied); presence of a partition does not prove AP-identical contents for any partition. |
| 26 | PIT geometry cross-check (C12-F) | PARTIAL | Secondary repo reports record PIT IDs/capacities aligning with live nodes for boot38/recovery39/vbmeta14/vbmeta_system40/vbmeta_vendor41 and super size matching LP; primary PIT geometry report is absent on this branch and earlier parser-scope reports state the real PIT was not parsed there, so re-verification from primary evidence is unavailable. Live sizes UNKNOWN; dtbo/userdata PIT correspondence UNKNOWN. |
| 27 | Live kernel config / loaded modules (C12-F) | BLOCKED | `/proc/config.gz` unavailable and `/proc/modules` Permission denied without root (no bypass attempted). Config parity PASS rests on the AP-embedded stock config vs CI (static); live config and loaded-module state are not directly verified. Absence of root is not an incompatibility finding. |
| 28 | Verified-boot live state (C12-F) | PARTIAL | Reported values PASS (`orange`, `flash.locked=0`, `avb_version=1.2`, boot completed=1). Unlocked-bootloader interpretation PARTIAL (standard Android nomenclature; Samsung-specific policy and property source UNKNOWN — `/proc/cmdline` denied). Modified-image acceptance remains BLOCKED (row 19). |

**Overall status: HOLD.**
`READY TO FLASH` is not assigned.
