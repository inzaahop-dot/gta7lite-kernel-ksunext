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
| AP (exact BEYE4) | full boot/recovery/DTBO/vbmeta/super images | Recorded (AP container size 5,915,494,525 B, sha256 `a235b591…eb2b8f`; component hashes recorded) |
| BL / CP / CSC / HOME_CSC | bootloader, vendor/product firmware packages | Files now present in the supplied firmware folder; sizes/SHA-256 measured locally; Samsung origin and package-level restore use remain unverified |
| PIT | physical partition geometry | Primary binary found in the CSC archive: 7,932 B, SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`; full independent entry dump remains limited |
| Model / CSC match | confirm the target tablet uses this firmware family | Live record: SM-T225 / gta7litexx, CSC SKZ; fingerprint matches ext4 readback; local CSC package and PIT are now present; package-level restore matching and Samsung origin remain unverified |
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

**PARTIAL (AP/BL/CP/CSC/PIT local inventory and PIT hash); BLOCKED (Samsung package provenance, AP/BL/CP/CSC package restore test, Download Mode restore exercise, live exact-device recovery acceptance).**

## Метод проверки
Сверка наличия AP, записи BL/CP/CSC, PIT данных и живых identity-значений; восстановление не выполнялось.

## Ограничения
Ни один restore-процедурный шаг не выполнялся; BL/CP/CSC/PIT доступны как локальные файлы/архивы для анализа, но Samsung provenance и restore acceptance остаются неустановленными.

## Оставшиеся вопросы
Доступны ли BL/CP/CSC файлы и PIT-bинар, есть ли Download Mode сессия с выполненным restore?

## Verified facts

- Stock recovery image 38,797,312 B, sha256 `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45`; AVB recovery prefix (29,616,656 B) salted hash MATCH.
- AP/BL/CP/CSC/PIT are present in the supplied firmware folder; SHA-256 values were re-measured locally for AP and BL/CP/CSC, and PIT was hash-measured from the CSC archive stream. These hashes do not establish Samsung package provenance or restore success.
