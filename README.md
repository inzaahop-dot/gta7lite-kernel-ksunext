# Samsung Galaxy Tab A7 Lite LTE — SM-T225 KernelSU Next

Read-only research and compile-validation project for Samsung Galaxy Tab A7 Lite LTE (`SM-T225`, `gta7lite`), firmware target `T225XXSBEYE4`, Android 14, MediaTek MT6765, Linux 4.19.191.

## Current status

**HOLD — NOT DEVICE-TESTED; NOT INSTALLATION-READY.**

The latest confirmed compile-only result is GitHub Actions [Build #330](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47629544557), completed successfully on 2026-12-06.

- Artifact: `t225-beye4-kernelsu-compile-only`
- Artifact ID: `15980471267`
- Artifact SHA-256: `4d88e2b420bd9482f01b8d85b99034c2449d4ea0e087ccc8ec59a753b215a0cd`
- Kernel image SHA-256: `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9`
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`

All 35 listed CI steps completed successfully, including the previously skipped Archive.org OSRC metadata collection step. Static checks passed: stock-config parity (six KSU-related differences, zero unexpected differences), exported-symbol/CRC comparison (12,601 exports; no missing symbols or shared CRC mismatches), nine ARM64 module ELF/vermagic checks, DTB/DTBO structure, and embedded kernel-header archive normalization.

Build #330 addendum: [OSRC provenance and compile audit](docs/build-reports/BUILD330_OSRC_PROVENANCE_AND_COMPILE_AUDIT.md).  
Earlier detailed report: [SM-T225 BEYE4 KernelSU Next final audit](docs/SM-T225-BEYE4-KSUNEXT-FINAL-AUDIT.md).

## Source provenance status

Build #330 verified pinned SHA-256 digests for the Samsung OSRC base archive and T225 device-specific DTS delta, checked the expected target files after extraction, and collected the corresponding Archive.org metadata record.

This closes the missing metadata-collection step, **not** official-source authentication: Archive.org metadata is not a Samsung cryptographic signature or an authenticated chain to Samsung's official OSRC portal. See the Build #330 addendum for exact identifiers, sizes, hashes, and scope limitations.

## Release gates

| Gate | Status |
|---|---|
| Compile and static audit | PASS — Build #330 |
| Pinned source archive SHA-256 and expected target-file checks | PASS — Build #330 |
| Archive.org OSRC metadata record collected | PASS — Build #330 |
| Authenticated chain to Samsung's official OSRC portal | Not established |
| Pristine Samsung binary baseline equivalence | Not established |
| Full independent bit-for-bit reproducibility | Not established |
| Physical boot on exact SM-T225 firmware | Not tested |
| KernelSU runtime initialization | Not tested |
| Runtime module loading and peripheral validation | Not tested |
| Verified device-specific recovery/installation path | Not established |

## Safety and scope

CI produces compile-only evidence. It does not create or approve a flashable package, write device partitions, change the bootloader, or establish that a modified kernel will boot. The artifact is not an installation image. Any future device validation requires independent technical review and a verified recovery path; compile success alone is insufficient.
