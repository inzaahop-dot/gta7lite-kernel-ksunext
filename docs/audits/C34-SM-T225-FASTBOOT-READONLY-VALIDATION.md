# C34 — SM-T225 fastboot read-only validation plan

Date: 2026-12-06

Status: **INTERFACE REPORTED PRESENT — protocol identity and capability evidence still incomplete.**

## Scope

Define a minimal, non-destructive evidence capture for the SM-T225 fastboot interface and reconcile it with the current BEYE4 project record. This audit does not issue device commands or change device state.

## Latest compile evidence reconciliation

C20 has since completed a separate compile-only validation of the expanded AArch32 stat-family hooks:
- Build run [49323500503](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49323500503), #371: **SUCCESS**.
- Artifact ID `16775307115`, SHA-256 `878bd5119eff4680713241046854be2ae6fad69e25371e517037bd05cb895585`.
- Independent C104 source-transformation audit [49325595345](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49325595345): **SUCCESS**, artifact SHA-256 `1fe305b66b434aff28c6f49a9b499917785a08372ea851cd3410fad385c29b77`.
- The build artifact contains evidence and nine module binaries, but no published `Image.gz`, boot image, recovery image, Odin archive, or flash package.

This strengthens the source/compile evidence only. It does not change the C31/C32 blockers: Samsung acceptance of a modified boot image and an exact-device recovery/rollback path remain unproven.

## Accepted user observations

- The tablet is asked to reboot to the bootloader.
- The display shows “Entering fastboot mode”.
- Bugjaeger detects the tablet and the user reports being able to interact with it.
- The user has not tested this from a PC.

These observations are now treated as positive evidence that a bootloader interface is available. The project no longer labels fastboot as absent.

## What is not yet proven

- Whether Bugjaeger is connected through the standard fastboot protocol in that session.
- Which read-only fastboot variables the bootloader exposes.
- Whether the reported control is limited to querying/rebooting or includes other operations.
- Whether the interface exposes any safe recovery route.
- Whether bootloader fastboot accepts custom boot images. No such acceptance is inferred.
- Whether the exact BEYE4 firmware archive is intact and complete.

## Safe evidence boundary

For a later capability capture, restrict evidence collection to identification/query information only. Do not run operations that write, erase, flash, boot an image, unlock/relock, format, or change slots. Do not include device serial numbers, IMEI, unlock tokens, or other unique identifiers in a report or screenshot.

Useful evidence categories, if already available in Bugjaeger without changing device state:
- protocol/interface label shown by the app;
- product/device codename;
- bootloader version;
- unlocked-state indication;
- current slot only if the device reports it;
- exact error/output text for unsupported read-only queries.

A missing variable is not a failure; many bootloaders expose different subsets.

## Firmware archive intake

Recorded expected archive filename:
`AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`

No exact archive bytes or SHA256 are available in this repository evidence yet. Until the actual file is supplied to the audit workspace, its integrity and partition inventory cannot be checked.

## Gate matrix

| Item | Current result |
|---|---|
| Fastboot screen | USER-REPORTED PRESENT |
| Bugjaeger detection/control | USER-REPORTED PRESENT |
| PC fastboot | NOT TESTED |
| Standard fastboot protocol confirmed | PENDING |
| Read-only bootloader identity captured | PENDING |
| Custom image acceptance | NOT ESTABLISHED |
| Stock firmware archive SHA256 | PENDING |
| Complete stock restore path | NOT DEMONSTRATED |
| Installation readiness | **NO-GO / HOLD** |

## Next work

1. Preserve the current source/build audit state.
2. Capture only non-sensitive, read-only interface identity data if available.
3. Obtain the exact stock firmware archive bytes and compute a SHA256 digest plus file inventory.
4. Compare the archive's model/build metadata with SM-T225 BEYE4 / CSC SKZ.
5. Keep AVB acceptance, rollback, and runtime validation as independent gates.

No device command was executed, no firmware was downloaded or modified, no partition-write payload was generated, and no AVB bypass was attempted.
