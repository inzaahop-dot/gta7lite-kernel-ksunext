# C46 — SM-T225 AVB trust and recovery readiness audit

**Date:** 2026-12-14  
**Target:** Samsung Galaxy Tab A7 Lite LTE, SM-T225 / gta7lite / gta7litexx  
**Firmware:** Android 14, T225XXSBEYE4, CSC SKZ  
**Branch:** `audit/c46-avb-recovery-readiness`  
**Disposition:** **HOLD / NO-GO — no modified kernel installation is approved.**

## 1. Purpose and scope

Reconcile the existing firmware, AVB, bootloader-interface, Download Mode, PIT and stock-archive evidence into two independent questions:

1. Is there a demonstrated legitimate path for the exact SM-T225 boot chain to accept a modified KernelSU Next kernel?
2. Is there a complete, independently validated recovery route for this exact device and firmware if a candidate fails to boot?

This is a repository/evidence audit only. It does not issue device commands, generate a flash package, alter firmware, or recommend an installation attempt.

## 2. Device and bootloader facts

Recorded read-only device identity:

- Model: `SM-T225`; product/device: `gta7litexx` / `gta7lite`.
- Build: `T225XXSBEYE4`; Android 14 / API 34; CSC reported by Android: `SKZ`.
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`.
- Platform: MediaTek MT6765; ARM64.
- Odin Mode screen supplied by the user: `OEM LOCK: OFF (U)`, `FRP LOCK: OFF (U)`, `KG STATUS: COMPLETED (00)`, `MTK SECURE BOOT: ENABLE(B)`, `SECURE DOWNLOAD: ENABLE`, `RP SWREV: B11 NS11 K11 S11`.
- Fastboot query response: `is-userspace: no`, confirming the observed interface is bootloader Fastboot, not Fastbootd. No useful product, bootloader-version, lock-state or slot variables were returned.
- The tablet is currently not rooted; no KernelSU candidate has been booted.

Interpretation limits:

- `OEM LOCK: OFF (U)` and the previously recorded unlocked-state properties do not prove that an arbitrary modified image will pass Samsung, MediaTek, AVB, or Download Agent checks.
- MTK Secure Boot and Secure Download are reported enabled. Their exact enforcement behavior for a modified candidate has not been demonstrated.
- `RP SWREV: B11 NS11 K11 S11` is recorded as displayed. The B11 component is consistent at the naming level with the B revision in the firmware string, but no modified-image rollback acceptance is proven.
- The Fastboot response confirms only the current bootloader Fastboot query path. It does not demonstrate custom-image acceptance or a restore mechanism.

## 3. Stock firmware and partition evidence

Previously recorded archive and image evidence:

- AP archive:
  `AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`
- AP size: 5,915,494,525 bytes.
- AP SHA-256: `a235b591456b61e9368a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`.
- TAR.MD5 aligned-prefix verification: PASS.
- `super.img.lz4` was fully decoded and the sparse logical-partition metadata was inspected.
- Logical partitions identified in the AP's super metadata: `system`, `odm`, `product`, `system_ext`, and `vendor`.
- The extracted PIT evidence records 56 entries and a 7,932-byte table; its SHA-256 is recorded in the existing PIT geometry audit.
- Read-only partition map records `boot`, `recovery`, `dtbo`, `vbmeta`, `vbmeta_system`, `vbmeta_vendor`, `super` and `userdata` block-device names.

Important provenance boundary:

- The live Android CSC is reported as SKZ. The AP archive basename and DTBO metadata contain EUR OPEN naming. The available evidence does not independently establish a complete CSC/PIT-to-live-device regional mapping. The label mismatch is a provenance question, not proof of incompatibility.
- The AP archive is not the same thing as a complete, tested device restore. A complete restore inventory must account for the exact matching firmware components and the device's actual partition layout, including bootloader-related components and any device-specific constraints.
- Archive integrity checks establish that recorded files were internally consistent with their measured hashes. They do not prove that a restore process has been tested or will be accepted by the device.

## 4. AVB trust-chain findings

Existing stock AVB inspection records:

- Stock `vbmeta` and `vbmeta_system` metadata were parsed.
- The inspected AVB metadata uses AVB 1.0 and `SHA256_RSA4096`; the embedded key signature check returned Verified OK for the inspected stock metadata.
- The embedded key SHA-1 recorded by the prior audit is `052e62fb1f01fab89b226b38cd8960296a1f5ea6`.
- Five dm-verity roots for `odm`, `product`, `system`, `system_ext`, and `vendor` matched the inspected stock metadata.
- Stock boot and recovery descriptor hash prefixes matched the corresponding inspected stock payloads.
- Some chained descriptors refer to bootloader/LK/TEE and prism/optics material that was not available as complete image bytes in the inspected AP input; those external components were not independently hash-verified.
- The actual `vbmeta_vendor` contents, signature and chain behavior remain unknown in the retained evidence.
- The inspected DTBO did not have an AVB descriptor in the parsed metadata.

Candidate-specific blocker:

- The KernelSU-modified boot payload does not match the stock signed AVB boot descriptor.
- No Samsung signing key, verified custom-key enrollment mechanism, or device-specific legitimate acceptance path for this candidate has been established.
- No evidence shows that the exact T225 bootloader accepts the compiled KernelSU kernel when incorporated into a candidate boot image.
- A stock AVB signature verifying successfully proves the inspected stock metadata's internal signature validity; it does not prove that a modified boot payload is trusted by Samsung or accepted by this device.

**AVB gate: BLOCKED / UNKNOWN for the modified candidate.**

No verification-disable, vbmeta alteration, signature bypass, or other trust-chain circumvention is proposed by this audit.

## 5. Recovery and rollback readiness

Evidence that exists:

- The device can enter Samsung Download/Odin Mode, based on the user's supplied screen transcription.
- The device responds to a bootloader Fastboot `getvar all` query, but the observed response exposes very limited information.
- Stock AP and related firmware inputs have been inspected and hashed.
- A PIT table and a read-only partition map have been recorded.
- The user reported the tablet returned to normal Android after a previous Fastboot-related mode attempt.

Evidence that does not exist:

- No complete, exact-device restore package has been assembled and independently inventoried as a recovery set.
- No restore operation has been performed or validated.
- No independently tested recovery procedure exists for the exact SM-T225 / T225XXSBEYE4 / SKZ state.
- No demonstrated proof exists that all required stock components are available, mutually matched, and acceptable to the device's Download Agent / secure-download path.
- No verified recovery path has been demonstrated for a candidate that fails before Android starts.
- No verified recovery image or custom recovery has been boot-tested on this device.
- Fastbootd support is unknown; the previous transition attempt returned to Android after repeated reboots, and no repeat attempt is warranted.
- No evidence establishes that a compiled CI artifact can be converted into a safe, accepted, recoverable installation package.

**Recovery gate: NOT VALIDATED.**

A visible Download Mode screen, an unlocked-state indication, a PIT file, or possession of an AP archive is not by itself a demonstrated rollback path.

## 6. Gate matrix

| Gate | Result | Reason |
|---|---|---|
| Device identity | PASS within recorded scope | SM-T225 / gta7lite / BEYE4 / SKZ read-only identity |
| Stock AP archive integrity | PASS within recorded scope | Recorded size, SHA-256 and TAR.MD5 validation |
| PIT structure | PASS within recorded scope | 56-entry PIT parsed and geometry audited |
| Stock AVB metadata parsing | PASS within recorded scope | Stock vbmeta signature and inspected descriptors checked |
| Complete external AVB chain | PARTIAL | Some external chained image bytes not available; vbmeta_vendor unresolved |
| Modified KernelSU boot digest | BLOCKED | Does not match stock signed boot descriptor |
| Legitimate modified-image acceptance | UNKNOWN / BLOCKED | No Samsung-authorized signing/enrollment or demonstrated acceptance path |
| Download/Odin interface | PASS for screen evidence | Interface state observed; no restore acceptance inferred |
| Bootloader Fastboot query | PASS, limited | `is-userspace: no`; no useful device capability variables |
| Fastbootd | UNKNOWN | Not established; no further transition attempt recommended |
| Exact stock restore inventory | PARTIAL | Inputs inspected, complete restore set not independently proven |
| Restore procedure | NOT TESTED | No restore validation |
| Candidate recovery route | NOT VALIDATED | No independently tested route for failed candidate boot |
| Installation readiness | **NO-GO / HOLD** | AVB acceptance and recovery gates remain open |

## 7. Required next evidence — still read-only

1. Reconcile the complete stock firmware component inventory against the exact SM-T225 PIT and the recorded SKZ device identity; document every unresolved regional or component-provenance ambiguity.
2. Locate and inspect existing repository evidence for the contents and trust relationship of `vbmeta_vendor`; if the bytes are not present, keep the result explicitly UNKNOWN.
3. Review the exact stock boot/recovery/vbmeta metadata relationships from already archived inputs. Do not construct or modify a candidate image as part of this audit.
4. Identify authoritative Samsung documentation describing the supported service/restore path for this model and region. Do not infer recovery capability from the mere presence of Odin Mode.
5. Keep all candidate runtime tests blocked until a legitimate image-acceptance path and independently validated recovery route are established.

## 8. Final decision

**C46 result: PASS for evidence reconciliation; AVB candidate acceptance BLOCKED; recovery NOT VALIDATED.**

The project has made substantial compile-only and static-validation progress, including the completed C45 matched-control ELF comparison. None of that closes the modified-boot trust or recovery gates.

**Overall project disposition remains HOLD / NO-GO for installation.** No boot image, recovery image, vbmeta image, PIT, or other partition was written as part of this audit. No device command was issued during this audit. No verification bypass or flashing package was created.
