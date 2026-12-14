# Compatibility matrix — SM-T225 BEYE4 / KernelSU Next (C10)

Statuses use only: PASS, PARTIAL, BLOCKED, UNKNOWN, NOT TESTED.
Overall status uses only: HOLD, BLOCKED, READY FOR NEXT AUDIT.

| # | Area | Status | Interpretation |
|---|---|---|---|
| 1 | AP identity | PASS | Main AP basename includes `T225XXSBEYE4`; size 5,915,494,525 bytes; SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`; internal TAR.MD5 footer equals tar-body MD5 `acc020a7f93f9e6f0d812e7a9b89bf39`. |
| 2 | AP authenticity | BLOCKED | No trusted Samsung checksum/signature source was compared. |
| 3 | Android identity | PASS | Ext4 readback: SM-T225 / gta7lite, Android 14, `UP1A.231005.007.T225XXSBEYE4`, patch 2025-05-01, vendor API 31, `ro.board.platform=mt6765`. |
| 4 | CSC identity | PARTIAL | AP naming indicates SKZ; BL/CP/CSC packages are not re-verified in C10 (recorded sizes/hashes only). |
| 5 | LP metadata | PASS | LP metadata v10, 2 metadata copies, five readonly linear partitions (system, odm, product, system_ext, vendor); groups `default`, `main`. |
| 6 | Slot layout | PARTIAL | No `_a`/`_b` names, dedicated recovery partition, no virtual A/B properties; status A-only is a static inference only. |
| 7 | DTBO payload identity | PASS | AP sole DTBO entry (37,357 bytes, SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`) is byte-identical to CI `mt8768t_gta7lite_eur_open_00.dtb`. |
| 8 | DTBO trailer signature | BLOCKED | Trailer mapped (SignerVer02, cert1, cert2, 4,211 bytes) but no public spec; all RSA candidate checks failed. |
| 9 | DTBO selection | BLOCKED | Entry `id`/`rev`/`custom[]` all zero; no authoritative Samsung selection rule found. |
| 10 | Kernel config | PASS | Device stock config vs CI config differs by exactly the six `CONFIG_KSU*` options; zero non-KSU changes. |
| 11 | Kernel build reproducibility | PASS | Recorded CI runs (#346/#349) show identical vmlinux, Image.gz, DTBO and Module.symvers hashes; C10 did not re-run CI. |
| 12 | Kernel ABI | PASS | All 10 AP vendor `.ko` files (983 `__versions` entries, 0 CRC mismatches, `module_layout=0xa6405d15`); runtime load NOT TESTED. |
| 13 | AVB internal consistency | PASS | vbmeta/vbmeta_system header hashes MATCH, RSA-4096 signatures Verified OK with embedded key; boot/recovery salted hashes MATCH; five dm-verity roots MATCH. |
| 14 | AVB OEM trust anchor | BLOCKED | Only the embedded key is available; no Samsung OEM certificate/chain or device verified-boot record. |
| 15 | Boot image boundaries | PASS | Full region map (header, kernel, ramdisk, dtb-section, 528-byte SignerVer02 trailer, AVB image_size, vbmeta, footer). |
| 16 | Recovery image boundaries | PASS | Full region map including recovery_dtbo (37,421 B) and dtb-section (407,377 B). C11 correction: full decoded recovery is 38,797,312 B while the AVB descriptor image_size is 29,616,656 B; the trailing 9,180,656 B (1,520 B zero gap + 2,112 B in-image vbmeta + 64 B footer + zeros) lies outside AVB hash coverage. |
| 17 | Recovery provenance | PARTIAL | Stock recovery present and AVB-covered with same kernel as boot; BL/CP/CSC not verified in C10. |
| 18 | Restore readiness | BLOCKED | No restore exercised on SM-T225; no Odin/Download-mode session. |
| 19 | Modified boot acceptance | BLOCKED | No signed custom boot candidate; no Samsung acceptance evidence. |
| 20 | Runtime | NOT TESTED | No boot or runtime on target (host is TECNO LH7n). |
| 21 | KernelSU manager operation | NOT TESTED | No manager connection or policy operation test. |
| 22 | Module runtime loading | NOT TESTED | No module load test. |

**Overall status: HOLD.**
`READY TO FLASH` is not assigned.
