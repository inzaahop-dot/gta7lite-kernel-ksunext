# Samsung Galaxy Tab A7 Lite LTE — SM-T225 KernelSU Next

Read-only research and compile-validation project for Samsung Galaxy Tab A7 Lite LTE (`SM-T225`, `gta7lite`), firmware target `T225XXSBEYE4`, Android 14, MediaTek MT6765, Linux 4.19.191.

## Current status

**HOLD — NOT DEVICE-TESTED; NOT INSTALLATION-READY.**

The latest confirmed compile-only result is GitHub Actions [Build #328](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47626571333), completed successfully on 2026-12-06.

- Artifact: `t225-beye4-kernelsu-compile-only`
- Artifact SHA-256: `839dd872ffa9d8eccdfbc4887d8cc7e64caaa4c01e0e4de442db8ed5767d2f1d`
- Kernel image SHA-256: `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9`
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`

The recorded static checks passed: stock-config parity (six KSU-related differences, zero unexpected differences), exported-symbol/CRC comparison (12,601 exports; no missing symbols or shared CRC mismatches), nine ARM64 module ELF/vermagic checks, DTB/DTBO structure, embedded kernel-header archive normalization, and stock-control versus KernelSU section-content comparison.

Full report: [SM-T225 BEYE4 KernelSU Next final audit](docs/SM-T225-BEYE4-KSUNEXT-FINAL-AUDIT.md).

## Source provenance status

The workflow pins SHA-256 digests for the Samsung OSRC base archive and T225 device-specific DTS delta, verifies those digests, extracts both inputs, and checks for the expected `gta7lite_defconfig` and BEYE4 DTS target.

The separate OSRC metadata/provenance step was previously gated to a different branch and therefore skipped in Build #328. The gate has now been corrected to the active `work/t225-beye4-lld-validation` branch. Its output still needs to be collected in a subsequent manually initiated workflow run. Archive digest pins and expected target-file checks are useful integrity evidence, but do not by themselves prove an authenticated chain back to Samsung's official OSRC portal.

## Release gates

| Gate | Status |
|---|---|
| Compile and static audit | PASS |
| OSRC archive digest pins and target-file checks | PASS in Build #328 |
| OSRC metadata provenance record on active branch | Pending next workflow run |
| Pristine Samsung binary baseline equivalence | Not established |
| Full independent bit-for-bit reproducibility | Not established |
| Physical boot on exact SM-T225 firmware | Not tested |
| KernelSU runtime initialization | Not tested |
| Runtime module loading and peripheral validation | Not tested |
| Verified device-specific recovery/installation path | Not established |

## Safety and scope

CI produces compile-only evidence. It does not create or approve a flashable package, write device partitions, change the bootloader, or establish that a modified kernel will boot. Do not treat the current artifact as an installation image. Any future device validation requires independent technical review and a verified recovery path; compile success alone is insufficient.
