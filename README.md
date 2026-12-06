# Samsung Galaxy Tab A7 Lite LTE — SM-T225 KernelSU Next

Read-only research and compile-validation project for Samsung Galaxy Tab A7 Lite LTE (`SM-T225`, `gta7lite`), firmware target `T225XXSBEYE4`, Android 14, MediaTek MT6765, Linux 4.19.191.

## Current status

**HOLD — NOT DEVICE-TESTED; NOT INSTALLATION-READY.**

The latest confirmed compile-only result is GitHub Actions [Build #346](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47662096402), completed successfully on 2026-12-06. Builds #345 and #346 have matching primary kernel and Device Tree outputs; the inspected artifacts contain 215 files each, 208 identical and seven differing auxiliary evidence/log files.

- Artifact: `t225-beye4-kernelsu-compile-only` (Build #346; artifact ID `15993974464`, 47,125,215 bytes)
- Artifact ZIP SHA-256: `a92d6b7cfb1eddc8644309b9ce01c41f3179f3504ddbf2cc2dcedb2dd0e11a49`
- Kernel image SHA-256: `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9`
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`

Build #346 completed successfully. Its primary kernel and Device Tree outputs match Build #345; the repeat comparison is documented in C10. This does not establish physical-device boot or runtime behavior. Static checks passed: final linked `vmlinux` contains the expected KernelSU symbols; the separate stock-config control has `CONFIG_KSU=n`; the current KSU and stock-control `Module.symvers` files are byte-identical by SHA-256 across 12,601 exports; nine ARM64 module ELF/vermagic checks passed; and DTBO fragment/fixup structure is internally consistent. The stock vendor import audit supports 909/909 exact kernel-export CRC matches by transitive static evidence. None of this establishes device boot or runtime behavior.

Base DTB / board overlay architecture: [C9 reconciliation](docs/audits/C9-T225-BASE-DTB-OVERLAY-ARCHITECTURE.md). The recovered stock FDT resolved all 45 external overlay fixups (0 missing), and offline `fdtoverlay` application completed successfully. This is structural offline evidence only, not boot validation.  \nBuild #335 ABI reconciliation: [Stock vendor ABI and PMIC reconciliation](docs/build-reports/BUILD335_STOCK_VENDOR_ABI_RECONCILIATION.md).  
C8 stock FDT / DTBO / SIM EINT audit: [C8 intake and follow-up source audit](docs/audits/C8-T225-STOCK-BOOT-FDT-AND-BUILD-DTBO-INTAKE.md). The SIM1/SIM2 GPIO map is known (PIO 47/46), but the public OSRC scan found no direct C/H consumer of the modem EINT properties; their interrupt-parent interpretation remains unresolved.  
Build #333 detailed audit: [KernelSU ELF, stock ABI, and DTBO audit](docs/build-reports/BUILD333_KERNELSU_ELF_STOCK_ABI_DTBO_AUDIT.md).  
Repeat-build comparison: [Builds #328, #330, and #333 reproducibility report](docs/build-reports/BUILD328_330_333_REPRODUCIBILITY.md).  
Auxiliary evidence and MTK hardware review: [Build #333 auxiliary evidence and MTK hardware audit](docs/build-reports/BUILD333_AUXILIARY_EVIDENCE_AND_MTK_HARDWARE_AUDIT.md).  
Build #330 source-provenance addendum: [OSRC provenance and compile audit](docs/build-reports/BUILD330_OSRC_PROVENANCE_AND_COMPILE_AUDIT.md).

Consolidated release-gate matrix: [C10 — compile, ABI, DTB/DTBO, source provenance, and device-validation status](docs/audits/C10-T225-CONSOLIDATED-RELEASE-GATE.md).  
AVB / boot-chain evidence matrix: [C11 — PIT geometry, known metadata, and missing descriptor-chain evidence](docs/audits/C11-T225-AVB-BOOTCHAIN-EVIDENCE-MATRIX.md). It records Build #346 as the latest compile-only baseline and separates passed static checks from unresolved SIM EINT semantics and untested device/runtime gates. The carried-forward firmware blockers are significant: the nine generated `.ko` files overlap the audited ten-module stock vendor set only at `trace_mmstat.ko`, and the earlier candidate modified boot payload did not match the stock signed AVB boot descriptor. No verified signing/enrollment path, bootloader acceptance, or recovery route is established. Compile success does not resolve these issues.

## Source provenance status

Build #330 verified pinned SHA-256 digests for the Samsung OSRC base archive and T225 device-specific DTS delta, checked the expected target files after extraction, and collected the corresponding Archive.org metadata record.

This closes the missing metadata-collection step, **not** official-source authentication: Archive.org metadata is not a Samsung cryptographic signature or an authenticated chain to Samsung's official OSRC portal. See the Build #330 addendum for exact identifiers, sizes, hashes, and scope limitations.

## Release gates

| Gate | Status |
|---|---|
| Compile and static audit | PASS — Build #346 (primary outputs match #345) |
| Offline stock-FDT + DTBO fixup resolution and overlay application | PASS — 45/45 fixups; libfdt apply PASS (not boot validation) |
| SIM hot-plug GPIO mapping | PASS — SIM1 PIO 47; SIM2 PIO 46 |
| SIM modem EINT consumer / interrupt-parent interpretation | Not established — no direct public OSRC C/H consumer found |
| Pinned source archive SHA-256 and expected target-file checks | PASS — Build #330 |
| Archive.org OSRC metadata record collected | PASS — Build #330 |
| Authenticated chain to Samsung's official OSRC portal | Not established |
| Pristine Samsung binary baseline equivalence | Not established |
| Primary-output repeat-build identity | PASS — #345/#346 primary outputs match; full artifact/vmlinux reproducibility not established |
| Physical boot on exact SM-T225 firmware | Not tested |
| KernelSU runtime initialization | Not tested |
| Runtime module loading and peripheral validation | Not tested |
| Verified device-specific recovery/installation path | Not established |

## Safety and scope

CI produces compile-only evidence. It does not create or approve a flashable package, write device partitions, change the bootloader, or establish that a modified kernel will boot. The artifact is not an installation image. Any future device validation requires independent technical review and a verified recovery path; compile success alone is insufficient.
