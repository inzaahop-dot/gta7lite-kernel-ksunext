# Samsung Galaxy Tab A7 Lite LTE — SM-T225 KernelSU Next

Read-only research and compile-validation project for Samsung Galaxy Tab A7 Lite LTE (`SM-T225`, `gta7lite`), firmware target `T225XXSBEYE4`, Android 14, MediaTek MT6765, Linux 4.19.191.

## Current status

**HOLD — NOT DEVICE-TESTED; NOT INSTALLATION-READY.**

The latest confirmed compile-only result is GitHub Actions [Build #333](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47639084018), completed successfully on 2026-12-06.

- Artifact: `t225-beye4-kernelsu-compile-only`
- Artifact ID: `15983764441`
- Artifact size: `46,948,288` bytes
- Artifact SHA-256: `7060e521aef586fb7f300fc383c39c67f760f9f160419a5e63bb611d55c95151`
- Kernel image SHA-256: `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9`
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`

Build #333 completed successfully. Static checks passed: final linked `vmlinux` contains 260 defined `ksu_*` symbols and zero unresolved `ksu_*` references; all seven selected manual-hook symbols are visible; the separate stock-config control has `CONFIG_KSU=n`; stock-vs-KSU ABI comparison found 12,601 exports with no missing symbols or shared CRC mismatches; nine ARM64 module ELF/vermagic checks passed; and DTBO fragment/fixup structure is internally consistent.

Build #333 detailed audit: [KernelSU ELF, stock ABI, and DTBO audit](docs/build-reports/BUILD333_KERNELSU_ELF_STOCK_ABI_DTBO_AUDIT.md).  
Repeat-build comparison: [Builds #328, #330, and #333 reproducibility report](docs/build-reports/BUILD328_330_333_REPRODUCIBILITY.md).  
Auxiliary evidence and MTK hardware review: [Build #333 auxiliary evidence and MTK hardware audit](docs/build-reports/BUILD333_AUXILIARY_EVIDENCE_AND_MTK_HARDWARE_AUDIT.md).  
Build #330 source-provenance addendum: [OSRC provenance and compile audit](docs/build-reports/BUILD330_OSRC_PROVENANCE_AND_COMPILE_AUDIT.md).

## Source provenance status

Build #330 verified pinned SHA-256 digests for the Samsung OSRC base archive and T225 device-specific DTS delta, checked the expected target files after extraction, and collected the corresponding Archive.org metadata record.

This closes the missing metadata-collection step, **not** official-source authentication: Archive.org metadata is not a Samsung cryptographic signature or an authenticated chain to Samsung's official OSRC portal. See the Build #330 addendum for exact identifiers, sizes, hashes, and scope limitations.

## Release gates

| Gate | Status |
|---|---|
| Compile and static audit | PASS — Build #333 |
| Pinned source archive SHA-256 and expected target-file checks | PASS — Build #330 |
| Archive.org OSRC metadata record collected | PASS — Build #330 |
| Authenticated chain to Samsung's official OSRC portal | Not established |
| Pristine Samsung binary baseline equivalence | Not established |
| Primary-output repeat-build identity across #328/#330/#333 | PASS — full artifact/vmlinux reproducibility not established |
| Physical boot on exact SM-T225 firmware | Not tested |
| KernelSU runtime initialization | Not tested |
| Runtime module loading and peripheral validation | Not tested |
| Verified device-specific recovery/installation path | Not established |

## Safety and scope

CI produces compile-only evidence. It does not create or approve a flashable package, write device partitions, change the bootloader, or establish that a modified kernel will boot. The artifact is not an installation image. Any future device validation requires independent technical review and a verified recovery path; compile success alone is insufficient.
