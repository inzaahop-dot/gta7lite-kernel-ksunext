# C13 — VBMETA Vendor Audit

Date: 2026-12-14
Base commit: `1475147937fbd005848111f3408545d3229a3092`
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4.
Scope: read-only. No flashing, no partition access, no image creation, no kernel build.

## Purpose and scope

Determine which data about the `vbmeta_vendor` partition really exist, whether an image of it exists in the AP, whether it is covered by or related to the analysed AVB structures, and what the available sources actually support. Presence of a partition is not evidence of content.

## Sources

- `docs/audits/C11-T225-AVB-BOOTCHAIN-EVIDENCE-Matrix.md` (PIT IDs, capacities, missing vbmeta_vendor payload).
- `docs/audits/T225_BOOT_CHAIN_INPUT_INVENTORY_2026-12-05.md` (live node resolution, PIT capacity, absence of standalone payload).
- `docs/audits/C12_LIVE_DEVICE_REPORT.md` (live partition list).
- `docs/audits/C10_AVB_EVIDENCE_REPORT.md` (vbmeta.img / vbmeta_system.img descriptors).
- `docs/audits/BOOT_IMAGE_REPORT.md` (AP member inventory).
- `docs/audits/C10_BOOT_RECOVERY_BOUNDARY_REPORT.md` (boot/recovery structure, where relevant).

## Available data about `vbmeta_vendor`

| Item | Available data | Status |
|---|---|---|
| Live partition node | Reported `/dev/block/mmcblk0p41` (live node resolution recorded in the boot-chain inventory follow-up) | PASS (node existence, reported) |
| PIT entry | PIT ID 41; 128 sectors; capacity 65,536 bytes, as reported in prior PIT records | PARTIAL; PIT stream availability/hash is reported, but this entry has not been validated through a complete independent parse saved in the repository |
| Standalone payload in AP | None. The AP member inventory (BOOT_IMAGE_REPORT.md) lists no `vbmeta_vendor.img` member; no standalone `vbmeta_vendor.img` was found in the inspected AP subset (user-reported AP archive check recorded in `T225_BOOT_CHAIN_INPUT_INVENTORY_2026-12-05.md`) | PASS (absence recorded; source limitation: user-reported check) |
| AVB descriptor named `vbmeta_vendor` | None. `vbmeta.img` descriptors (C10_AVB_EVIDENCE_REPORT.md) contain: chain partitions `prism` (rollback index location 1), `optics` (rollback index location 2); hash descriptors `boot` (17,734,160 B), `bootloader` (256,000 B), `lk` (1,784,656 B), `recovery` (29,616,656 B), `tee1` (781,536 B); hashtree descriptors `odm`, `product`, `system`, `system_ext`, `vendor`. No descriptor named `vbmeta_vendor` exists in the analysed vbmeta files | PASS (absence in analysed descriptors) |
| Payload size / hash | Not measured | UNKNOWN |
| AVB header hash / signature / embedded public key | Not measured | UNKNOWN |
| Relation to the main chain | Not established. Generic AOSP dynamic-partitions documentation describes `vbmeta_system` and `vbmeta_vendor` as optional chained partitions; that generic pattern is not evidence for this device. No chain descriptor pointing to a vendor vbmeta exists in the analysed vbmeta files | UNKNOWN |

## Cross-check against the C12 live partition list

C12 live list: boot p38, recovery p39, dtbo p13, vbmeta p14, vbmeta_system p40, vbmeta_vendor p41, super p45, userdata p51; logical `odm`, `product`, `system_ext`, `vendor` mounted via dm devices.

`vbmeta_vendor` is present in the supplied live node list; a PIT entry ID 41 is reported in secondary records. This naming correspondence does not prove the partition contents, payload, signature, chain role, or descriptors.

## Limits

- No partition content was read (read-only boundary).
- No live size was measured (sysfs paths were denied in the C12 diagnostics).
- The absence of the payload was checked against the current AP member inventory and existing archive records.

## Result

**PARTIAL (reported live node and PIT entry; AP inventory has no separate `vbmeta_vendor.img` member and analysed vbmeta files have no descriptor with that name); UNKNOWN (actual partition payload, signature, purpose, and chain relation).** No conclusion that the partition is empty or unused is made.

## Метод проверки
Структурный анализ: сверка сообщённого пути `vbmeta_vendor` (mmcblk0p41) с вторичными PIT-записями (ID 41, 128 секторов, 65 536 B), инвентарём AP и ранее записанными списками AVB-дескрипторов. PIT entry не считается независимо подтверждённой до полного parse. Новых вычислений/чтений разделов не выполнялось.

## Ограничения
Ни один раздел не читался; размеры живых разделов не измерялись (sysfs недоступен в C12); отсутствие vbmeta_vendor.img основано на инвентарях AP и user-reported проверке AP-архива, не на новой выборке.

## Оставшиеся вопросы
Есть ли `vbmeta_vendor.img` в авторитетном Samsung источнике? Какова его AVB-структура, ключ и цепочки? Сопоставим ли содержимое с PIT 65,536 B?

## Verified facts

- Live node `mmcblk0p41` reported (PASS).
- PIT entry ID 41, 128 sectors, capacity 65,536 B reported in secondary records (PARTIAL; no complete independent PIT parse).
- No `vbmeta_vendor.img` member in the AP inventory (PASS).
- No AVB descriptor named `vbmeta_vendor` in vbmeta.img / vbmeta_system.img (PASS).
- Payload size/hash, header hash, signature, embedded key, descriptors: UNKNOWN.
