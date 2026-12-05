# SM-T225 boot-chain input inventory — 2026-12-05

## Purpose and disposition

Read-only inventory of the stock boot-chain images extracted from the supplied firmware archive, reconciled with the already recorded PIT geometry and Build #313 post-build report.

**Result: PARTIAL INPUT COVERAGE. HOLD — DO NOT FLASH.**

This report records which exact stock image files are available and which partition inputs remain absent. It does not claim a fresh cryptographic AVB verification, a modified-image signing path, or Samsung bootloader acceptance.

## Supplied stock image files

The following files were present in the extracted archive at `/mnt/data/Alarms_extracted` and their SHA-256 values were calculated from those exact files:

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `boot.img` | 33,554,432 | `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` |
| `recovery.img` | 38,797,312 | `bffdd1b205669d85f638077c52047540c9861d1e45d4c096b6b386b544c34f45` |
| `dtbo.img` | 41,632 | `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db` |
| `vbmeta.img` | 7,424 | `dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852` |
| `vbmeta_system.img` | 3,648 | `dcda0e08aefd2ff2789a3bfb0b7b7486344da79864fbc5741a5d334b792fef8b` |

The boot and recovery images are Android boot image header v2, page size 2,048 bytes. They contain the same stock compressed kernel and same base DTB; their ramdisks differ. The recovery image embeds the DTBO payload, which was previously compared with the separate supplied `dtbo.img`.

## PIT geometry cross-reference

The actual supplied PIT audit records:

| Partition | PIT capacity |
|---|---:|
| `boot` | 33,554,432 bytes (32 MiB) |
| `recovery` | 38,797,312 bytes (37 MiB) |
| `vbmeta` | 65,536 bytes (64 KiB) |
| `vbmeta_system` | 65,536 bytes (64 KiB) |
| `vbmeta_vendor` | 65,536 bytes (64 KiB) |
| `super` | 6,094,323,712 bytes |

The supplied `super.raw.img` was unpacked by the user in Termux. Its reported size and extracted dynamic partitions are consistent with the previously recorded SUPER geometry. The extracted `vendor.img` SHA-256 matches the previously recorded vendor image hash. The current report does not repeat the vendor contents audit.

## AVB evidence already recorded

The Build #313 post-build report records that the earlier stock-firmware AVB audit matched the supplied stock vbmeta root-hash descriptors against their corresponding supplied stock inputs, including stock boot. This is a stock-baseline result only.

The same report explicitly separates that baseline from a modified KernelSU image:
- Build #313 did not produce a candidate boot image.
- No candidate modified-boot AVB authentication was run.
- Replacing the stock kernel changes bytes covered by the stock boot descriptor.
- No Samsung signing key or device-confirmed custom-key enrollment path is recorded.

The earlier descriptor inventory recorded hash descriptors for boot/recovery and hashtree coverage for dynamic partitions including vendor. Those records must not be interpreted as permission to substitute modified bytes.

## Missing input / unresolved relation

The PIT contains a separate `vbmeta_vendor` partition (64 KiB), but no standalone `vbmeta_vendor.img` was present in the extracted image set listed above. The available set contains `vbmeta.img` and `vbmeta_system.img` only. The user subsequently checked the AP firmware archive as well and reported that it also contains no `vbmeta_vendor` payload. This second absence is recorded as a user-reported archive check; no new archive hash or independent member listing is claimed here.

Therefore the exact contents and relationship of the `vbmeta_vendor` partition cannot be independently reconciled from the supplied image set or the reported AP archive inspection. Its PIT location and capacity are known; its actual partition payload and any chain/descriptor details specific to that payload are not established here.

No conclusion is drawn that the missing image is absent from the device, empty, or unnecessary. It is simply not available in the inspected/reported firmware files.

## Gate status

| Gate | Status | Reason |
|---|---|---|
| Stock boot / recovery / DTBO / vbmeta / vbmeta_system inputs | INVENTORIED | Exact sizes and SHA-256 values recorded above. |
| PIT geometry for boot chain partitions | PASS WITH SCOPE LIMIT | Based on actual PIT parse; geometry is not AVB authentication. |
| Stock AVB baseline | PREVIOUSLY REPORTED PASS | As recorded by the Build #313 post-build audit; not re-presented as a new verification here. |
| vbmeta_vendor payload inventory | INCOMPLETE | PIT entry exists; standalone image was not supplied in the inspected archive. |
| Modified KernelSU boot authentication | NOT RUN / BLOCKED | No candidate boot image or legitimate signing path is established. |
| Samsung bootloader acceptance | NOT TESTED | No device-side acceptance evidence. |

## Scope

This is a read-only file and evidence inventory. No device partition was read or written. No flashing, bootloader operation, verification bypass, or runtime test was performed.

**Disposition remains HOLD — DO NOT FLASH.**


## AVB descriptor reconciliation from the earlier offline validation report

The repository's earlier `docs/build-reports/SM-T225-offline-validation-matrix.md` records the following selected checks on the supplied stock firmware inputs:

| Check | Recorded result | Scope |
|---|---|---|
| `vbmeta.img` AVB 1.0 header and SHA256_RSA4096 signature | PASS against the public key embedded in that vbmeta image | Self-consistency of the image/signature; does not establish that the embedded key chains to a Samsung-trusted root. |
| `vbmeta_system.img` AVB 1.0 header and SHA256_RSA4096 signature | PASS against the public key embedded in that vbmeta image | Same trust limitation. |
| Primary vbmeta `boot` hash descriptor | PASS | Salted SHA-256 matched the first 17,734,160 bytes of the supplied stock boot image. |
| Primary vbmeta `recovery` hash descriptor | PASS | Salted SHA-256 matched the first 29,616,656 bytes of the supplied stock recovery image. |
| System/vendor hashtree descriptors | NOT VERIFIED | The earlier report explicitly says the corresponding logical partition images were not included in `cfg.7z`. Descriptor presence must not be presented as successful hashtree verification. |
| `vbmeta_vendor` partition payload | MISSING | The PIT entry is known, but no standalone payload was found in the extracted image set or, per the user's later check, in the AP archive. |

This reconciles two distinct statements in earlier reports: the five root hash descriptors listed in the older AVB gate are not the same thing as hashtree descriptors for dynamic partitions. A descriptor can be present in metadata without its target image having been supplied and verified.

### Current evidence boundary

1. Stock boot and recovery descriptor checks are recorded as PASS for the earlier supplied stock inputs.
2. The two vbmeta images' signatures were checked against their own embedded public keys; this is not proof of Samsung trust-chain acceptance.
3. System/vendor hashtree verification remains unperformed in the cited offline report.
4. The actual `vbmeta_vendor` partition contents remain unavailable in the files inspected/reported so far.
5. None of these stock-baseline checks authenticates a modified KernelSU boot image. Build #313 produced no candidate boot image and no candidate AVB verification was run.

No new AVB cryptographic computation was performed during this documentation update; the table above is a source reconciliation of previously recorded results.


## Next read-only evidence step

The repository already contains [`tools/t225-readonly-boot-evidence.sh`](../../tools/t225-readonly-boot-evidence.sh). Its inspected implementation reads only selected `getprop` values, by-name partition symlink targets, and sysfs partition sector counts. It does not read partition contents or write/change device state.

If the tablet is available, this collector can establish which boot/vbmeta partition names and sizes are exposed to the ordinary shell, and capture the boot-state properties the OS exposes. Permission-denied or unavailable entries are reported as unavailable; they must not be bypassed.

This is metadata collection only. It cannot reveal the missing `vbmeta_vendor` payload, verify hashtree data, prove Samsung's trust policy, or authenticate a modified KernelSU image.


## On-device read-only evidence (2026-12-05)

The user ran the repository's read-only collector on the SM-T225. Reported values:

| Property | Device result |
|---|---|
| Model | `SM-T225` |
| Build fingerprint | `samsung/gta7litexx/gta7lite:14/UP1A.231005.007/T225XXSBEYE4:user/release-keys` |
| Android release | `14` |
| Bootloader | `T225XXSBEYE4` |
| Kernel release | `4.19.191-28847731-abT225XXSBEYE4` |
| AVB version property | `1.2` |
| Verified Boot state | `orange` |
| Flash locked property | `0` |
| Slot properties | `ro.boot.slot_suffix` and `ro.boot.slot` empty/unavailable |

The collector resolved these by-name nodes:

| Partition | Block node |
|---|---|
| boot | `/dev/block/mmcblk0p38` |
| vbmeta | `/dev/block/mmcblk0p14` |
| vbmeta_system | `/dev/block/mmcblk0p40` |
| recovery | `/dev/block/mmcblk0p39` |
| dtbo | `/dev/block/mmcblk0p13` |
| super | `/dev/block/mmcblk0p45` |
| metadata | `/dev/block/mmcblk0p27` |
| userdata | `/dev/block/mmcblk0p51` |

The run did not obtain sizes: the collector's selected sysfs size paths were unavailable. This is not evidence that the partitions are missing, nor does the block-node mapping alone prove partition contents or AVB verification. The collector version used in that run did not include `vbmeta_vendor` in its lookup list, so that run says nothing about whether a by-name `vbmeta_vendor` node exists.

The collector was subsequently updated in commit history to include `vbmeta_vendor` names and to try the read-only `blockdev --getsize64` metadata query when sysfs size is unavailable. The updated collector has not yet been run on the tablet. It still does not read partition contents or alter device state.


## Follow-up on-device evidence — 2026-12-05 23:54 MSK

The user reran the verified repository collector from the current branch on the SM-T225. The report confirms the following by-name mapping:

| Partition | Block node |
|---|---|
| boot | `/dev/block/mmcblk0p38` |
| vbmeta | `/dev/block/mmcblk0p14` |
| vbmeta_system | `/dev/block/mmcblk0p40` |
| **vbmeta_vendor** | **`/dev/block/mmcblk0p41`** |
| recovery | `/dev/block/mmcblk0p39` |
| dtbo | `/dev/block/mmcblk0p13` |
| super | `/dev/block/mmcblk0p45` |
| metadata | `/dev/block/mmcblk0p27` |
| userdata | `/dev/block/mmcblk0p51` |

This establishes that the ordinary-shell by-name directory exposes a `vbmeta_vendor` symlink resolving to `/dev/block/mmcblk0p41`. It resolves the earlier uncertainty about whether that named partition node is exposed on this device.

All reported size lookups remained unavailable: the selected sysfs size paths were unavailable and `blockdev --getsize64` was denied or unavailable. The 64 KiB capacity recorded in the PIT audit remains PIT-derived geometry; it was not independently measured from the live block node in this collection.

The collector did not read any partition contents. Therefore this evidence does **not** reveal the contents of `vbmeta_vendor`, verify its AVB header/signature/descriptors, or establish its relationship to the primary vbmeta chain. It also does not change the earlier finding that no standalone `vbmeta_vendor.img` was present in the inspected archive set.

The run again reported Android 14 / `T225XXSBEYE4`, kernel `4.19.191-28847731-abT225XXSBEYE4`, AVB property `1.2`, Verified Boot state `orange`, `ro.boot.flash.locked=0`, and empty/unavailable slot properties. These are OS-exposed properties, not an independent bootloader-policy test.

### Updated interpretation

- `vbmeta_vendor` by-name node: **CONFIRMED PRESENT** (`/dev/block/mmcblk0p41`).
- PIT capacity for `vbmeta_vendor`: **64 KiB, PIT-derived**.
- Live partition size: **NOT OBSERVED** (permission/path limitation).
- Live partition contents and AVB validation: **NOT READ / NOT VERIFIED**.
- Standalone firmware payload: **NOT FOUND in the previously inspected input set**.
- Modified KernelSU image authentication and Samsung bootloader acceptance: **NOT TESTED**.

This addendum supersedes the earlier statement that the collector had not yet checked `vbmeta_vendor`. The overall release disposition remains **HOLD — DO NOT FLASH**.


## AVB chain model review — 2026-12-05

### What the generic AVB documentation establishes

The upstream Android Verified Boot 2.0 documentation defines a VBMeta structure containing signed descriptors. A top-level `vbmeta` may directly contain image hash / hashtree descriptors and may also delegate verification authority through chain-partition descriptors. A chained vbmeta image is verified using the public key delegated by its parent descriptor. The AVB format permits several layouts; the partition name alone does not establish which layout a device uses.

The AOSP dynamic-partitions implementation documentation explicitly describes `vbmeta_system` and `vbmeta_vendor` as optional chained partitions for devices whose verified system/vendor partitions are logical partitions inside `super`. A device may use one, both, or neither. This is a generic Android implementation example, not evidence that the SM-T225 uses both chains or that its vendor chain has any particular descriptor contents.

### T225-specific facts established so far

- The supplied PIT contains separate `vbmeta`, `vbmeta_system`, and `vbmeta_vendor` entries, each 65,536 bytes.
- The live SM-T225 by-name directory exposes `vbmeta` at `/dev/block/mmcblk0p14`, `vbmeta_system` at `/dev/block/mmcblk0p40`, and `vbmeta_vendor` at `/dev/block/mmcblk0p41`.
- The supplied archive set included standalone `vbmeta.img` and `vbmeta_system.img`, but no standalone `vbmeta_vendor.img`.
- Earlier recorded checks self-verified the signatures of the supplied `vbmeta.img` and `vbmeta_system.img` against their own embedded public keys. This does not prove that the top-level key is trusted by Samsung's boot chain.
- Earlier recorded root-vbmeta descriptors matched stock boot and recovery inputs. System/vendor hashtree verification was not performed in the cited report because the corresponding logical images were not in that input set.
- Live partition sizes and live partition contents remain unavailable / unread.

### What cannot yet be concluded

The presence of a PIT entry and live by-name node does **not** prove that `vbmeta_vendor` is a chained vbmeta image, what public key it contains, what partitions it describes, whether its VBMeta structure is at the beginning or at a footer, or whether the parent `vbmeta` contains a chain descriptor pointing to it. Likewise, the existence of `vbmeta_system` does not by itself prove the exact descriptor ownership of system, system_ext, product, or odm.

No exact T225 chain graph is asserted in this report. Establishing it requires an authorized stock `vbmeta_vendor` payload or an authoritative Samsung build configuration / manifest that names the AVB chain variables and keys. No device partition reads are requested or performed.

### Evidence-backed next task

Inspect the pinned Samsung OSRC source tree and build configuration already used by the repository for AVB-related declarations, especially `BOARD_AVB_VBMETA_SYSTEM`, `BOARD_AVB_VBMETA_VENDOR`, `BOARD_AVB_MAKE_VBMETA_IMAGE_ARGS`, and any device-specific AVB key / rollback-index settings. Record exact file paths and line references. If the public OSRC package does not contain these declarations, mark the chain topology unresolved rather than inferring it from partition names.

References:
- AOSP AVB 2.0 format and chain-partition description: https://android.googlesource.com/platform/external/avb/+/android17-release/README.md
- AOSP dynamic-partitions AVB configuration example: https://source.android.com/docs/core/ota/dynamic_partitions/implement

This is a documentation/source-review task only. No signing, image construction, verification bypass, partition access, or device operation is authorized by this audit.


## Samsung OSRC platform AVB configuration audit — workflow added 2026-12-05

A gap was identified in the earlier OSRC source-tree audit: it assembles and inspects the Samsung kernel source archive, while the separate source-preflight only lists the nested `Platform.tar.gz` members. Neither existing report established whether device-specific AVB build declarations were present in the platform source.

A new read-only GitHub Actions workflow was added:

- `.github/workflows/t225-avb-source-audit.yml`
- Intended branch: `work/t225-beye4-lld-validation`
- Workflow commit: `cb7c90cf058cd813b4e21530cade42e2a731a755`
- Workflow name: `T225 BEYE4 AVB source configuration audit`

The workflow downloads the already pinned Samsung OSRC 13155 T220 base archive and T225 BEYE4 kernel/DTS delta, verifies their pinned SHA-256 values, lists the nested Platform archive, and selectively extracts candidate build-configuration files whose paths match device/vendor/AVB naming patterns. It searches those selected files for AVB declarations, vbmeta references, key settings, and rollback-index settings. It also records candidate configuration paths in the T225 delta.

The workflow is deliberately source-inspection-only: it does not execute archive-provided scripts or makefiles, compile a kernel, build an image, sign, publish, access a device partition, or operate the tablet.

**Execution status:** workflow definition committed; no completed run artifact has yet been inspected in this audit. Therefore no T225-specific AVB declarations have been confirmed or ruled out. The exact AVB chain remains unresolved until the workflow artifact is reviewed. An empty match file will be treated only as “no matches in selected candidate files,” not proof of global absence.

The next evidence step is to inspect the Actions run artifact `t225-beye4-avb-source-audit`, review the selected path list and exact matching source lines, then update the chain graph only where source evidence supports it.
