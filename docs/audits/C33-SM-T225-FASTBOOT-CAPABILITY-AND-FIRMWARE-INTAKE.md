# C33 — SM-T225 fastboot capability and firmware intake

Date: 2026-12-06

Status: **PARTIAL — fastboot interface is user-reported present; PC testing and exact capabilities are not established.**

## User clarification

After issuing the bootloader reboot command, the tablet displays “Entering fastboot mode”. Bugjaeger detects the tablet and can control it. The user explicitly clarifies that this has **not** been tested from a PC.

This corrects the earlier assumption that fastboot was unavailable. The project must not describe fastboot as absent. Current evidence is user-reported interface detection/control through Bugjaeger; it is not yet a complete capability audit.

## Evidence classification

| Item | Evidence | Status |
|---|---|---|
| Bootloader transition | Screen displays “Entering fastboot mode” after reboot-to-bootloader request | USER-REPORTED |
| Bugjaeger detection | App detects tablet | USER-REPORTED |
| Bugjaeger control | App can control the detected interface | USER-REPORTED |
| PC fastboot test | Not performed | NOT TESTED |
| Exact protocol and supported commands | Not captured in project evidence | UNKNOWN |
| Read-only identity/capability output | Not captured | PENDING |
| Recovery/rollback support | Not established by interface detection alone | NOT ESTABLISHED |

## Interpretation

Fastboot should now be treated as **likely available**, not unavailable. However, an interface being detected and controllable does not establish that it supports every standard fastboot command, exposes the relevant partitions, accepts a custom boot image, or provides a reliable rollback path.

The distinction matters: fastboot availability is positive recovery evidence, but it does not resolve AVB acceptance or prove a safe recovery procedure.

## Firmware archive intake

The previously recorded stock firmware archive filename is:
`AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`

The archive's exact bytes and SHA256 are not present in the current audit evidence. Therefore archive integrity, partition coverage, and correspondence to the tablet's installed firmware remain unverified.

## Next audit items

1. Record read-only device identity/capability information from the already available interface without issuing write, erase, flash, boot, unlock, or format operations.
2. Independently hash and inventory the exact stock firmware archive.
3. Compare archive metadata and firmware identity with the tablet's reported BEYE4 build and CSC.
4. Keep recovery readiness blocked until the complete stock restoration path is independently established.

## Gate decision

- Fastboot interface: **USER-REPORTED PRESENT**.
- PC fastboot: **NOT TESTED**.
- Exact fastboot capabilities: **PENDING**.
- Stock firmware archive integrity: **NOT VERIFIED**.
- Device-specific rollback: **NOT DEMONSTRATED**.
- AVB acceptance of modified kernel: **NOT ESTABLISHED**.
- Installation readiness: **NO-GO / HOLD**.

No write/erase/flash/boot/unlock/format command, boot image, signing bypass, or device operation was performed in this audit.
