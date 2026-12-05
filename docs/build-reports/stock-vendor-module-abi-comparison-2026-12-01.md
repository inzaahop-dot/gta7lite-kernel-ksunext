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


## Direct re-comparison against run #236 KernelSU build

The original 14-entry user archive was re-opened and all 983 ELF `__versions` records were parsed again against both `Module.symvers` files in run #236. This removes ambiguity from the earlier run #226-only comparison.

| Stock vendor module | Imports | Stock-config exact | KSU exact | KSU mismatch | Not in vmlinux Module.symvers |
|---|---:|---:|---:|---:|---:|
| `bt_drv_connac1x.ko` | 105 | 86 | 61 | 25 | 19 |
| `connfem.ko` | 51 | 51 | 27 | 24 | 0 |
| `fmradio_drv_mt6631.ko` | 97 | 89 | 56 | 33 | 8 |
| `fpsgo.ko` | 3 | 3 | 2 | 1 | 0 |
| `gps_drv.ko` | 74 | 54 | 37 | 17 | 20 |
| `met.ko` | 3 | 3 | 2 | 1 | 0 |
| `trace_mmstat.ko` | 53 | 53 | 37 | 16 | 0 |
| `wlan_drv_gen4m.ko` | 309 | 289 | 165 | 124 | 20 |
| `wmt_chrdev_wifi.ko` | 44 | 37 | 25 | 12 | 7 |
| `wmt_drv.ko` | 244 | 244 | 153 | 91 | 0 |
| **Total** | **983** | **909** | **565** | **344** | **74** |

The 74 records absent from vmlinux are not 74 unresolved kernel imports:
- 73 import records resolve to symbols defined by the other stock vendor modules in this archive. The ELF symbol tables show providers in `wmt_drv.ko` and `wmt_chrdev_wifi.ko`; this agrees with the dependency relationships in `modules.dep`.
- The remaining `fw_log_wifi_write_log_to_file` import in `wlan_drv_gen4m.ko` is a weak undefined symbol. The same-named function is local, not exported, in `wmt_chrdev_wifi.ko`; the weak reference is therefore optional rather than evidence of a required missing strong provider.

**Confirmed conclusion:** the stock-config control matches 909/909 imports that should be supplied by vmlinux, with the remaining vendor-to-vendor/weak references accounted for. The run #236 KernelSU build matches only 565/909 vmlinux imports and mismatches 344, including `module_layout` (`0xee258c2f` instead of stock `0xa6405d15`). This is a real static ABI incompatibility for the stock vendor module set; matching vermagic does not make the KernelSU build ABI-compatible.

The two configs differ only by `CONFIG_KSU=y` and `CONFIG_KSU_MANUAL_HOOK=y`. The build logs show KernelSU-Next manual hooks modifying seccomp and SELinux-related source structures. This strongly localizes the ABI delta to the KernelSU integration path, but it does not yet identify which individual patch causes each CRC change. Do not bypass modversion checks or force-load these modules. The next engineering task is to isolate the KSU patch/feature responsible and see whether an ABI-preserving configuration exists; if not, this KSU integration cannot be considered compatible with the stock BEYE4 vendor modules.


## Recheck: exact vendor imports against both run #236 outputs

The run #236 artifact was downloaded and the ELF64 `__versions` sections of all ten supplied stock modules were parsed again. Their 983 imports were compared separately with the stock-config control and the KernelSU-enabled `Module.symvers` from the same run.

| Comparison | Exact CRC | CRC mismatch | Not in kernel export table |
|---|---:|---:|---:|
| Stock vendor modules vs run #236 stock-config control | 909 | 0 | 74 |
| Stock vendor modules vs run #236 KernelSU build | 565 | 344 | 74 |

Every one of the 344 KernelSU-build mismatches matches the corresponding stock-config control CRC exactly. Thus these are not unexplained vendor-vs-source discrepancies: the CRC change appears in the KernelSU-enabled build. The 74 absent symbols remain separate module-to-module imports and must be resolved through the vendor module dependency graph, not counted as kernel export CRC failures.

The two `.config` files in run #236 differ in enabled options only by:
- `CONFIG_KSU=y`
- `CONFIG_KSU_MANUAL_HOOK=y`

Both `Module.symvers` files contain 12,601 rows. Their `module_layout` CRCs are:
- Stock-config control: `0xa6405d15`
- KernelSU-enabled build: `0xee258c2f`

The complete export tables differ at 7,743 symbol CRC values. This broad difference needs source/type-level attribution before attempting a compatibility patch. It is not safe to assume that changing only `module_layout`, disabling one hook, or forcing CRCs would restore ABI compatibility. Do not treat matching vermagic as sufficient.

## Confirmed clock-table lifetime issue and correction

The exact-source audit of Samsung OSRC 13155 + T225 delta found `scp_clks` in `drivers/clk/mediatek/clk-mt6765-pg.c` declared with `__initdata`. The table is read by `init_clk_scpsys()`, which is called from `clk_mt6765_scpsys_probe()`; that function is the `.probe` callback of a platform driver. A platform-device probe is not guaranteed to run before init memory is discarded. Therefore `scp_clks` must remain resident. The compile workflow's existing lifetime correction removes `__initdata` from this table, and similarly keeps the other MT6765 clock tables resident rather than relying on unverified early-init timing.

Run #236 artifact's `clock-table-lifetime-fix.txt` confirms all seven annotation removals:
- `scp_clks` in `clk-mt6765-pg.c`
- `audio_clks`, `img_clks`, `cam_clks`, `mipi0a_clks`, `mm_clks`, and `venc_clks`

This is a conservative lifetime fix (small permanent data cost) and avoids a possible use-after-free if a clock provider probes late. Run #13's exact-source audit captured the caller and platform-driver context; its CI run passed. The audit is static and does not replace runtime validation.

No device operation, boot image, or flashable package was produced.


## Run #241 regression check: clock lifetime fix does not alter exported ABI

Run #241 completed successfully after the clock-table lifetime regression guard was added. Its KSU-enabled `Module.symvers` is byte-for-byte identical to run #226:
- Bytes: 699,151
- SHA-256: `af527923668484f0ddb501d8fc8b733c8ab74ee9a7718f5f31c179ee47dc1a77`

This confirms that the seven clock-table annotation removals and the new guard did not alter the exported symbol CRC table. The known KSU-vs-stock ABI delta remains unchanged pending the seccomp isolation experiment.


## Correction: lifetime reasoning for all seven MT6765 tables

The earlier source-pattern note that scalar gate fields are copied by registration did not establish that the tables could be `__initconst`: the tables are read by the platform-driver probe before registration, and that probe may run after init memory is released. Exact Samsung source inspection confirms that each of the six `mtk_clk_register_gates()` tables (`audio_clks`, `img_clks`, `cam_clks`, `mipi0a_clks`, `mm_clks`, `venc_clks`) is read by its corresponding MT6765 platform driver's `.probe` callback. `scp_clks` is similarly consumed by the SCPSYS platform probe. All seven must therefore remain resident until their probes run.

The compile workflow keeps all seven resident. Run #241 verified the `scp_clks` guard and compiled successfully. The latest workflow edit extends the regression guard to verify all six remaining table-to-probe relationships as well; that check is awaiting CI.


## Stock module-load policy: MT6359 modules are not in the vendor image

The supplied stock vendor archive includes all ten `/vendor/lib/modules` ELF files plus `modules.load`, `modules.dep`, `modules.alias`, and `modules.softdep`. The stock module directory and load list contain only:
`trace_mmstat.ko`, `bt_drv_connac1x.ko`, `wmt_drv.ko`, `connfem.ko`, `fmradio_drv_mt6631.ko`, `gps_drv.ko`, `wmt_chrdev_wifi.ko`, `wlan_drv_gen4m.ko`, `fpsgo.ko`, and `met.ko`.

Neither `mt6359_battery.ko` nor `mt6359-accdet.ko` is present in the stock vendor directory, `modules.load`, or `modules.dep`. Thus the duplicate exports involving these two modules in the CI build do not establish a stock BEYE4 runtime load conflict: the modules are extra build outputs, not members of the stock vendor module set. Samsung's loader duplicate rejection remains relevant if these modules are ever added or requested separately, but the stock module metadata does not request them.

This supersedes earlier notes that the stock module-load policy was unavailable. The original AP.7z / Download.7z bundles did not contain vendor/super images, but the matching AP package was subsequently extracted and the module archive was supplied.
