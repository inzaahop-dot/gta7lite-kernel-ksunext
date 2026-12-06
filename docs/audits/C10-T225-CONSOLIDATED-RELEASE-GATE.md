# C10 — SM-T225 KernelSU Next consolidated release-gate matrix

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4, Android 14, MT6765, Linux 4.19.191  
Branch: `work/t225-beye4-lld-validation`  
Scope: consolidate existing compile, ABI, Device Tree, source-provenance, and device-validation evidence. No device-writing or installation activity.

## Executive status

**HOLD — compile and offline structural checks pass; physical-device boot and KernelSU runtime are not established.**

The latest compile-only workflow is Build #346. It completed successfully on commit `48650d173d359d6db8087c12e189bde95e51bd90`:

- Run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47662096402
- Artifact ID: `15993974464`
- Artifact size: 47,125,215 bytes
- Artifact digest: `sha256:a92d6b7cfb1eddc8644309b9ce01c41f3179f3504ddbf2cc2dcedb2dd0e11a49`
- Expiry: 2027-03-06.

Build #345 also completed successfully:
- Run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47657506700
- Artifact ID: `15992369103`
- Artifact size: 47,125,180 bytes
- Artifact digest: `sha256:9fa9ef5c2dd1f1b38a22a13e2ba2c89d17a678a0fbc2525570aff69d15fba670`.

The inspected #345/#346 ZIP comparison found 215 entries in each artifact, with 208 identical files and seven differing auxiliary evidence/log files. The primary kernel and Device Tree outputs have matching SHA-256 values across the two builds. This is repeat-build identity for those primary outputs, not proof of full artifact or full `vmlinux` reproducibility.

## Evidence matrix

| Area | Evidence | Status | Limit |
|---|---|---|---|
| Compile | Builds #345 and #346 completed successfully | PASS | Compile-only |
| Kernel release | `4.19.191-28847731-abT225XXSBEYE4` | PASS | Does not prove boot |
| KernelSU link integration | `CONFIG_KSU=y`; 260 defined `ksu_*` symbols, zero undefined in audited ELF; selected manual-hook symbols present | PASS | Static ELF evidence only |
| Stock ABI comparison | 12,601 exports; no missing stock exports, shared CRC mismatches, conflicting duplicate names, or KSU-only exports in audited comparison | PASS | Does not prove runtime module loading |
| Stock `module_layout` | Stock and KSU symtypes byte-identical in the audited control | PASS | Workflow-prepared control, not pristine independent Samsung rebuild |
| Kernel modules | Nine ARM64 modules; ELF and vermagic checks pass | PASS | Runtime loading not tested |
| Base DTB identity | Source-built MT6765 base DTB SHA-256 matches recovered stock FDT: `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52` | PASS | Identity of this extracted base file only |
| Overlay fixups | 45 external fixups resolved; zero missing | PASS | Symbol resolution is not semantic validation |
| Offline overlay application | `fdtoverlay` succeeded; merged output SHA-256 `ce36fdc9102c9359a567efd9114f787a502a42f0adfa693454574a3b4f896933` | PASS | Host-side libfdt only |
| Merged phandles | 332 defined, 332 unique in supplied scan | PASS | Not a complete runtime reference audit |
| SIM GPIO mapping | SIM1 PIO47; SIM2 PIO46 | PASS | GPIO map does not establish IRQ-parent semantics |
| SIM modem EINT semantics | Two-cell SIM interrupt tuples inherit a three-cell root sysirq parent; no direct C/H consumer found in 66,152 public OSRC text files | OPEN | Proprietary modem firmware/indirect consumers unavailable; do not guess an interrupt-parent fix |
| OSRC provenance | Pinned archive hashes and expected target-file checks recorded; Archive.org metadata collected | PARTIAL | No authenticated chain to Samsung official OSRC portal |
| Pristine binary baseline | Not established | OPEN | No independent pristine Samsung rebuild comparison |
| Physical boot | Not tested on exact SM-T225 / T225XXSBEYE4 | NOT TESTED | No bootability claim |
| KernelSU runtime | Not tested on tablet | NOT TESTED | No root/runtime claim |
| Runtime peripherals/modules | Not tested | NOT TESTED | No functionality claim |
| Verified recovery/installation path | Not established | OPEN | No installation-ready status |

## Important SIM EINT finding

The exact LTE overlay source includes the OT8 SIM definitions. SIM1 and SIM2 nodes contain two-cell `interrupts` properties and omit a local `interrupt-parent`. The base MT6765 root inherits `sysirq`, whose interrupt-cell count is three; the PIO controller uses two cells. This explains the two DTC warnings.

The whole public OSRC text scan found no direct C/H consumer of the SIM hot-plug labels or compatibles. That negative result does not cover proprietary modem firmware, binary consumers, or indirect property access. Nearby EINT nodes explicitly selecting PIO are not sufficient proof that the SIM nodes should do the same. **Do not change the SIM interrupt parent based only on the warning.**

Detailed evidence is in [C8](C8-T225-STOCK-BOOT-FDT-AND-BUILD-DTBO-INTAKE.md).

## Next work — no redundant rebuilds

1. Keep the SIM EINT semantic question documented as unresolved unless authoritative consumer evidence becomes available.
2. Preserve #346 as the latest compile-only baseline; do not rerun unchanged compilation just to obtain another green check.
3. If new source or configuration changes are proposed, require a narrowly scoped static review and compile-only CI comparison.
4. Keep device boot, KernelSU initialization, module loading, and peripheral behavior as separate unverified gates.

## Safety and release boundary

This repository's CI evidence is not an installation package. No boot image, recovery installer, or flashable archive is approved by this report. Compile success and offline DTB/DTBO application do not establish that the modified kernel will boot or operate correctly on the tablet.

**Final status: HOLD — strong compile/static evidence; device compatibility and runtime remain unverified.**
