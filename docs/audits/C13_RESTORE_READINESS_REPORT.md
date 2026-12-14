# C13 — Restore Readiness Audit

Date: 2026-12-14
Base commit: `1475147937fbd005848111f3408545d3229a3092`
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4, CSC SKZ.
Scope: read-only assessment of what evidence would be required for a safe restore. No restore was performed.

## Purpose

Determine which required inputs for a safe restore are actually available, which are missing, and why the restore route is not established.

## Required restore inputs

| Input | Required for | Available? |
|---|---|---|
| AP (exact BEYE4) | full boot/recovery/DTBO/vbmeta/super images | C13 execution record reports a direct local size/SHA-256 measurement (5,915,494,525 B; `a235b591…eb2b8f`); raw stdout is not archived and the source path is unavailable in C13.1. Component hashes are historical records. |
| BL / CP / CSC / HOME_CSC | bootloader, vendor/product firmware packages | C13 execution record reports that files were present and their sizes/SHA-256 were directly measured locally; raw stdout is not archived and the source path is unavailable in C13.1. Samsung origin and package-level restore use remain unverified. |
| PIT | physical partition geometry | C13 record reports the primary binary extracted from the CSC archive and directly hashed: 7,932 B, SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`; full independent entry dump remains limited. |
| Model / CSC match | confirm the target tablet uses this firmware family | Supplied live record: SM-T225 / gta7litexx, CSC SKZ; fingerprint matches ext4 readback. The AP basename does not contain SKZ; parent-directory, CSC archive, and PIT labels are not proof of package-to-device mapping. |
| Download Mode availability | restore route entry | NOT ESTABLISHED (no session) |
| Tested restore/restore exercise | proof of a working path | NOT TESTED (none recorded) |

## Available stock recovery evidence (inventory only)

- Stock recovery image: 38,797,312 B, sha256 `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45`.
- AVB descriptor for `recovery`: image_size 29,616,656 B; salted hash MATCH over that prefix (internal consistency only).
- PIT recovery capacity recorded: 38,797,312 B (75,776 sectors).
- None of these prove that the partition can be entered or used after a boot failure, or that a restore procedure exists.

## Required checks not performed

- No Odin/Download-mode session, no restore attempt, no boot image creation, no partition writes.
- No live restore route on the exact device.

## Result

**PARTIAL (C13-reported local hash measurements and PIT inventory); BLOCKED (C13.1 independent hash reproduction and tested restore path); UNKNOWN (Samsung package authenticity).** The C13.1 environment could not reproduce those hashes: the source path is unavailable and C13 raw command output is not archived. No AP/BL/CP/CSC package restore test, Download Mode restore exercise, or live exact-device recovery acceptance was performed.

## Метод проверки
Сверка наличия AP, записи BL/CP/CSC, PIT данных и живых identity-значений; восстановление не выполнялось.

## Ограничения
Ни один restore-процедурный шаг не выполнялся. История C13 подтверждает запуск локального хеширования AP/BL/CP/CSC/HOME_CSC, а размеры/хеши сохранены как сообщённые измерения; исходный путь недоступен в C13.1, stdout не сохранены. Samsung authenticity UNKNOWN; tested restore readiness BLOCKED.

## Оставшиеся вопросы
Есть ли архивированные stdout-хеши C13 и независимый Samsung checksum/source; есть ли Download Mode сессия с проверенным штатным восстановлением?

## Verified facts

- Stock recovery image 38,797,312 B, sha256 `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45`; AVB recovery prefix (29,616,656 B) salted hash MATCH.
- C13 history confirms launching local hashing of AP/BL/CP/CSC/HOME_CSC; the recorded sizes and hashes are reported historical measurements. PIT extraction/hash is also reported by C13. Raw command output is not archived and the source path is unavailable in C13.1, so no independent reproduction occurred. These local hashes do not establish Samsung authenticity or restore success.
