# C36 — Samsung Odin Mode evidence (SM-T225)

**Status:** EVIDENCE CAPTURED; compatibility and installation remain HOLD / NO-GO  
**Target:** Samsung Galaxy Tab A7 Lite LTE, SM-T225 / gta7lite  
**Firmware context:** Android 14, build T225XXSBEYE4, CSC SKZ (reported by the running Android system and prior AP audit)

## 1. Source and privacy

This report records the Odin Mode screen text supplied by the device owner on 2026-12-14. The device identifier (DID) was intentionally omitted from this report. No serial number or other unique device identifier is retained.

## 2. Odin Mode values observed

| Field | Observed value |
|---|---|
| ODIN MODE | HIGH SPEED |
| PRODUCT NAME | SM-T225 |
| CURRENT BINARY | Custom |
| FRP LOCK | OFF (U) |
| OEM LOCK | OFF (U) |
| KG STATUS | COMPLETED (00) |
| MTK SECURE BOOT | ENABLE(B) |
| sec ctrl status | 1 |
| WARRANTY VOID | 0x1 (0xe00) |
| RP SWREV | B11 NS11 K11 S11 |
| SECURE DOWNLOAD | ENABLE |
| GRDM STATUS | NORMAL(00000582) |

The screen also displayed the standard Downloading / do not turn off target warning. No flashing operation was reported.

## 3. Cross-check against previously collected device evidence

- Odin PRODUCT NAME is SM-T225, consistent with the target model.
- Previously observed Android properties identify the device as gta7lite / gta7litexx, build T225XXSBEYE4, Android 14, CSC SKZ.
- The RP SWREV tuple is recorded exactly as displayed: B11 NS11 K11 S11.
- The B11 component is consistent with commonly used Samsung bootloader binary-revision notation and the B revision character in the reported firmware string. This is a naming-level consistency check only; it is not proof of rollback-policy acceptance for any modified image.
- CURRENT BINARY = Custom does not establish that the currently running Android system is rooted.
- OEM LOCK = OFF (U) is the Odin screen's reported state. It does not establish that an arbitrary modified boot/kernel image will pass all Samsung, MediaTek, AVB, or download-agent checks.
- MTK SECURE BOOT and SECURE DOWNLOAD are both reported enabled. Their exact enforcement behavior for a modified kernel has not been tested.
- WARRANTY VOID = 0x1 is recorded as displayed; it is not evidence of current root status.

## 4. What this evidence does not establish

This screen does not prove:
- that the previously compiled KernelSU Next kernel is bootable on this exact SKZ device;
- that the EUR OPEN 00 DTBO overlay is suitable for the SKZ variant;
- that the modified image will be accepted by the complete Samsung / MediaTek trust chain;
- that AVB descriptors, vbmeta chains, or vendor-specific signatures accept the modified artifact;
- that KernelSU Next manager communication or runtime hooks work on-device;
- that installation is safe or reversible.

The earlier static build checks remain compile/static evidence only. No device boot test, partition write, flash, or installation is part of this audit.

## 5. Assessment

**C36 result: PASS for evidence capture and model/revision cross-reference; INCOMPLETE for device compatibility.**

Overall project decision remains **HOLD / NO-GO for installation**. The next safe work item is a static, source-backed review of the exact DTBO variant provenance and the Samsung/MediaTek trust-chain evidence already extracted from the stock AP. Do not treat this report as authorization to flash or modify partitions.

## 6. Reproduction record

Evidence source: user-provided transcription of the SM-T225 Odin Mode screen, 2026-12-14.  
Privacy: DID omitted.  
Device state after evidence capture: not asserted by this report.