# SM-T225 read-only AVB evidence collector — 2026-12-03

## Purpose

This report records the read-only collector added for the SM-T225 LTE / T225XXSBEYE4 audit. Its purpose is to collect device-specific boot properties and partition capacity metadata without reading partition contents or modifying the tablet.

Collector:
- `tools/t225-readonly-boot-evidence.sh`
- Branch: `work/t225-beye4-lld-validation`
- CI test run #2: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47138496010
- Test commit: `1753275ede85f48eb23198503b1e61fe2156daa2`

## What it reads

1. An allowlist of Android properties using `getprop`, including model, build fingerprint, bootloader string, slot information, verified-boot state, flash-lock state, vbmeta device state, AVB version, and verity mode.
2. Selected by-name symlink entries for boot, vbmeta, recovery, DTBO, super, logical partitions, metadata, and userdata.
3. The sysfs block-device `size` value for each resolved block-device basename. Linux block sysfs reports this count in 512-byte sectors; the displayed byte estimate is sector count multiplied by 512.

It checks these common by-name paths:
- `/dev/block/by-name`
- `/dev/block/bootdevice/by-name`
- `/dev/block/platform/*/by-name`

Optional environment overrides (`T225_BY_NAME_ROOT` and `T225_SYS_BLOCK_ROOT`) exist for isolated tests. They do not change the default device paths.

The script does not read block-device contents, write partitions, change properties, invoke download/flash utilities, reboot, or alter settings.

## Automated validation

GitHub Actions run #2 completed successfully:
- POSIX shell syntax check: PASS
- Mocked Android property output: PASS
- Mock by-name symlink resolution: PASS
- 512-byte sector conversion (2,048 sectors -> 1,048,576 bytes): PASS
- Missing by-name directory handling: PASS

The mock fixture uses temporary files on the CI runner. No tablet was connected and no device operation occurred.

## Evidence still missing

No actual SM-T225 partition sizes or current boot properties have been collected by this script yet. Therefore:
- physical boot/vbmeta partition capacities remain unverified;
- the tablet's current AVB boot state has not been freshly re-read;
- Samsung bootloader acceptance of a modified KernelSU image remains unproven.

AOSP documents that `/dev/block/by-name` symlinks are established through device-specific boot-device configuration and ueventd. The collector checks common paths but deliberately reports unavailable data rather than attempting privileged workarounds: https://source.android.com/docs/core/ota/dynamic_partitions/implement

## Release status

**HOLD — compile-only artifact #289 remains the latest validated kernel build. No boot image is authenticated or approved for flashing.** The collector provides the next safe evidence step; it does not change the AVB trust decision.


## Test-fixture correction

The first dedicated CI attempt (#1, run ID `47138370542`) passed shell syntax validation but failed the mocked partition-size step because the mock symlink target basename did not match the fake sysfs directory name. This was a test-fixture mismatch, not a device result. The fixture was corrected to model a `/dev/sda36` node and matching `/sys/class/block/sda36/size`.

The repeat run #2 (`47138496010`) passed both mocked-data tests and the missing-directory test. The collector itself was not changed between those test attempts; the correction was to the CI fixture.


## External PIT catalog lead — not accepted as device evidence

A public third-party PIT catalog lists `GTA7LITE_EUR_OPEN.pit` under model SM-T225: https://www.full-repair-firmware.com/p/pit-files.html

This is only a lead. The PIT binary itself was not downloaded, its hash and internal partition records were not validated, and the catalog does not establish that this file matches the tablet's current SKZ / T225XXSBEYE4 firmware. No partition capacity is inferred from that listing and it is not used to approve a boot image. The device's own read-only sysfs partition sizes remain the preferred evidence.


## Previously supplied firmware evidence — recovered from the earlier conversation (2026-11-30)

Correction to the statement above that the tablet is needed to obtain all partition-capacity evidence: the user had already supplied the extracted dynamic-partition data in the earlier conversation. This evidence must be reused; do not ask the user to upload `super.img` or the extracted logical images again.

Recorded user-supplied values:
- `super.raw.img`: 6,094,323,712 bytes
- `super.img`: 5,850,821,896 bytes
- `super-parts/system.img`: 3,591,131,136 bytes
- `super-parts/product.img`: 1,378,484,224 bytes
- `super-parts/vendor.img`: 636,776,448 bytes
- `super-parts/system_ext.img`: 274,407,424 bytes
- `super-parts/odm.img`: approximately 4.2 MiB

The user also supplied filesystem-identification output for the five extracted logical images (odm, product, system, system_ext, vendor): Linux rev 1.0 ext2 filesystem data with extents and large/huge-file features. This is the filesystem signature reported by the identification tool; it is not, by itself, a claim that the mounted Android filesystems are configured as ext2 at runtime.

Previously supplied download inventory included:
- `super.img` (~5.5G) and `super.img.lz4` (~3.5G)
- `boot.img` (~32M) and `boot.img.lz4` (~17M)
- `vendor.img` (~608M) and a `vendor/` directory

Previously shared extracted-image SHA-256 prefixes/suffixes:
- odm: `eee0fc9a…eb89974`
- product: `2ce942cb…11d600`
- system: `b6fefb3b…f759a`
- system_ext: `76fb68f8…7c8c`
- vendor: `a8300341…b261f`

Interpretation and limits:
- These values establish the already-reported size of the dynamic `super` container and its extracted logical images. They are relevant to the super/dynamic-partition audit.
- They do **not** establish the physical capacity of the separate boot or vbmeta partitions. The `super` container size must not be used as a proxy for boot/vbmeta capacity.
- The user had also supplied `boot.img` and `boot.img.lz4` earlier; the stock boot image structure and AVB descriptor were audited in the existing boot/AVB reports.
- Prior Odin4 source review established a PIT recovery entry capacity of 75,776 × 512 = 38,797,312 bytes, exactly matching the recovery image. That is evidence for the recovery entry only, not for boot or vbmeta.
- The currently retrieved conversation context does not contain the full boot/vbmeta PIT entry records or their exact physical capacities. Do not state that no firmware/PIT evidence was supplied; state narrowly that boot/vbmeta capacity remains unproven from the evidence currently retrievable.

Accordingly, no further upload of the already supplied `super` files or boot image is requested. The next step is to reconcile these recorded values with the existing firmware/PIT audit artifacts and identify whether the boot/vbmeta PIT entries were captured in a prior report.


## Correction — the user's own Download.7z already contains the PIT

The earlier repository inventory `docs/build-reports/run-46710910687-stock-vendor-archive-inventory.md` explicitly lists `GTA7LITE_EUR_OPEN.pit` inside the CSC TAR.MD5 member of the user's already supplied `Download.7z`. Therefore the PIT was already provided; the external catalog entry is only corroboration and is not the source we need to use.

The current working limitation is narrower: the archive member inventory was recorded, but the exact PIT partition-entry table was not included in that report. The PIT binary has not yet been parsed in this run. Do not ask the user to upload `Download.7z` again.

Added `tools/samsung-pit-audit.py`, which accepts either:
- the extracted raw `.pit` file; or
- the already supplied `Download.7z`, extracting only the CSC TAR.MD5 and the PIT member read-only (requires `7z` / `7zz` on PATH).

The parser decodes the 28-byte header and 132-byte partition records, lists every partition, and reports BOOT/VBMETA entries and calculated capacities. Its V2 capacity calculation clearly labels the 512-byte block-unit assumption; do not rely on that estimate unless the exact table's layout and unit convention are confirmed. The script does not use Odin, connect to a device, write partitions, or change firmware.

Automated synthetic fixtures are added for PIT V1 and V2 parsing, capacity arithmetic, and invalid-magic rejection. Passing these tests validates parser logic against synthetic samples only; the user's actual PIT results still need to be recorded separately.

Reference for the Samsung PIT structure and the 28-byte/132-byte record layout: Heimdall libpit source, https://github.com/Benjamin-Dobell/Heimdall/blob/master/libpit/source/libpit.cpp and https://github.com/Benjamin-Dobell/Heimdall/blob/master/libpit/source/libpit.h.

**Evidence boundary:** we know the correct PIT filename exists in the user's CSC archive. We do not yet claim the exact BOOT or VBMETA capacities until that exact binary has been parsed and its values recorded.


## PIT parser CI result — run #5

The parser syntax issue caught by run #4 was corrected in commit `12f811e2de26d4fc2f67868c9b0644a357df0bf5`.

Dedicated lightweight workflow run #5:
- Run ID: `47143449528`
- URL: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47143449528
- Result: **success**
- POSIX shell checks: PASS
- Read-only partition metadata mock tests: PASS
- Boot-v2 capacity arithmetic checks: PASS
- PIT parser `py_compile`: PASS
- Synthetic PIT V1 and V2 parsing, capacity math, invalid-magic rejection: PASS

The successful run validates the parser against synthetic PIT records. The actual PIT inside the previously supplied `Download.7z` has not yet been parsed, so its real BOOT/VBMETA record sizes are not stated here. No full kernel build is required for these checks, and no tablet/device operation occurred.


## Latest build status correction — run #298

The earlier statement that build #289 was the latest validated kernel build is superseded. Build #298 completed successfully on 2026-12-03:
- Run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47138496179
- Artifact ID: `15745864108`; artifact remains compile-only.
- Kernel `Image.gz` SHA-256: `09a956bd43f33ad8368520254b1319fe05952cc5238ffd9d00a2a9effba471a7`.
- Static image, kernel release, ABI, module preflight, and DTBO checks passed.
- No boot image was generated and no tablet operation occurred.

The exact PIT is still known to be present in the already supplied `Download.7z`; do not request another upload. Its exact BOOT/VBMETA entries have not yet been added to the report. Synthetic parser tests do not substitute for parsing that original PIT binary.
