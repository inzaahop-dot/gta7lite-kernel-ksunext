# Build #335 — stock vendor ABI reconciliation

Date: 2026-12-06  
Workflow: [Build #335](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47643006987)  
Commit under test: `8025fe7b429402427659d4a42cfa057f10bbb10e`  
Target: Samsung SM-T225 LTE, Android 14, `T225XXSBEYE4`, Linux `4.19.191-28847731-abT225XXSBEYE4`

## Executive result

**The current Build #335 KernelSU-enabled export table matches the separate stock-config ABI control exactly.** This supersedes the older 344-CRC-mismatch result measured against the earlier KernelSU integration from run #236.

This is a static ABI result, not a device boot or module-load test. The project remains HOLD / not installation-ready.

## Evidence from Build #335

The archived `stock-vs-kernelsu-symbol-crc-audit.txt` reports:

- Stock-config exports: 12,601
- KernelSU exports: 12,601
- Conflicting duplicate names: 0 in either table
- Stock exports absent from KernelSU: 0
- Shared symbol CRC mismatches: 0
- KernelSU-only exports: 0
- Result: PASS

The KSU build's `evidence/Module.symvers` SHA-256 is:

`c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`

The independent stock-config control reports the exact same SHA-256 and 12,601 rows. Its `module_layout` CRC is `0xa6405d15`, matching the previously captured stock vendor module baseline.

The final kernel release is exactly `4.19.191-28847731-abT225XXSBEYE4`. The build's nine archived ARM64 modules pass ELF-machine and vermagic checks. Those checks do not prove runtime loading.

## Reconciliation with the older 344-mismatch report

The older run #236 comparison found 344 CRC mismatches across 909 imports that should resolve from `vmlinux`; its KSU `module_layout` CRC was `0xee258c2f`, while the stock value was `0xa6405d15`. That result was valid for the older integration and must not be copied forward to the current branch.

The intervening diagnostic work identified an unnecessary KernelSU 4.19 compatibility edit that injected `filter_count` into `struct seccomp`, despite the Samsung 4.19.191 tree already providing the legacy `put_seccomp_filter()` path. Extending `struct seccomp`, which is embedded in `task_struct`, can change generated symbol type CRCs. The project subsequently selected the legacy path and documented that the unused field must not be injected.

Build #335 now provides the decisive export-table comparison: the current KSU `Module.symvers` is byte-identical by SHA-256 to the stock-config control. Therefore the prior 344 mismatch result is historical and does not describe Build #335.

The stock-config control is still a workflow-prepared Samsung OSRC source tree, not a pristine vendor-signed rebuild. The conclusion is limited to equivalence between the current KSU build and that control's export table.

## Connection to the supplied stock vendor module archive

The existing stock-vendor audit parsed 983 `__versions` import records across ten supplied stock vendor modules:

- 909 imports are expected to resolve from `vmlinux`.
- 73 imports are vendor-module-to-vendor-module dependencies.
- 1 is a weak optional reference.
- Against the stock-config control, all 909 kernel-supplied imports had exact CRC matches and zero mismatches.

Because Build #335's KSU `Module.symvers` has the same SHA-256 as that stock-config control, the evidence supports the same 909/909 exact kernel-export CRC match for Build #335. This is a transitive static comparison across two independently archived reports; it is not a fresh direct parse of the original vendor module archive against the Build #335 artifact.

The 73 module-to-module imports and weak optional reference remain governed by the supplied stock vendor dependency inventory. This report does not claim that all modules load or probe successfully at runtime.

## PMIC and duplicate-export interpretation

The board DTS selects MT6357: the MT6765 device tree declares `mediatek,mt6357`, includes the MT6357 PMIC DTSI, and selects the MT6357 codec. The captured stock config also retains `CONFIG_BATTERY_MT6359=m` and `CONFIG_SND_SOC_MT6359_ACCDET=m`, while the MT6357 battery and ACCDET options are built in.

Build #335 emits three duplicate-export warnings for the extra MT6359 module outputs:

- `tpd_get_boot_mode`
- `accdet_read_audio_res`
- `accdet_late_init`

The supplied stock vendor inventory contains ten modules and its `modules.load` does not include `mt6359_battery.ko` or `mt6359-accdet.ko`; neither appears in the stock vendor module directory or `modules.dep`. Therefore these warnings are real build-time duplicate-export warnings, but they are not evidence that the stock BEYE4 boot flow attempts to load those extra modules. Do not remove stock config options or change PMIC drivers solely to silence these warnings.

## Current decision

| Area | Status |
|---|---|
| Build #335 compilation | PASS |
| Current KSU vs stock-control export table | PASS — identical SHA-256 |
| Stock vendor kernel-import CRCs | 909/909 supported by transitive static evidence |
| Vendor-to-vendor dependencies | accounted for by supplied stock dependency inventory; runtime not tested |
| Duplicate MT6359 module exports | warnings remain; modules absent from stock vendor load set |
| PMIC hardware selection | DTS evidence selects MT6357 |
| Device boot / KSU runtime / peripheral tests | NOT TESTED |
| Installation readiness | HOLD |

No device partitions were modified. No boot image or flashable installer was created or approved by this audit.
