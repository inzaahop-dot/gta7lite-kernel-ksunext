# C12-F — Live device report (SM-T225 diagnostic record vs C10/C11 static audit)

Date: 2026-12-14
Base commit: `70423cd7dd05cffef4072eb34f9483b9fb7885d0` (C11)
Branch: `audit/c12-live-device-compatibility`
Target: Samsung SM-T225 / gta7lite, firmware T225XXSBEYE4, CSC SKZ

Statuses used in C12: PASS (confirmed by direct data), PARTIAL (partly confirmed), UNKNOWN (insufficient data), NOT TESTED (check not performed), BLOCKED (check impossible under current constraints).

## 1. Evidence source and boundaries

- The tablet is **not** the device running this shell. The shell host in C10/C11 reported a TECNO LH7n. No command was run on the SM-T225 in this C12 session and the tablet was not accessed directly here.
- All "live" values below are the confirmed diagnostic record supplied for C12-F. PASS for a live value therefore means: the supplied diagnostic value was compared and matches (or does not match) the recorded C10/C11 static evidence. It does not mean the value was independently re-measured in this session, and no raw property dump for the snapshot is stored in the repository.
- The tablet has no root. No root was obtained or attempted in C12, and no Android restriction was bypassed.
- Ordinary Termux on the tablet returned Permission denied for `/proc/modules`, `/sys/module`, `/sys/class/block/*/size`, `/proc/version`, and `/proc/cmdline`. `/proc/config.gz` is unavailable. Section 5 records the consequence of each denial.
- Absence of root is an observability limit only. It is **not** evidence of kernel incompatibility, and it is not evidence of compatibility either.

## 2. Identity comparison (live record vs C10/C11 static evidence)

| Field | Live diagnostic record | C10/C11 static evidence | Result |
|---|---|---|---|
| Model | SM-T225 | Ext4 readback: SM-T225 (C9-A/C10) | PASS |
| Device | gta7lite | Ext4 readback: gta7lite | PASS |
| Product | gta7litexx | Ext4 readback: gta7litexx | PASS |
| Android | 14 / API 34 | Android 14; `UP1A.231005.007.T225XXSBEYE4`; vendor API 31 recorded separately in C10 matrix row 3 | PARTIAL (see note) |
| Build | T225XXSBEYE4 | AP basename and ext4 display id contain T225XXSBEYE4 | PASS |
| CSC | SKZ | AP basename contains SKZ; C11 CSC identity was PARTIAL (naming only) | PASS for reported identity match (see note) |
| Fingerprint | `samsung/gta7litexx/gta7lite:14/UP1A.231005.007/T225XXSBEYE4:user/release-keys` | C9-A ext4 readback `ro.system.build.fingerprint` / `ro.product.build.fingerprint` identical string | PASS (exact match) |
| Bootloader | T225XXSBEYE4 | BL file name token `BL_T225XXSBEYE4_...` (recorded, file not re-verified in C10/C11) | PASS for reported token match; BL package content UNKNOWN |
| Kernel release | `4.19.191-28847731-abT225XXSBEYE4` | Stock extracted kernel banner and CI build release identical string | PASS (string match only; see C12_BUILD_COMPATIBILITY_REPORT.md) |
| Architecture | aarch64 | ARM64 kernel (`ARMd`), AArch64 modules | PASS |
| Platform | mt6765 | `ro.board.platform=mt6765`; `CONFIG_MTK_PLATFORM="mt6765"` | PASS |
| Boot completed | 1 | No prior live value in C10/C11 (host was TECNO LH7n) | PASS as reported value at diagnostic time; scope in section 4 |

Notes:

- **API 34 vs vendor API 31 is not a contradiction on the available data.** C10 recorded Android 14 with vendor API 31 from the AP ext4 properties; the supplied live record states "Android 14 / API 34" without naming the exact property (system SDK is the usual meaning of API 34 for Android 14, but the property name was not supplied). The live vendor API value was not supplied, so vendor API on the device is UNKNOWN. System-side Android 14 identity matches; the API field as a whole is therefore PARTIAL, not PASS.
- **CSC SKZ:** the live record now directly reports SKZ, matching the SKZ token in the AP basename. This closes the *identity* comparison (live SKZ vs AP naming). It does not verify any CSC package file: BL/CP/CSC/HOME_CSC contents remain unverified (recorded sizes/hashes only, C11_CSC_CONSISTENCY.md), so CSC package provenance stays a blocker in C12_REMAINING_BLOCKERS.md.
- No supplied live identity value contradicts the C10/C11 static evidence.
- The pre-existing boot-header `os_version=0x18000195` discrepancy (standard decoding Android 12 vs fingerprint Android 14; also `boot.os_version=12` in AVB properties vs `system.os_version=14`) is **not** resolved by the live record. Its explanation remains UNKNOWN; it is a header-metadata discrepancy, not an identity mismatch.

## 3. Partition comparison (live names vs AP members, AVB descriptors and LP metadata)

Partition *existence and naming* can be compared. Partition *contents* cannot: the live record contains no partition sizes or hashes, and `/sys/class/block/*/size` was Permission denied, so live sizes are UNKNOWN. **The presence of a partition is not proof that its contents equal the corresponding AP image.**

| Live partition | Live node | AP / AVB / LP counterpart in C10/C11 | Purpose match | Live content = AP content? |
|---|---|---|---|---|
| `boot` | mmcblk0p38 | AP `boot.img` (decoded 33,554,432 B); AVB hash descriptor `boot`, image_size 17,734,160 B, salted hash MATCH | PASS (name and role match) | UNKNOWN (no live size/hash) |
| `recovery` | mmcblk0p39 | AP `recovery.img` (decoded 38,797,312 B); AVB hash descriptor `recovery`, image_size 29,616,656 B, salted hash MATCH over that prefix | PASS | UNKNOWN |
| `dtbo` | mmcblk0p13 | AP `dtbo.img` (41,632 B; DT table total_size 37,421 B, one 37,357 B entry); **no AVB descriptor** | PASS (name and AP counterpart match) | UNKNOWN; selection/signature BLOCKED (C10/C11) |
| `vbmeta` | mmcblk0p14 | AP `vbmeta.img` (7,424 B); descriptors for boot/bootloader/lk/recovery/tee1, chains prism/optics, five hashtrees | PASS | UNKNOWN |
| `vbmeta_system` | mmcblk0p40 | AP `vbmeta_system.img` (3,648 B); repeats the five hashtree descriptors | PASS | UNKNOWN |
| `vbmeta_vendor` | mmcblk0p41 | **No `vbmeta_vendor.img` member in the inventoried AP member list, and no chain/hash descriptor named `vbmeta_vendor` in the analysed `vbmeta.img` / `vbmeta_system.img` descriptors (C9-E/C10)** | UNKNOWN (see below) | UNKNOWN |
| `super` | mmcblk0p45 | AP `super.img`; LP metadata v10 block device `super`, five readonly linear logical partitions | PASS | UNKNOWN |
| `userdata` | mmcblk0p51 | AP member `userdata.img.lz4` exists in the AP inventory (not decoded in C10/C11) | PASS (name and AP counterpart match) | UNKNOWN |
| Dynamic logical partitions | mounted via dm devices (device-mapper) | LP metadata: `system`, `odm`, `product`, `system_ext`, `vendor` (all unsuffixed, readonly, linear) | PASS for the four explicitly reported mounted (`odm`, `product`, `system_ext`, `vendor`); live mounted state of `system` UNKNOWN (not explicitly listed in the supplied record) | UNKNOWN |

### 3.1 `vbmeta_vendor` requires additional evidence

- Live existence is reported (mmcblk0p41). Repository secondary reports record the same node: `T225_BOOT_CHAIN_INPUT_INVENTORY_2026-12-05.md` and `C11-T225-AVB-BOOTCHAIN-EVIDENCE-MATRIX.md` record a PIT entry for `vbmeta_vendor` (PIT ID 41, 128 sectors, 65,536 B capacity) and explicitly state that no standalone `vbmeta_vendor.img` was present in the inspected AP subset, and that its payload, signature, descriptors and any chain relationship remain unavailable.
- C12 does not infer that this partition is chained, empty, unused, or covered by `vbmeta_system`. The generic Android pattern of optional chained vbmeta partitions is not evidence for this device (same caution as the boot-chain inventory).
- Status: existence PASS (reported), purpose/content/chain UNKNOWN. This is an unresolved evidence gap, listed in C12_REMAINING_BLOCKERS.md.

### 3.2 PIT numbers and geometry — documentation inconsistency flagged

- The live node numbers match the PIT IDs recorded in repository secondary reports for several partitions: PIT ID 38 `boot`, 39 `recovery`, 14 `vbmeta`, 40 `vbmeta_system`, 41 `vbmeta_vendor` (C11-T225 matrix; boot capacity 33,554,432 B and recovery capacity 38,797,312 B there match the decoded AP image lengths exactly). `T225_BOOT_CHAIN_INPUT_INVENTORY_2026-12-05.md` records the same live nodes and a PIT capacity for `super` of 6,094,323,712 B, matching the LP `super` block-device size in C10.
- However, on this branch (base `70423cd`) the primary geometry report referenced by those secondary reports (`T225_REAL_PIT_GEOMETRY_2026-12-03.md`, historical commit `4bba875c5cb4eaab52dc0e4e68b409cceea64325`) is not present, and `PIT_PARSER_STATUS_2026-12-03.md` / `T225_PIT_AUDIT_2026-12-03.md` state in their scopes that the real PIT was not parsed there. The PIT byte values therefore cannot be re-verified from primary evidence on this branch.
- C12 status for PIT geometry: **PARTIAL** (secondary recorded values align with live node numbers and AP/LP sizes for the partitions above; primary re-verification unavailable on this branch). Live partition sizes remain UNKNOWN (sysfs denied), so no live capacity measurement is claimed. For `dtbo` (p13) and `userdata` (p51) no PIT ID/capacity value was reviewed in the secondary reports above, so their PIT correspondence is UNKNOWN.

### 3.3 Slot layout

- No supplied live partition name carries an `_a`/`_b` suffix, a dedicated `recovery` partition exists, and the logical partitions are unsuffixed, consistent with the C10 static A-only inference (LP metadata, boot header, VBMeta descriptor names, no virtual A/B properties).
- The supplied record does not include `ro.boot.slot_suffix` / slot properties and describes the list as *discovered* partitions, not a stated exhaustive by-name dump.
- Status remains **PARTIAL** (strengthened by live unsuffixed names, not upgraded to PASS). Repository secondary collector reports recorded empty/unavailable slot properties; that is not part of the C12 supplied record and is not used to upgrade the status here.

## 4. Verified boot state: `orange`, `flash.locked=0`, `avb_version=1.2`

Supplied live values: `ro.boot.verifiedbootstate=orange`, `ro.boot.flash.locked=0`, `ro.boot.avb_version=1.2`, boot completed = 1.

- **Reported values: PASS** (values as supplied).
- **Interpretation as "bootloader currently reports unlocked": PARTIAL.** Under standard Android verified-boot nomenclature, `orange` is the unlocked-bootloader state and `flash.locked=0` (not locked) is consistent with it. No Samsung-specific policy document is in the C10/C11/C12 evidence, the property source could not be inspected (`/proc/cmdline` Permission denied), and no reason for the unlocked state is supplied (UNKNOWN why).
- **`avb_version=1.2`: PARTIAL compatibility only.** The AP vbmeta images carry release string `avbtool 1.2.0` with header version 1.0. The device property and the image creation-tool string are different objects; the shared "1.2" is compatible but does not prove the device runs the same libavb build or policy.
- **What these values do not prove:** which device partitions are actually verified at boot, the flags of the on-device vbmeta images (AP copies have flags=0), dm-verity enforcement state, rollback-index enforcement, any device key hash, or acceptance of a modified/unsigned boot or DTBO image. Samsung modified-image acceptance therefore remains **BLOCKED** on current evidence (an acceptance experiment is also NOT TESTED; no image was produced or flashed, and none is authorised by this report).
- Boot completed = 1 co-reported with the stock identity values proves only that the device completed boot at diagnostic time in the reported state. It does not identify the loaded image hashes, so equivalence of the running boot/recovery/dtbo contents to the AP files is UNKNOWN.

## 5. Diagnostic observability limits (no root, no bypass attempted)

| Denied / unavailable item | Consequence for C12 | Status |
|---|---|---|
| `/proc/modules` Permission denied | Loaded-module list on the device unavailable; live runtime ABI cannot be checked | BLOCKED |
| `/sys/module` Permission denied | Module parameters/state unavailable | BLOCKED |
| `/sys/class/block/*/size` Permission denied | Live partition sizes/capacities unavailable; fit-to-partition UNKNOWN | BLOCKED |
| `/proc/version` Permission denied | Live kernel banner/build date unavailable; the supplied kernel release string is accepted as reported, its collection source is UNKNOWN | BLOCKED (banner); release string PASS as reported |
| `/proc/cmdline` Permission denied | Bootloader-added kernel arguments and the source of the `ro.boot.*` values cannot be inspected | BLOCKED |
| `/proc/config.gz` unavailable | Live kernel config cannot be read; config parity rests on the AP-embedded stock config (PASS for that file, C10), not on a live read | BLOCKED (live); PASS (AP file vs CI, static) |

None of these limits is evidence for or against KernelSU Next compatibility. They only bound what C12 can observe directly.

## 6. Live report summary

| Gate | Status | Basis |
|---|---|---|
| Device identity (model/device/product/build/fingerprint) | PASS | Exact match with C9/C10 ext4 readback |
| Android/API | PARTIAL | Android 14 matches; live vendor API not supplied (vendor API 31 in C10 is a separate property) |
| CSC identity (reported SKZ) | PASS | Live SKZ matches AP naming; CSC package files still unverified |
| Kernel release / architecture / platform | PASS | Exact string/value match with stock banner and CI release (string-level only) |
| Boot completed (reported = 1) | PASS | As reported; loaded-image identity UNKNOWN |
| Partition existence/names (listed) | PASS | Names match AP members, AVB descriptors and LP logical names, except `vbmeta_vendor` purpose UNKNOWN |
| Partition contents = AP contents | UNKNOWN | No live sizes/hashes obtainable |
| PIT geometry cross-check | PARTIAL | Secondary recorded PIT IDs/capacities align for several partitions; primary PIT report absent on this branch; live sizes UNKNOWN |
| Slot layout | PARTIAL | Live unsuffixed names + dedicated recovery support C10 inference; no slot property in supplied record |
| Verified boot values / unlocked interpretation | PASS (values) / PARTIAL (interpretation) | `orange` + `flash.locked=0` consistent with unlocked under standard nomenclature; Samsung acceptance policy UNKNOWN |
| Live config / loaded modules | BLOCKED | Permission denied / unavailable without root; no bypass attempted |
