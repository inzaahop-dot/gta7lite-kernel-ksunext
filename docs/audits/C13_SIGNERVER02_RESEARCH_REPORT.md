# C13 — SignerVer02 / DTBO Research Report

Date: 2026-12-14
Base commit: `1475147937fbd005848111f3408545d3229a3092`
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4.
Scope: read-only; continuation of C10/C11 DTBO trailer research.

## Purpose

Re-check the previously mapped DTBO trailer bytes, hashes, metadata fields and signature-verification attempts; determine whether public SignerVer02 format documentation exists; check DTBO against CSC SKZ identity. Record what is verified, what is interpretation, and what remains unknown. Do not treat a failed RSA candidate test as proof of file damage.

## Sources

- `docs/audits/C10_DTBO_TRAILER_REPORT.md` (trailer structure, cert data, RSA attempts).
- `docs/audits/C11_SIGNERVER02_RESEARCH.md` (C11 repeat of the structural map).
- `docs/audits/C13_FIRMWARE_PROVENANCE_REPORT.md` (DTBO size/sha).
- Public Samsung/MTK `SignerVer02` specification: **not determined**. Web search was unavailable in this environment (a prior C11 attempt also failed), so no conclusion is made about whether a public specification exists.
- Open-source implementation evidence: Magisk's boot parser recognizes `SignerVer02`; avbroot explicitly preserves Samsung SignerVer02 data in logical-partition handling. These sources confirm binary magic handling but do not provide an authoritative Samsung signature/selection specification or trust key.
- Open-source implementation evidence was available: Magisk recognizes `SignerVer02` and preserves Samsung's `SEANDROIDENFORCE` + SignerVer02 tail while parsing boot images; this confirms magic handling, not an authoritative signing specification or Samsung trust key. avbroot also preserves Samsung SignerVer02 bytes while repairing logical-partition metadata.

## Recorded structural observations (from earlier audit evidence; not independently reproduced in C13.1)

- DTBO decoded size: 41,632 bytes; SHA-256 `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`.
- DT table: magic `0xd7b7ab1e`, `total_size = 37,421`, `header_size = 32`, `entry_size = 32`, `entry_count = 1`, `entries_offset = 32`, `page_size = 2,048`, version 0.
- One entry: offset 64, size 37,357, SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` — byte-identical to repository CI overlay `mt8768t_gta7lite_eur_open_00.dtb` (37,357 B). Payload identity confirmed.
- Trailer: 4,211 bytes at offset 37,421 (41,632 - 37,421 = 4,211). Trailer SHA-256 `e8a71fa3f22eda0defcc70693a3f940a3183b71c544d67a62eb5275f5a27c5bf`.
- Trailer layout: cert1 container 515 B (0x000), cert1 DER 1,709 B (0x203), cert2 container 515 B (0x8b0), cert2 DER 957 B (0xab3), SignerVer02 metadata block 256 B (0xe73), signature block 256 B (0xf73). Total 4,211 bytes: 4,208 bytes of listed blocks plus 3 zero padding bytes at offsets 0xe70..0xe73 separating the cert section from the SignerVer02 block.
- cert1 DER SHA-256 `d2b7615e4863d6072b53a16162f92e41c3cc37c94867acb9d173b25ab4cbbb3c`; cert2 DER SHA-256 `317f3f7e25d1061bbbf8f76a6d4c427e9eb9b1f0e1e8444c8798261e4e4d3d08`.
- SignerVer02 metadata fields (observed): name `SignerVer02`; serial tag `96147655R`; component `T225XXSBEYE4`; date `20250513164600`; key id `SM-T225_EUR_XX_MKEY0`; slot tag `SRPTL16A011` (×2); component name `usr\0frp\0mrk\0dtbo.img\0`.
- Certs: both X.509 v3, `sha256WithRSAEncryption`, serial `8DCC21F6BCC0525C`, validity 2015-06-04 to 2035-06-04, subject/issuer `C=AU, ST=Some-State, O=Mediatek`, custom MediaTek OIDs `2.16.886.2454.*`.
- Signature blocks: opaque 256 B each. Certificates contain public keys, but no independently trusted Samsung key, authoritative format, or verified signed-message construction is established. Earlier RSA-2048 candidate checks using cert1/cert2 keys, SHA-256/SHA-1, and PKCS#1 v1.5 over selected plausible message ranges failed. Those unsuccessful candidates neither prove the signature invalid under the actual scheme nor show that the file is damaged.
- No AVB hash descriptor exists for the DTBO (DTBO has no AVB coverage).
- Boot/recovery images carry an analogous 528-byte trailer (16-byte `SEANDROIDENFORCE` magic + 256-byte SignerVer02 metadata + 256-byte signature); their signatures also unvalidated (no external key).
- Entry `id`, `rev`, `custom[]` are all zero. No authoritative Samsung SKZ/EUR selection rule is established, so DTBO↔CSC SKZ selection is **not proven**. The AP basename contains `T225XXSBEYE4` but not `SKZ`; the supplied live record reports CSC `SKZ`; the parent directory includes `SKZ`; and DTBO metadata contains `T225XXSBEYE4` plus key id `SM-T225_EUR_XX_MKEY0`. These are distinct observations, not proof of a selection mechanism.

## Separated facts vs interpretations

- Confirmed (binary data): all sizes, offsets, hashes, metadata strings, cert properties.
- Hypothesis only: that cert1/cert2 belong to the Samsung signing chain (their subject/issuer and key id string are suggestive but no Samsung trust anchor is established).
- A failed RSA candidate check is not evidence that the file is damaged or corrupt.
- Public format documentation: availability remains unknown because the relevant search was unavailable.

## Result

**PARTIAL (historically recorded DTBO payload identity to CI overlay and trailer structural map; not independently reproduced in C13.1. Signature, selection, DTBO↔CSC-SKZ linkage BLOCKED; public documentation status UNKNOWN because search was unavailable).**

## Метод проверки
Сопоставление ранее записанных значений (размеры, смещения, SHA-256, метаданные SignerVer02, DER-сертификаты) с предыдущими отчётами; исходные байты недоступны для независимого повторения в C13.1. Повтор RSA-кандидатских проверок не выполнялся; ранее сообщённые неудачи не доказывают повреждение. Поиск публичной спецификации не был завершён.

## Ограничения
Исходные байты и сырые результаты прошлых RSA-проверок не переизмерялись в C13.1. Ранее сообщённые неудачные RSA-кандидаты, без подтверждённых формата и схемы signed-message, не доказывают повреждение или невалидность подписи. Интерпретация cert1/cert2 как Samsung-цепочки и соответствие DTBO реальному CSC SKZ не подтверждены.

## Оставшиеся вопросы
Есть ли публичная спецификация SignerVer02 или официальный валидатор? Есть ли правило выбора DTBO (SKZ/EUR)?
