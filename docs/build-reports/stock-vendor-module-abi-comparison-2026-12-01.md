# Stock BEYE4 vendor module ABI comparison — 2026-12-01

## Inputs

- User-supplied archive: `t225-stock-modules-abi.zip`
- Archive SHA-256: `b35da74ec5a3bbcd41e6ead385197d369499f27c45230572ab01607e6090ec31`
- Archive integrity: ZIP CRC test passed; 14 entries, 10 kernel modules and 4 module metadata files.
- CI comparison source: run #226, artifact ID `15513734510`, build `Module.symvers`.
- Target kernel release string: `4.19.191-28847731-abT225XXSBEYE4`.

## Stock module inventory and metadata

All 10 stock modules are ELF64 AArch64. All ten carry exactly this vermagic:

`4.19.191-28847731-abT225XXSBEYE4 SMP preempt mod_unload modversions aarch64`

The archive's `modules.load`, `modules.dep`, `modules.alias`, and `modules.softdep` were present. The list includes all ten stock vendor modules.

## Symbol-version comparison against CI #226

Each stock module's ELF `__versions` section was parsed as 64-byte ARM64 `struct modversion_info` records (64-bit CRC followed by the symbol name). Each CRC was compared with the same symbol in CI #226's `Module.symvers`.

| Stock module | Imported symbols | CRC exact | CRC mismatch | Not in CI Module.symvers |
|---|---:|---:|---:|---:|
| `bt_drv_connac1x.ko` | 105 | 61 | 25 | 19 |
| `connfem.ko` | 51 | 27 | 24 | 0 |
| `fmradio_drv_mt6631.ko` | 97 | 56 | 33 | 8 |
| `fpsgo.ko` | 3 | 2 | 1 | 0 |
| `gps_drv.ko` | 74 | 37 | 17 | 20 |
| `met.ko` | 3 | 2 | 1 | 0 |
| `trace_mmstat.ko` | 53 | 37 | 16 | 0 |
| `wlan_drv_gen4m.ko` | 309 | 165 | 124 | 20 |
| `wmt_chrdev_wifi.ko` | 44 | 25 | 12 | 7 |
| `wmt_drv.ko` | 244 | 153 | 91 | 0 |
| **Total** | **983** | **565** | **344** | **74** |

All 344 CRC mismatches are for symbols listed as exports from `vmlinux` in CI #226's `Module.symvers`; no mismatch was classified as a CI module-provider mismatch. The 74 absent names must not automatically be treated as unresolved: several are MediaTek Connsys/WMT symbols that may be exported by other stock vendor modules, especially `wmt_drv.ko`.

A key common mismatch is `module_layout`:
- Stock vendor modules: CRC `0xa6405d15`
- CI #226 Module.symvers: CRC `0xee258c2f`

This appears in all ten stock modules. CI #226's own nine built modules consistently carry the latter CRC in their `__versions` sections.

## Interpretation and limitations

- Matching vermagic does **not** establish ABI compatibility when `CONFIG_MODVERSIONS=y`.
- The observed CRC differences are a serious static compatibility blocker: a kernel enforcing symbol version checks can reject modules whose imported CRCs disagree.
- This comparison is specifically against the **KernelSU-enabled CI #226** `Module.symvers`, not yet against a separately generated full-build `Module.symvers` from the exact stock configuration.
- The previous `module_layout` symtypes comparison only showed that stock-config and KernelSU-config `kernel/module.o` outputs were identical within the already KSU-integrated source tree. It did not prove equality with Samsung's original stock module CRCs.
- Therefore, the result is a strong warning, not yet a final root-cause attribution. The next required audit is a full stock-config baseline build from the same Samsung OSRC source, followed by a direct comparison of its `Module.symvers` against all 983 imported symbol versions.
- No kernel source, config, driver, or device state was changed in this audit. No device operation or flashable package was produced.


## Follow-up: full stock-config control build — run #236

A separate full build was completed from the same workflow-prepared Samsung OSRC source tree with KernelSU disabled.

- Workflow run: [#236](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46728327026)
- Artifact: `t225-beye4-kernelsu-compile-only`, containing both the stock-config control and KernelSU build outputs.
- Control config: `CONFIG_MODULES=y`, `CONFIG_MODVERSIONS=y`, `CONFIG_KSU` unset.
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`.
- Stock-config `Module.symvers`: 12,601 rows; SHA-256 `693f61e358f9021b52a1c8376f77c1d8c8a6d8db08eed21a2c3eeebb422f75d1`.
- Stock-config `module_layout` CRC: `0xa6405d15`, matching the original vendor modules.

Rechecking the 983 vendor imports against this stock-config control gives **909 exact kernel-export CRC matches, zero mismatches, and 74 names absent from the kernel export table**. Those 74 are not treated as missing kernel symbols: the vendor dependency metadata identifies module-to-module dependencies, and the stock archive contains the corresponding Connsys/WMT provider modules. The earlier 344-mismatch result against run #226 was therefore a comparison against the KernelSU-enabled build, not a general mismatch between the Samsung source baseline and the vendor modules.

### Important additional observation from run #236

The full `Module.symvers` files from the stock-config and KernelSU-enabled builds both contain 12,601 symbol rows, but 7,743 symbol CRC values differ between them; the `module_layout` CRC also differs (`0xa6405d15` stock control versus `0xee258c2f` KernelSU build). The two final .config files differ only by `CONFIG_KSU=y` and `CONFIG_KSU_MANUAL_HOOK=y`.

This is a broad KSU-build ABI delta and must be treated as unresolved until the exact 983 vendor imports are re-compared against run #236's KernelSU `Module.symvers`. The 344 mismatches from run #226 must not be copied forward as if they were measured on run #236. A full export-table diff alone does not establish that all changed exports are imported by the ten stock vendor modules.

The stock-config control is built from the workflow-prepared source tree: KSU integration hooks are present in source but disabled by config. It is not a byte-for-byte pristine Samsung rebuild. No source/config/driver changes or device operations were made by the ABI comparison.
