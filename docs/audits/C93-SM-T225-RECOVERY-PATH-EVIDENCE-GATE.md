# C93 — SM-T225 recovery-path evidence gate

Date: 2026-12-07  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4  
Scope: read-only reconciliation of existing recovery, boot-chain, and device-evidence records. No device operation or partition modification.

## Executive result

**HOLD — a verified recovery path for a modified kernel candidate is not established.**

The repository contains exact stock recovery-image inventory, PIT geometry, selected stock AVB descriptor checks, and limited read-only device metadata. These facts do not demonstrate that a modified boot image can be accepted, that a recovery environment is available and usable after a failed boot, or that a tested restore procedure exists for this exact SM-T225 firmware.

This is an evidence gate, not a recovery procedure. No flashing, bootloader operation, verification bypass, partition write, or recovery attempt is authorized or described here.

## Evidence already present

| Evidence | Recorded result | What it establishes | What it does not establish |
|---|---|---|---|
| Stock recovery image | 38,797,312 bytes; SHA-256 `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45` | A supplied stock recovery payload was inventoried | That recovery can be entered or used after a modified boot failure |
| PIT recovery geometry | Recovery partition capacity 38,797,312 bytes; PIT ID 39 | Partition geometry matches the inventoried stock recovery length | A verified restore path or bootloader acceptance |
| Stock recovery AVB descriptor | Previously reported salted SHA-256 match against the stock recovery image | Selected stock-baseline descriptor consistency | Acceptance of any modified recovery or boot payload |
| Device identity | Read-only collector recorded SM-T225, T225XXSBEYE4, Android 14, kernel 4.19.191-28847731-abT225XXSBEYE4 | The metadata came from the intended firmware target | Runtime compatibility of a new kernel |
| Boot state | Collector recorded Verified Boot state `orange` and flash-locked property `0` | OS-exposed boot-state metadata at collection time | A supported custom signing/enrollment route or proof that this candidate is accepted |
| Partition node inventory | Read-only collector resolved boot, vbmeta, vbmeta_system, recovery, dtbo, super, metadata, and userdata nodes | Names were exposed to the ordinary shell | Partition contents, AVB trust, or ability to restore them |
| Runtime recovery test | None recorded | Nothing | Recovery entry, image restoration, successful stock boot after recovery |

## Evidence gaps

The reviewed project records do not establish:

1. A tested, independent recovery route for this exact SM-T225 / T225XXSBEYE4 device.
2. A verified way to restore the complete stock boot chain if a modified candidate is not accepted.
3. A device-confirmed signing or enrollment route for a modified boot payload.
4. A complete authenticated AVB chain for all relevant metadata and dynamic partitions.
5. A successful recovery exercise followed by a confirmed stock boot.
6. A tested candidate boot, KernelSU initialization, or peripheral/runtime validation.

The stock recovery image and PIT capacity are useful inventory evidence, but they are not substitutes for these missing tests. An unlocked bootloader and an orange Verified Boot state do not by themselves prove candidate acceptance or recoverability.

## Release decision

| Gate | Status |
|---|---|
| Stock recovery payload inventory | PASS — inventory only |
| Recovery partition geometry | PASS — geometry only |
| Stock recovery descriptor check | Previously reported PASS — stock baseline only |
| Modified-image AVB acceptance | NOT ESTABLISHED |
| Verified recovery/restore route | NOT ESTABLISHED |
| Recovery exercise on exact device | NOT TESTED |
| Modified kernel boot/runtime | NOT TESTED |

**Disposition: NO-GO for installation or device testing. HOLD for research and compile-only work.**

## Safe continuation boundary

The remaining useful work without a verified recovery path is read-only source/configuration auditing, CI validation, and documentation. Any future change to this gate requires independently reviewed, exact-device evidence. Compile success, static ABI parity, DTBO structural checks, and stock recovery inventory cannot close the recovery gate.

## Source reports

- [C11 — AVB / boot-chain evidence matrix](C11-T225-AVB-BOOTCHAIN-EVIDENCE-MATRIX.md)
- [T225 boot-chain input inventory](T225_BOOT_CHAIN_INPUT_INVENTORY_2026-12-05.md)
- [C10 — consolidated release gate](C10-T225-CONSOLIDATED-RELEASE-GATE.md)
- [Read-only boot evidence collector](../../tools/t225-readonly-boot-evidence.sh)
