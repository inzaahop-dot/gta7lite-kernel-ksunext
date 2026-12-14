# C13 — AVB Trust Chain Audit

Date: 2026-12-14
Base commit: `1475147937fbd005848111f3408545d3229a3092`
Target: SM-T225 / gta7lite, firmware T225XXSBEYE4.
Scope: read-only; this report separates A (internal integrity), B (Samsung OEM trust anchor), C (actual device acceptance), D (restore possibility).

## A. Internal integrity of the available AVB structures (all PASS, self-consistent with embedded key)

The values below are carried from the earlier C10/C13 evidence records; C13.1 had no access to the source firmware and did not independently reproduce the image hashes, descriptor checks, or signature verification.

Inputs: `vbmeta.img` (7,424 B, sha256 `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852`), `vbmeta_system.img` (3,648 B, sha256 `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b`).

- vbmeta headers: version 1.0, algorithm SHA256_RSA4096, rollback index 0, rollback index location 0, flags 0, release string `avbtool 1.2.0`; stored header hash MATCH for both.
- RSA-4096 signatures: Verified OK against the public key embedded in each vbmeta image (public-key sha1 `052e62fb1f01fab89b226b38cd8960296a1f5ea6`). Self-consistency only.
- Boot salted hash: first 17,734,160 B of the decoded boot image, salt `af219c23…`, digest `ac9f7fe0…b9f634` (32 bytes), MATCH (full digest recorded in `C10_AVB_EVIDENCE_REPORT.md`).
- Recovery salted hash: first 29,616,656 B of the decoded recovery image, salt `12d0405a…`, digest `255c59d9…f7579dc2`, MATCH.
- dm-verity roots: odm, product, system, system_ext, vendor — all five MATCH (independent recomputation).
- vtrees/hashtree descriptors exist for odm (4,194,304 B), product (1,356,644,352 B), system (3,534,381,056 B), system_ext (269,991,936 B), vendor (626,642,944 B).
- `vbmeta_system.img` repeats the same five hashtree descriptors.

## B. Trusted Samsung OEM trust anchor

- Not established. The only available key is the one embedded in the vbmeta files; it is not chained to an independently established Samsung trust root. No Samsung OEM certificate/chain, no device key-hash record in the available evidence.
- Status: BLOCKED.

## C. Actual acceptance of the (custom) boot on the specific tablet

- No modified boot image exists in the audited set; no candidate was produced, signed or verified.
- C12 live record reports `ro.boot.verifiedbootstate=orange`, `ro.boot.flash.locked=0`, `ro.boot.avb_version=1.2`, boot completed=1 for the currently running system (values as supplied; the tablet was not accessed in the C12 session).
- Under standard Android verified-boot nomenclature `orange` and `flash.locked=0` are consistent with the unlocked state, but the Samsung-specific policy, the source of the property values, and any device key hash were not supplied. This is a PARTIAL unlocked-state indication, not proof of acceptance of any modified image.
- These values describe the reported current device state only; they do not prove that the tablet accepted a modified boot image.
- No evidence that the flashed boot/recovery/DTBO partitions contain the AP images (live contents unknown).

## D. Restore possibility

- Stock recovery image exists (38,797,312 B; sha256 `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45`) and its AVB descriptor covers the first 29,616,656 B (MATCH).
- But a tested restore path on the exact device is not established (C10/C11/C12/C93 all record no restore exercise, no Odin/Download-mode session).
- C13 reported direct local size/SHA-256 measurements for BL/CP/CSC/HOME_CSC. Those hashes are not Samsung signatures or provenance verification; package contents, component version relationships, and restore suitability were not validated by this AVB-chain review. Raw stdout is not archived.

## Missing AVB images / descriptors

Available images in the analysed set: boot, recovery (via boot/recovery image members), dtbo (no AVB descriptor), vbmeta.img, vbmeta_system.img. Missing from the AP member inventory: `bootloader` (descriptor image_size 256,000 B), `lk` (1,784,656 B), `tee1` (781,536 B), `prism` (chain, rollback index location 1), `optics` (chain, rollback index location 2). `vbmeta_vendor` image is also missing (see C13_VBMETA_VENDOR_REPORT.md).

## Result

A: **PASS (internal self-consistency of available structures)**. B: **BLOCKED (no Samsung OEM trust anchor)**. C: **NOT ESTABLISHED (device acceptance data insufficient)**. D: **BLOCKED (no tested restore route)**.

## Метод проверки
Повтор сверки ранее измеренных AVB-проверок (заголовочные хеши, RSA-4096 по встроенному ключу, соленые хеши boot/recovery по префиксу image_size, пять dm-verity корней) из C10_AVB_EVIDENCE_REPORT.md; отсутствие DTBO-дескриптора установлено по отсутствию в списке дескрипторов.

## Ограничения
Проверки A выполнены только по ранее записанным данным; живые разделы не прочитаны; принятие изменённого boot не установлено.

## Оставшиеся вопросы
Samsung OEM AVB ключ/цепочка или device key-hash? Принятие изменённого boot на планшете? Тест restore route?

## Verified facts

- vbmeta headers MATCH; RSA-4096 signatures Verified OK (embedded key).
- boot/recovery salted hashes MATCH over the first 17,734,160 / 29,616,656 B.
- Five dm-verity roots MATCH.
- DTBO has no AVB descriptor.

## Sources

`C10_AVB_EVIDENCE_REPORT.md`, `C9-E-AVB-CHAIN.md`, `C13_FIRMWARE_PROVENANCE_REPORT.md`, `C13_VBMETA_VENDOR_REPORT.md` (missing vbmeta_vendor payload).
