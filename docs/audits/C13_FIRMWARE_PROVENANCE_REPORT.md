# C13 — Firmware Provenance Audit

Date: 2026-12-14
Base commit: `1475147937fbd005848111f3408545d3229a3092`
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4, CSC SKZ.
Scope: read-only. Only recorded data and existing files are used; no downloads, no new extraction commands against unknown sources.

## Purpose

Check AP basename vs real fingerprint; CSC identity; availability of official Samsung source; availability of BL/CP/CSC; PIT; version consistency; which hashes were actually re-checked vs merely carried over from previous reports.

## Sources

- C13 execution record: local firmware files were enumerated and AP, BL, CP, CSC, and HOME_CSC hashes were reported as directly measured; the CSC PIT stream was extracted and hashed. The raw command stdout was not saved as a repository artifact.
- AP container and member inventory: `docs/audits/C10_FINAL_REPORT.md`, `docs/audits/C10_BOOT_RECOVERY_BOUNDARY_REPORT.md`, `docs/audits/C13_SIGNERVER02_RESEARCH_REPORT.md`.
- AP basename: `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`.
- C12 live identity record: model SM-T225, device gta7lite, product gta7litexx, build T225XXSBEYE4, CSC SKZ, fingerprint `samsung/gta7litexx/gta7lite:14/UP1A.231005.007/T225XXSBEYE4:user/release-keys`.
- C11_CSC_CONSISTENCY.md (recorded BL/CP/CSC names, sizes, hashes).
- C11-T225-AVB-BOOTCHAIN-EVIDENCE-Matrix.md (PIT presence).

## Verified facts

AP container:
- Name: `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`.
- Size: 5,915,494,525 bytes; SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f` (direct local measurement reported during C13; C13.1 could not remeasure because the supplied device-storage path is unavailable in this shell; raw stdout is not retained in the repository).
- Internal TAR.MD5 footer consistency: previously recorded as PASS (footer digest `acc020a7f93f9e6f0d812e7a9b89bf39` equals tar-body MD5). It was not independently recomputed in C13.1; this is internal consistency, not authenticity.

AP basename vs live fingerprint:
- The AP basename contains `T225XXSBEYE4`, `MULTI_CERT`, and `OS14`; it does **not** contain `SKZ`.
- Live fingerprint `samsung/gta7litexx/gta7lite:14/UP1A.231005.007/T225XXSBEYE4:user/release-keys` contains `gta7lite`, `T225XXSBEYE4`, `UP1A.231005.007` — consistent with the AP basename at the naming level.
- C9-A ext4 readback recorded the same fingerprint string, so the live record and ext4 readback agree on the fingerprint string. The match is a naming-level consistency only: neither the AP file nor the ext4 data is an independent trusted Samsung source.

CSC identity:
- The supplied live-device record reports CSC `SKZ`. `SKZ` appears in the parent directory name `SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac`, not in the AP basename. The CSC archive filename contains `OXM` / `T225OXMBEYE4`, and the extracted PIT is named `GTA7LITE_EUR_OPEN.pit`. These distinct naming fields do not establish a verified mapping between the AP/CSC package and the live `SKZ` identity.

BL/CP/CSC:
- The C13 execution record reports that the source files were present in `/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/` and directly hashed locally. That path is unavailable in the C13.1 shell, so no fresh measurement was made here; raw command stdout was not preserved.
- BL 2,150,510 B, SHA-256 `540b93db4277de720ec0b5e8875f14b205ffe2fb4664c61885fab3a390814a29`.
- CP 30,341,228 B, SHA-256 `e8c586aa7e4fa0f3bfb586df0dbeb97e47ce2d34602bbb642938b95c5ac6776d`.
- CSC 212,060,262 B, SHA-256 `e3e34a64f0865c4b6227bdb216b64a09a49b4f652591f04a00b5b8f23e40fb93`.
- HOME_CSC 212,029,547 B, SHA-256 `79475e5c7f04d05f40c8908f82e46fd1f6f9df769a6f4e28fe35b9731d4a9ba0`.
- Exact CSC PIT stream 7,932 B, SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`.

The C13 record supports that local size/hash measurements were performed; those measurements establish byte identities only to the extent that the recorded values can be trusted. They do not authenticate the packages to Samsung, validate all package contents/version relationships, or establish a verified restore route.

PIT:
- Primary CSC archive now available. `GTA7LITE_EUR_OPEN.pit` was extracted as a read-only stream with `tar -xOf`; size 7,932 B and SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1` match previously recorded secondary geometry evidence.

Version consistency (where available):
- Kernel release recorded: `4.19.191-28847731-abT225XXSBEYE4` (stock banner, CI build, live device).
- Android release: 14 (fingerprint + ext4), `UP1A.231005.007.T225XXSBEYE4` (fingerprint and AP basename OS14 token agree at naming level).
- AVB vbmeta release string: `avbtool 1.2.0`; rollback index 0 in both vbmeta images.
- Live `ro.boot.avb_version=1.2`; compatible at the "1.2" level only (different objects: device property vs image release string).

## Hash evidence classification

- **A — C13 historical execution:** C13's execution history confirms that local hashing was launched for AP, BL, CP, CSC, and HOME_CSC. The sizes and SHA-256 values below are retained as measurements reported from that execution; the raw stdout is not archived in the repository.
- **B — C13.1 independent reproduction: BLOCKED.** The supplied `/storage/emulated/0/...` source directory is unavailable in this environment, and C13's raw stdout was not saved; none of those hashes was independently recomputed in C13.1.
- **C — Samsung authenticity: UNKNOWN.** Local SHA-256 measurements identify bytes only relative to the measured file; they do not prove that Samsung produced or authorized the file.
- **Historical values, not newly measured in C13/C13.1:** decoded boot/recovery/dtbo/vbmeta hashes, AVB salted-hash results, DTBO payload identity to CI overlay, and ext4 readback of five partitions.
- **Identity data:** live CSC `SKZ` is a supplied C12 device value. It is not encoded in the AP basename; the directory name and CSC archive/PIT names are separate labels and do not prove package-to-device compatibility.

## Result

**PARTIAL for historical local byte-identity measurements; BLOCKED for C13.1 independent reproduction; UNKNOWN for Samsung authenticity.** C13's execution history confirms that hashing was launched and reported values are retained, but raw stdout and accessible source files are unavailable to reproduce the measurements here. The live fingerprint's build string is consistent with the AP basename, but the AP basename does not identify CSC `SKZ`. AP↔CSC mapping and full package/version verification remain unproven; tested restore readiness is BLOCKED.

## Метод проверки
Сопоставление C13 execution record с сохранёнными отчётами и именами файлов; повторное хеширование в C13.1 невозможно, потому что исходная директория недоступна. Сведения о прямых измерениях отнесены к C13, а не выведены только из наличия старых хешей в отчётах.

## Ограничения
Сырые stdout команд C13 не включены в репозиторий; источник прошивки недоступен для повтора в C13.1. Samsung authenticity UNKNOWN: локальные хеши не устанавливают происхождение. Package-level restore and Download Mode not tested.

## Оставшиеся вопросы
Есть ли независимый доверенный Samsung checksum/source для AP/BL/CP/CSC; соответствует ли пакет live CSC SKZ; подтверждён ли package-level restore?
