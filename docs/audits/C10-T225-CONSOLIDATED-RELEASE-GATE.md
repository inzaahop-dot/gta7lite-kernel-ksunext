# C10 — SM-T225 KernelSU Next consolidated release-gate matrix

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225 / gta7lite), firmware T225XXSBEYE4, Android 14, MT6765, Linux 4.19.191  
Branch: `work/t225-beye4-lld-validation`  
Scope: consolidate existing compile, ABI, Device Tree, source-provenance, and device-validation evidence. No device-writing or installation activity.

## Executive status

**HOLD — compile and offline structural checks pass; physical-device boot and KernelSU runtime are not established.**

The latest compile-only workflow is Build #350. It completed successfully on commit `733a3a6008bb43b3297a422a54f5b2abf3a02de9`:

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

The inspected #345/#346 ZIP comparison found 215 entries in each artifact, with 208 identical files and seven differing auxiliary evidence/log files. A later compile-only Run #349 (run `47666649017`, commit `101275830e9f3302f5cc07734a2703e01adf0c36`) independently records the same full `source/out/vmlinux` SHA-256 as #346: `7b177f60a06b86b10a144b90ce8b21febd5af8f6958796c006c9baa7897d18ae`. It also records identical KernelSU symbol-list evidence and identical `Image.gz`, DTB, and `Module.symvers` hashes. The #346 and #349 ZIP digests differ; see [C17](C17-BUILD346-RUN349-VMLINUX-REPRODUCIBILITY.md) for the exact comparison scope.

## Build #350 update\n\n[C22 — Build #350 stock-control and KernelSU comparison](C22-BUILD350-STOCK-CONTROL-AND-KSU-COMPARISON.md) records the successful paired build, six KSU-only normalized config differences, identical 12,601-export `Module.symvers` hashes, primary-output reproduction of #346/#349, and the remaining MT6359 duplicate-export warnings. The stock control is workflow-prepared, not a pristine Samsung rebuild.\n\n## Evidence matrix

| Area | Evidence | Status | Limit |
|---|---|---|---|
| Compile | Builds #345, #346, #349 and #350 completed successfully | PASS | Compile-only; #350 includes stock-control comparison |
| Kernel release | `4.19.191-28847731-abT225XXSBEYE4` | PASS | Does not prove boot |
| KernelSU link integration | `CONFIG_KSU=y`; 260 defined `ksu_*` symbols, zero undefined; selected manual-hook symbols present; same `vmlinux` SHA in #346/#349 | PASS | Static ELF evidence only; see C16/C17 |
| Stock ABI comparison | #350 stock-control and KSU builds: 12,601 exports each; identical Module.symvers SHA-256; no missing exports or shared CRC mismatches | PASS | Workflow-prepared source tree; does not prove runtime module loading |
| Stock `module_layout` | Stock and KSU symtypes byte-identical in the audited control | PASS | Workflow-prepared control, not pristine independent Samsung rebuild |
| Kernel modules | Nine ARM64 modules; ELF and vermagic checks pass; three duplicate-export warnings persist for MT6359 modules | PARTIAL / EXCLUDE MT6359 | Runtime loading not tested; only one overlaps stock vendor set; see C22 |
| Base DTB identity | Source-built MT6765 base DTB SHA-256 matches recovered stock FDT: `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52` | PASS | Identity of this extracted base file only |
| Overlay fixups | 45 external fixups resolved; zero missing | PASS | Symbol resolution is not semantic validation |
| Offline overlay application | `fdtoverlay` succeeded; merged output SHA-256 `ce36fdc9102c9359a567efd9114f787a502a42f0adfa693454574a3b4f896933` | PASS | Host-side libfdt only |
| Merged phandles | 332 defined, 332 unique in supplied scan | PASS | Not a complete runtime reference audit |
| SIM GPIO mapping | SIM1 PIO47; SIM2 PIO46 | PASS | GPIO map does not establish IRQ-parent semantics |
| SIM modem EINT semantics | Two-cell SIM interrupt tuples inherit a three-cell root sysirq parent; no direct C/H consumer found in 66,152 public OSRC text files | OPEN | Proprietary modem firmware/indirect consumers unavailable; do not guess an interrupt-parent fix |
| OSRC provenance | Pinned archive hashes and expected target-file checks recorded; Archive.org metadata collected | PARTIAL | No authenticated chain to Samsung official OSRC portal |
| Pristine binary baseline | Not established | OPEN | No independent pristine Samsung rebuild comparison |
| RELR config/tool capability | Stock `CONFIG_TOOLS_SUPPORT_RELR=y`; build config option absent; pinned LLVM probe passes while default tools fail | OPEN | Tool-detection/config parity remains unresolved; no evidence actual RELR packing is enabled; see C18-C21 |
| MT6359 duplicate-export modules | Three duplicate export warnings; both MT6359 modules absent from inspected stock vendor module directory and `modules.load` | EXCLUDE FROM DEPLOYMENT | Samsung loader rejects duplicate export names if requested; see C7/C18 |
| Physical boot | Not tested on exact SM-T225 / T225XXSBEYE4 | NOT TESTED | No bootability claim |
| KernelSU runtime | Not tested on tablet | NOT TESTED | No root/runtime claim |
| Runtime peripherals/modules | Not tested | NOT TESTED | No functionality claim |
| Verified recovery/installation path | Not established | OPEN | No installation-ready status |

## Important SIM EINT finding

The exact LTE overlay source includes the OT8 SIM definitions. SIM1 and SIM2 nodes contain two-cell `interrupts` properties and omit a local `interrupt-parent`. The base MT6765 root inherits `sysirq`, whose interrupt-cell count is three; the PIO controller uses two cells. This explains the two DTC warnings.

The whole public OSRC text scan found no direct C/H consumer of the SIM hot-plug labels or compatibles. That negative result does not cover proprietary modem firmware, binary consumers, or indirect property access. Nearby EINT nodes explicitly selecting PIO are not sufficient proof that the SIM nodes should do the same. **Do not change the SIM interrupt parent based only on the warning.**

Detailed evidence is in [C8](C8-T225-STOCK-BOOT-FDT-AND-BUILD-DTBO-INTAKE.md).

## Updated static audit links

- [C15 — exact Build #346 module inventory](C15-BUILD346-EXACT-MODULE-INVENTORY.md): exact nine generated modules and stock-vendor overlap.
- [C16 — KernelSU Next source and ELF provenance](C16-KERNELSU-NEXT-SOURCE-AND-ELF-PROVENANCE.md): source/UAPI pin and linked-ELF evidence.
- [C17 — Build #346 / Run #349 vmlinux reproducibility](C17-BUILD346-RUN349-VMLINUX-REPRODUCIBILITY.md): exact `vmlinux` SHA-256 match.
- [C18 — RELR and PMIC duplicate-export triage](C18-RELR-PMIC-DUPLICATE-EXPORT-TRIAGE.md): unresolved config delta and safe exclusion of non-stock MT6359 modules.

## Next work — no redundant rebuilds

1. Keep the SIM EINT semantic question documented as unresolved unless authoritative consumer evidence becomes available.
2. Preserve #346 as the full artifact baseline and #349 as an independent exact-`vmlinux` reproduction; do not rerun unchanged compilation just to obtain another green check.
3. If new source or configuration changes are proposed, require a narrowly scoped static review and compile-only CI comparison.
4. Keep device boot, KernelSU initialization, module loading, and peripheral behavior as separate unverified gates.

## Safety and release boundary

This repository's CI evidence is not an installation package. No boot image, recovery installer, or flashable archive is approved by this report. Compile success and offline DTB/DTBO application do not establish that the modified kernel will boot or operate correctly on the tablet.

**Final status: HOLD — strong compile/static evidence; device compatibility and runtime remain unverified.**


## Firmware integration blockers carried forward from the 2026-12-05 release-gate audit

The earlier exact-target release-gate audit and module inventory were recovered from commit `4bba875c5cb4eaab52dc0e4e68b409cceea64325`. Their findings remain relevant and are not superseded by later compile success:

### Stock vendor module set is not the generated module set

The separately supplied stock vendor archive contained ten modules:
`trace_mmstat.ko`, `bt_drv_connac1x.ko`, `wmt_drv.ko`, `connfem.ko`, `fmradio_drv_mt6631.ko`, `gps_drv.ko`, `wmt_chrdev_wifi.ko`, `wlan_drv_gen4m.ko`, `fpsgo.ko`, and `met.ko`.

The nine generated compile outputs were:
`sdhci-pltfm.ko`, `sdhci.ko`, `mt6359_battery.ko`, `8250_of.ko`, `dummy_hcd.ko`, `trace_mmstat.ko`, `tcp_htcp.ko`, `tcp_westwood.ko`, and `mt6359-accdet.ko`.

Their intersection is only `trace_mmstat.ko`. Therefore the nine generated modules are not a replacement stock vendor module bundle. Do not infer that the other eight should be copied into the vendor module directory or loaded. This inventory is based on the supplied stock vendor archive; the present C10 review did not re-extract that archive from the latest #346 artifact.

### AVB / boot-chain acceptance remains a hard release blocker

The recovered 2026-12-05 release-gate report records that the candidate modified boot payload did not match the stock signed AVB boot descriptor. No Samsung signing key or verified custom-key enrollment path was established. It also records Samsung bootloader acceptance as unknown/blocked, and the exact modified-image boot path and recovery route as unvalidated.

These are not resolved by successful kernel compilation, matching Module.symvers, or offline DTB overlay application. An unlocked bootloader alone is not evidence that this exact candidate will be accepted by the firmware boot chain. Do not treat an AVB mismatch as harmless or attempt to bypass verification.

### Preserved source evidence

- Historical release-gate report: `docs/audits/T225_RELEASE_GATES_2026-12-05.md`, from commit `4bba875c5cb4eaab52dc0e4e68b409cceea64325`.
- Historical generated-vs-stock module inventory: `docs/audits/T225_BUILD310_MODULE_SET_AUDIT_2026-12-05.md`, same commit.
- Current stock-vendor ABI reconciliation: [Build #335](../build-reports/BUILD335_STOCK_VENDOR_ABI_RECONCILIATION.md).

The old report's Build #310-specific artifact hashes are historical and must not be mistaken for #345/#346 hashes. The module-set and AVB/boot-chain conclusions remain explicit blockers until new, exact-candidate evidence supersedes them.
