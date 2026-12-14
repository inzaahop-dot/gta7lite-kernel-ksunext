# C13 — Firmware Provenance Audit

Date: 2026-12-14
Base commit: `1475147937fbd005848111f3408545d3229a3092`
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4, CSC SKZ.
Scope: read-only. Only recorded data and existing files are used; no downloads, no new extraction commands against unknown sources.

## Purpose

Check AP basename vs real fingerprint; CSC identity; availability of official Samsung source; availability of BL/CP/CSC; PIT; version consistency; which hashes were actually re-checked vs merely carried over from previous reports.

## Sources

- AP container SHA-256 and member inventory: `docs/audits/C10_FINAL_REPORT.md`, `docs/audits/C10_BOOT_RECOVERY_BOUNDARY_REPORT.md`, `docs/audits/C13_SIGNERVER02_RESEARCH_REPORT.md`.
- AP basename: `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`.
- C12 live identity record: model SM-T225, device gta7lite, product gta7litexx, build T225XXSBEYE4, CSC SKZ, fingerprint `samsung/gta7litexx/gta7lite:14/UP1A.231005.007/T225XXSBEYE4:user/release-keys`.
- C11_CSC_CONSISTENCY.md (recorded BL/CP/CSC names, sizes, hashes).
- C11-T225-AVB-BOOTCHAIN-EVIDENCE-Matrix.md (PIT presence).

## Verified facts

AP container:
- Name: `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`.
- Size: 5,915,494,525 bytes; SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f` (re-measured from the source file).
- Internal TAR.MD5 footer consistency: PASS (footer digest `acc020a7f93f9e6f0d812e7a9b89bf39` equals tar-body MD5). This is internal consistency, not authenticity.

AP basename vs live fingerprint:
- AP basename contains `T225XXSBEYE4`, `SKZ` (in `MULTI_CERT` tokens) and `OS14`.
- Live fingerprint `samsung/gta7litexx/gta7lite:14/UP1A.231005.007/T225XXSBEYE4:user/release-keys` contains `gta7lite`, `T225XXSBEYE4`, `UP1A.231005.007` — consistent with the AP basename at the naming level.
- C9-A ext4 readback recorded the same fingerprint string, so the live record and ext4 readback agree on the fingerprint string. The match is a naming-level consistency only: neither the AP file nor the ext4 data is an independent trusted Samsung source.

CSC identity:
- Live record reports CSC SKZ; AP basename contains SKZ; recorded CSC file name contains `OXM`/`T225OXMBEYE4` tokens. These are naming-level agreements only.

BL/CP/CSC:
- The source files are present in `/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/`.
- BL 2,150,510 B, SHA-256 `540b93db4277de720ec0b5e8875f14b205ffe2fb4664c61885fab3a390814a29`.
- CP 30,341,228 B, SHA-256 `e8c586aa7e4fa0f3bfb586df0dbeb97e47ce2d34602bbb642938b95c5ac6776d`.
- CSC 212,060,262 B, SHA-256 `e3e34a64f0865c4b6227bdb216b64a09a49b4f652591f04a00b5b8f23e40fb93`.
- HOME_CSC 212,029,547 B, SHA-256 `79475e5c7f04d05f40c8908f82e46fd1f6f9df769a6f4e28fe35b9731d4a9ba0`.
- Exact CSC PIT stream 7,932 B, SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`.

The presence and hashes of these package files are direct local evidence. This does not authenticate the packages to Samsung or establish a verified restore route.

PIT:
- Primary CSC archive now available. `GTA7LITE_EUR_OPEN.pit` was extracted as a read-only stream with `tar -xOf`; size 7,932 B and SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1` match previously recorded secondary geometry evidence.

Version consistency (where available):
- Kernel release recorded: `4.19.191-28847731-abT225XXSBEYE4` (stock banner, CI build, live device).
- Android release: 14 (fingerprint + ext4), `UP1A.231005.007.T225XXSBEYE4` (fingerprint and AP basename OS14 token agree at naming level).
- AVB vbmeta release string: `avbtool 1.2.0`; rollback index 0 in both vbmeta images.
- Live `ro.boot.avb_version=1.2`; compatible at the "1.2" level only (different objects: device property vs image release string).

## What was actually verified in this audit

- Re-checked: AP container size/SHA-256 directly with Android `sha256sum`; BL/CP/CSC container sizes and SHA-256 directly with the same method; PIT SHA-256 by `tar -xOf | sha256sum`.
- Re-used from previous phases (not re-verified here): decoded boot/recovery/dtbo/vbmeta hashes, AVB salted-hash MATCH, DTBO payload identity to CI overlay, ext4 readback of five partitions.
- Newly available this audit: live fingerprint vs ext4 fingerprint (exact string match of recorded values), live CSC SKZ vs AP basename SKZ token (naming-level match).

## Result

**PARTIAL (naming/identity-level consistency PASS for AP↔fingerprint↔CSC; direct local AP/BL/CP/CSC/PIT files and hashes now available; external Samsung authenticity and package-level restore verification remain BLOCKED).** The AP and packages must not be called authentic Samsung packages solely from filenames or a mirror's `_FirmwareInfo` text.

## Метод проверки
Сверка имени AP с живым fingerprint и SKZ-токенами; AP/BL/CP/CSC/PIT повторно хешированы по локальному набору прошивки. PIT извлечён из CSC потоком; это не доказательство официального происхождения или restore-ready пакета.

## Ограничения
Внешний Samsung origin не установлен даже при совпадении хешей и имён. Package-level restore and Download Mode not tested.

## Оставшиеся вопросы
Есть ли независимый доверенный Samsung checksum/source для AP/BL/CP/CSC, и подтверждён ли package-level restore?
