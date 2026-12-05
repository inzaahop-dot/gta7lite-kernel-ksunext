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
