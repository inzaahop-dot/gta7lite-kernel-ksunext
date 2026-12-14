# C13 — PIT / Partition Layout Audit

Date: 2026-12-14
Base commit: `1475147937fbd005848111f3408545d3229a3092`
Target: SM-T225 / gta7lite.
Scope: read-only analysis of the PIT binary found inside the supplied CSC archive. No partition or flash operation was performed.

## Purpose

Determine what PIT data is actually available, whether the PIT file can be re-verified on this branch, and how recorded PIT geometry relates to the AP members, the LP metadata and the C12 live partition list. Separate physical partitions from logical `super` partitions; do not infer A/B slots from absence of suffix evidence.

## Available PIT data

| Item | Recorded value | Source | Re-verified on this branch? |
|---|---|---|---|
| PIT file name | `GTA7LITE_EUR_OPEN.pit` | member of the supplied CSC archive | YES (stream extracted with `tar -xOf`) |
| PIT size | 7,932 bytes | direct `wc -c` on the extracted stream | YES |
| Reported PIT entry count | 56 entries reported by prior header/parser records | recorded evidence; no complete independent entry-table parse was performed or saved in C13 | PARTIAL |
| PIT SHA-256 | `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1` | direct `sha256sum` of extracted stream | YES |
| Primary geometry report file | `T225_REAL_PIT_GEOMETRY_2026-12-03.md` referenced by secondary reports | historical report, not present in current Git worktree | MISSING as a file |

The PIT was found in:
`/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5`
and extracted only as a byte stream for hashing and string inspection. It was not written to a partition or decoded with Odin/PIT firmware operations.

## Recorded PIT entries (secondary records)

| Partition | PIT ID | Recorded geometry | Cross-check vs other evidence |
|---|---:|---|---|
| `vbmeta` | 14 | 128 sectors; capacity 65,536 B | Matches live node `/dev/block/mmcblk0p14`; AP `vbmeta.img` is 7,424 B (smaller than 65,536 B capacity; the physical partition capacity is not the image size) |
| `boot` | 38 | 65,536 sectors; capacity 33,554,432 B | Matches decoded `boot.img` length 33,554,432 B |
| `recovery` | 39 | 75,776 sectors; capacity 38,797,312 B | Matches decoded `recovery.img` length 38,797,312 B |
| `vbmeta_system` | 40 | 128 sectors; capacity 65,536 B | Matches live node `/dev/block/mmcblk0p40`; AP `vbmeta_system.img` is 3,648 B |
| `vbmeta_vendor` | 41 | 128 sectors; capacity 65,536 B | Matches live node `/dev/block/mmcblk0p41`; no `vbmeta_vendor.img` in the AP member list |
| `super` | — | capacity 6,094,323,712 B | Matches LP `super` block-device size (6,094,323,712 B) in C10_SLOT_LAYOUT_REPORT.md |

Recorded only, no PIT ID/capacity values:
- `dtbo` (live node `/dev/block/mmcblk0p13`)
- `userdata` (live node `/dev/block/mmcblk0p51`)
- Logical partitions from LP metadata: `system` (7,013,928 sectors), `odm` (8,496), `product` (2,692,352), `system_ext` (535,952), `vendor` (1,243,704) — all unsuffixed, readonly, linear; they are logical partitions inside `super`, not PIT entries.

## Physical vs logical partitions

- Physical (PIT-recorded): `vbmeta`, `boot`, `recovery`, `vbmeta_system`, `vbmeta_vendor`, `super` (recorded), plus `dtbo`, `userdata` live nodes with no recorded PIT ID/capacity.
- Logical (LP metadata): `system`, `odm`, `product`, `system_ext`, `vendor` (five readonly linear partitions, groups `default`, `main`; metadata v10; 2 metadata copies).
- The same partition name may exist as both a physical PIT entry and a logical LP partition concept only for `super`-related cases; the reports do not establish an exact name/ID mapping for every physical partition.

## A/B slots

- No `_a`/`_b` partition or descriptor names exist in the LP metadata, boot header, VBMeta descriptors, or the recorded PIT IDs.
- The LP metadata declares 2 metadata slot copies; this is a metadata-copy count, not two Android A/B slots (explicitly not A/B evidence, same caution as C10_SLOT_LAYOUT_REPORT.md).
- Live partition names are unsuffixed; a dedicated `recovery` partition exists.
- Therefore the static A-only inference is retained but is only an inference; no live slot property was supplied in the C12 record.

## Limits

- The exact PIT stream and its reported hash are recorded, but a complete independent entry-table dump is not saved in the repository. The reported count of 56 is not treated as a completed independent parse.
- Live partition sizes were not measured (sysfs paths denied in C12 diagnostics).
- Recorded geometry cross-checks limited to the entries listed above; discrepancies: none found within recorded values (boot/recovery match image lengths exactly; vbmeta/vbmeta_system are 64 KiB capacity while the standalone images are smaller).

## Result

**PARTIAL for PIT source/hash evidence and geometry; no complete independent entry-table parse.** C13's execution record reports that the exact CSC PIT stream was extracted and hashed; it is 7,932 bytes with SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`. The count of 56 entries is preserved as a reported value only. A complete independently parsed and saved table is still required before PIT geometry can be considered fully verified.

## Метод проверки
PIT был найден первичным потоком в поставленном CSC-архиве. Команда `tar -xOf ... GTA7LITE_EUR_OPEN.pit | sha256sum` дала `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`; `wc -c` дал 7,932 байта. Были проверены строки PIT и заголовок. Записи сверены с ранее сохранёнными live/LP/AP значениями.

## Ограничения
Полный независимый дамп всех 56 entry-записей ещё не сохранён в текстовом отчёте; dtbo/userdata PIT ID/capacity не перепроверены построчно. Live partition sizes недоступны без root/sysfs.

## Оставшиеся вопросы
Нужен ли отдельный полный dump всех entry-записей для следующего аудита; известны ли PIT ID/capacity для dtbo (p13) и userdata (p51)?

## Verified facts

- PIT byte-stream identity: 7,932 B, SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1` (direct measurement reported by C13; not remeasured in C13.1). Entry count: 56 reported by prior records, not independently re-parsed; geometry remains PARTIAL.
- Recorded PIT entries: vbmeta (ID 14, 65,536 B), boot (ID 38, 33,554,432 B), recovery (ID 39, 38,797,312 B), vbmeta_system (ID 40, 65,536 B), vbmeta_vendor (ID 41, 65,536 B); super capacity 6,094,323,712 B (PARTIAL).

## Sources

`T225_RELEASE_GATES_BUILD313_2026-12-05.md`, `C11-T225-AVB-BOOTCHAIN-EVIDENCE-Matrix.md`, `C12_LIVE_DEVICE_REPORT.md`, `C10_SLOT_LAYOUT_REPORT.md`; primary PIT stream from `CSC_OXM_T225OXMBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT.tar.md5`.
