# SM-T225 BEYE4 KernelSU Next — final static audit

Date: 2026-12-01  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225), T225XXSBEYE4, Linux 4.19.191  
Build evidence: GitHub Actions run 193, commit `cdf7a28affc713af14c03c3fd195875c84f62b41`

## Decision summary

- Keep the stock PMIC configuration unchanged.
- Do not change the ARM64 linker script or linker flags to silence the RWX warning.
- Treat the three duplicate PMIC exports as inherited stock-tree warnings requiring a separate compatibility decision, not as a reason to remove stock-selected modules automatically.
- The compile-only build and module-layout type comparison passed. This does not establish runtime bootability or hardware compatibility.

## PMIC configuration

The selected board DTS `mt8768t_gta7lite_eur_open_00.dts` resolves through `mt6765.dts`, which declares `mediatek,mt6357`, includes `mediatek/mt6357.dtsi`, and references the PMIC accessory-detection node. The selected codec is `mt6357`.

The stock configuration also selects:
- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`

The MT6359 selections are not introduced by the KernelSU changes: the captured stock `/proc/config.gz` includes them. Kconfig has no mutual-exclusion dependency between the variants, so both can be built. Since the user's stated target is stock-compatible behavior, these options remain untouched.

## Duplicate PMIC exports

Build #193 reports three duplicate exports:
- `tpd_get_boot_mode`: built-in vmlinux and `mt6359_battery.ko`
- `accdet_read_audio_res`: built-in vmlinux and `mt6359-accdet.ko`
- `accdet_late_init`: built-in vmlinux and `mt6359-accdet.ko`

The battery symbol is defined in shared `drivers/power/supply/mtk_battery.c`, which is included in both MT6357 and MT6359 composite battery targets. The two ACCDET variants separately define and export identically named interfaces. The build's matching CRC values confirm identical exported prototypes, not identical runtime behavior.

These are modpost warnings, not compile failures. The source/config evidence shows they are consequences of retaining both stock-selected variants. Removing MT6359 modules might suppress the warnings, but would diverge from stock configuration and has not been justified by a runtime module-load test. No PMIC driver was disabled.

## ELF RWX analysis

The ELF has two main LOAD segments. The first is `R E`; the second is `RWE` and contains `.rodata`, symbol tables, init sections, percpu data, `.data`, and `.bss`. The section table marks `.rodata` as `WA`.

The exact generic linker macro explains the `WA` flag: the ARM64 script expands `RO_DATA(PAGE_SIZE)`; the generic `RO_DATA_SECTION` places `.data..ro_after_init` inside the output `.rodata` section. That data must remain writable during initialization and is protected afterwards. Therefore the output section's ELF write flag alone does not mean the final runtime mapping remains writable.

The ARM64 runtime permission path is present in the exact build source:
1. `CONFIG_STRICT_KERNEL_RWX=y` and `CONFIG_STRICT_MODULE_RWX=y`.
2. `rodata_enabled` defaults to `true` when strict kernel/module RWX is enabled.
3. `map_kernel()` maps kernel text as `PAGE_KERNEL_ROX`, init text as RO+X, init/data as RW, and the rodata range initially RW so init-time data can be updated.
4. `mark_rodata_ro()` changes the range from `__start_rodata` through `__init_begin` to `PAGE_KERNEL_RO`, which includes `.data..ro_after_init`, then calls `debug_checkwx()`.
5. `kernel_init()` calls `mark_readonly()` after init memory is released.

The link-time RWX PT_LOAD warning remains real and should remain recorded. However, the source-level ARM64 page-table lifecycle deliberately applies finer-grained permissions at runtime. The ARM64 linker script defines no explicit `PHDRS`; its final command contains `-z norelro`, which disables RELRO but is not, by itself, the cause of the RWX segment.

**Decision:** do not add ad-hoc PHDRS, alter section ordering, or change linker flags merely to silence the warning. Such changes could affect image layout and early boot assumptions. A separate controlled linker experiment would be needed before any such patch, followed by validation beyond compile-only CI.

## ABI and build result

- Kernel compilation: success.
- KernelSU Next UAPI 5 compatibility checks: success.
- SM-T225 LTE DTB: generated.
- Stock-vs-KernelSU `module_layout` symbol-type comparison: byte-identical.
- Stock `/proc/config.gz` vs build config: nine differences, comprising KernelSU additions/settings and toolchain/config metadata; the PMIC selections were retained.
- Kernel image SHA-256: `1acf384b558f697b7291acac0b4bdff59272835de92ea05acd0e9279f7357024`.
- DTB SHA-256: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.
- Three duplicate PMIC export warnings remain.
- Link-time RWX LOAD warning remains.

## Scope and next gate

This is a successful compile-only test, not a validated firmware package. No boot image, flashable package, device operation, or runtime hardware test is claimed. The next engineering gate is independent validation of module loading expectations and a controlled runtime test plan; no kernel-source change is currently justified by the static evidence.


## Module-list evidence boundary (run #226)

The archived `modules-list.txt` is generated by the CI command `find source/out -type f -name '*.ko' -print | sort`. It is therefore a list of module files produced by the build, not a copy of the stock firmware's module installation or load policy. The workflow does not run `modules_install`/ `depmod`, extract the stock vendor partition's `modules.load`, `modules.dep`, or `modules.alias`, or compare those files against the build output.

Consequently, the presence of `mt6359_battery.ko` and `mt6359-accdet.ko` in run #226 proves only that the stock-derived kernel configuration caused those module files to be built. It does not prove that Samsung's vendor image installs, requests, or loads them on the SM-T225. The MT6359 battery module's OF alias and the ACCDET module's internal OF matching support are useful compatibility clues, but neither establishes runtime loading. Keep the stock PMIC config unchanged until the stock vendor module metadata and/or reliable runtime evidence can be checked.


## Linux 4.19.191 duplicate-export load-time behavior

The upstream Linux stable source for tag `v4.19.191` contains `verify_export_symbols()` in `kernel/module.c`. It iterates over every symbol exported by a candidate module, searches the existing kernel/module export namespace, logs `<module>: exports duplicate symbol <symbol> (owned by <owner>)`, and returns `-ENOEXEC` when a duplicate is found. `complete_formation()` calls this check before the module transitions to `MODULE_STATE_COMING`. See upstream `kernel/module.c`, lines 2128–2164 and 3439–3448.

Applied to the run #226 symbol-provider audit, this means that if the built-in providers are present in the running kernel export table, loading `mt6359-accdet.ko` should be rejected because it re-exports `accdet_read_audio_res` and `accdet_late_init`; similarly, `mt6359_battery.ko` should be rejected for re-exporting `tpd_get_boot_mode`. Matching CRCs do not override this duplicate-export check. This is a source-level compatibility implication, not proof that Samsung's init scripts attempt to load either module.

## Exact Samsung fork confirmation (CI run #7)

The vendor-source caveat above has now been resolved at source level. CI run [#7 — T225 BEYE4 source tree audit](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46710910687) assembled the Samsung OSRC release 13155 base plus the T225 BEYE4 source delta, verified both archive hashes, and inspected the exact Samsung `source/kernel/module.c`.

- Kernel source version: `4.19.191`.
- `source/kernel/module.c` SHA-256: `5c69ba10b576f0ce314a916877605f62b3ba2f0b1d3c74319800e1fcb338ccbd`.
- `verify_export_symbols()`: line 2279; logs duplicate exports and returns `-ENOEXEC`.
- `complete_formation()`: line 3680; calls `verify_export_symbols(mod)` at line 3687 while holding `module_mutex`, before setting `MODULE_STATE_COMING`.
- All five automated checks passed.

The exact source and its provenance are archived in [run-46710910687-duplicate-export-loader-audit.md](run-46710910687-duplicate-export-loader-audit.md).

This confirms that Samsung's fork retains the duplicate-export rejection path, so the run #226 duplicate providers are a real module-load compatibility risk: if the MT6359 modules are requested while the matching built-in export providers are present, the module loader rejects them with `-ENOEXEC`. It still does not establish that Samsung's vendor image requests or attempts to load these modules. The stock vendor `modules.load`/module metadata remains unverified, so no PMIC config or driver selection was changed.


## Stock firmware archive inventory — vendor partition unavailable

The already-uploaded `Ap.7z` and `Download.7z` archives were re-materialized and inspected, including the nested TAR.MD5 member lists.

- `Ap.7z` contains 11 AP images, including boot, DTBO, recovery, vbmeta and firmware blobs, but no `super.img`, `vendor.img`, `vendor_boot.img`, `system.img`, `product.img` or `odm.img`.
- `Download.7z` contains BL, CP, CSC and HOME_CSC packages. Their nested contents contain bootloader/modem or CSC/cache/optics/OMR files, but no vendor or super partition.
- No `modules.load`, `modules.dep` or `modules.alias` was found in the supplied archive inventories.
- Archive SHA-256 values and the complete member lists are documented in [the stock-vendor archive inventory](run-46710910687-stock-vendor-archive-inventory.md).

The missing evidence is specifically the stock BEYE4 `super.img.lz4` (or an extracted `vendor.img`) from the matching AP package. Until it is available, the stock module-load policy cannot be established. This does not prove the MT6359 modules are unused; it leaves the exact runtime relevance of the confirmed duplicate-export collision unresolved. No PMIC config or driver was changed.


## Correction: stock vendor module ABI control build (run #236)

The earlier statement that byte-identical `module_layout` symtypes established the stock module ABI was incomplete. A full stock-config control build and direct comparison of all 983 imports from the ten supplied stock vendor modules supersede that limited check.

- Stock-config control: 909 exact kernel-export CRC matches, zero mismatches; 74 remaining references are vendor-module dependencies (73) plus one weak optional reference.
- KernelSU-enabled build: 565 exact, 344 mismatches, plus the same 74 non-kernel/weak references.
- All 344 mismatches match the stock-config CRC for the same symbol. `module_layout` CRC is `0xa6405d15` in the stock control and `0xee258c2f` in the KSU build.
- The two final configs differ in enabled options only by `CONFIG_KSU=y` and `CONFIG_KSU_MANUAL_HOOK=y`.

**Updated decision:** stock vendor module ABI compatibility is not established for the current KernelSU-enabled build. The matching kernel release string and vermagic do not override the 344 symbol-version mismatches. Do not bypass MODVERSIONS checks or attempt a device test with this ABI unresolved. Detailed comparison: [stock vendor module ABI report](stock-vendor-module-abi-comparison-2026-12-01.md).

## Correction: MT6765 clock-table lifetime

The exact Samsung source audit found `scp_clks` declared with `__initdata`, but read by `init_clk_scpsys()` from `clk_mt6765_scpsys_probe()`, the platform driver's probe callback. Probe may occur after init memory is released. The compile workflow removes that annotation and conservatively keeps all seven audited MT6765 clock tables resident. A new CI regression guard verifies that `scp_clks` remains resident and that the probe path still consumes it. Run #241 completed successfully. Its archived artifact confirms all seven tables were changed from init-only to resident data, and the new regression guard passed for the MT6765 SCPSYS probe path. The full compile, image checks, module preflight and evidence upload also passed.

## ABI root-cause experiment in progress

The pinned KernelSU Next Kbuild contains an automatic compatibility edit that adds `filter_count` to `struct seccomp` whenever the field is absent. In the Samsung Linux 4.19.191 source snapshot, `put_seccomp_filter()` is declared and implemented, while `seccomp_filter_release()` and `filter_count` are absent. KernelSU's 4.19 code path therefore has the legacy `put_seccomp_filter(current)` path available; the unconditional field addition appears unnecessary and changes a structure embedded in `task_struct`.

A separate experiment (run #238) omits only that Kbuild seccomp-field patch while retaining the other pinned KernelSU code and manual hooks. It is compiling now. This is a diagnostic experiment, not yet a production fix; only a successful build plus exact comparison of all stock vendor imports can confirm whether it restores ABI compatibility.

Exact source references used for this hypothesis:
- Samsung Linux 4.19.191 [seccomp structure and put_seccomp_filter declaration](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/include/linux/seccomp.h).
- Samsung Linux 4.19.191 [put_seccomp_filter implementation](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/kernel/seccomp.c).
- Samsung Linux 4.19.191 [seccomp embedded in task_struct](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/include/linux/sched.h).
- Pinned KernelSU Next [automatic seccomp compatibility patch](https://github.com/KernelSU-Next/KernelSU-Next/blob/e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a/kernel/Kbuild).
- Pinned KernelSU Next [4.19 seccomp disable path](https://github.com/KernelSU-Next/KernelSU-Next/blob/e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a/kernel/policy/app_profile.c).


## Further correction: all seven MT6765 clock tables are consumed by late-capable probes

The first clock-table report focused on whether the registration helper retained a pointer to each table after registration. That was not sufficient: even when the helper copies scalar fields, the table must remain present until the platform driver's `.probe` callback runs. The earlier “scalar copies do not require table residency” note did not account for this pre-registration lifetime requirement and should not be used to justify `__initconst` on these tables.

Exact source inspection confirms:
- `audio_clks` is read by `clk_mt6765_audio_probe()`.
- `img_clks` is read by `clk_mt6765_img_probe()`.
- `cam_clks` is read by `clk_mt6765_cam_probe()`.
- `mipi0a_clks` is read by `clk_mt6765_mipi0a_probe()`.
- `mm_clks` is read by `clk_mt6765_mm_probe()`.
- `venc_clks` is read by `clk_mt6765_vcodec_probe()`.
- `scp_clks` is read by `init_clk_scpsys()`, called from `clk_mt6765_scpsys_probe()`.

Each of those functions is the `.probe` callback of a platform driver. Therefore all seven tables must be resident until their probes consume them; keeping them resident is the conservative and correct lifetime choice.
Exact Samsung source locations (OSRC tree mirror, commit 4497b6897b9d97053bcd99c2551ef2356cb69278): [audio](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/drivers/clk/mediatek/clk-mt6765-audio.c), [img](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/drivers/clk/mediatek/clk-mt6765-img.c), [cam](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/drivers/clk/mediatek/clk-mt6765-cam.c), [mipi0a](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/drivers/clk/mediatek/clk-mt6765-mipi0a.c), [mm](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/drivers/clk/mediatek/clk-mt6765-mm.c), [vcodec](https://github.com/gta7lite/android_kernel_samsung_ot8/blob/4497b6897b9d97053bcd99c2551ef2356cb69278/drivers/clk/mediatek/clk-mt6765-vcodec.c). The workflow now includes explicit regression checks for all seven table declarations, their corresponding registration calls, and their platform-driver `.probe` links. The first six-table guard run is queued after the latest workflow edit; run #241 already verified the scp table guard and successful compile.


## Correction: stock vendor module inventory now available — PMIC duplicate-load risk narrowed

The earlier “vendor partition unavailable” note described the initial `Ap.7z` / `Download.7z` uploads only. That limitation was later resolved when the matching BEYE4 AP package's `super.img.lz4` was extracted and the user supplied the complete `/vendor/lib/modules` inventory with `modules.load`, `modules.dep`, `modules.alias`, and `modules.softdep`.

The stock vendor image contains exactly these ten modules:
`trace_mmstat.ko`, `bt_drv_connac1x.ko`, `wmt_drv.ko`, `connfem.ko`, `fmradio_drv_mt6631.ko`, `gps_drv.ko`, `wmt_chrdev_wifi.ko`, `wlan_drv_gen4m.ko`, `fpsgo.ko`, and `met.ko`.

The stock `modules.load` contains those ten modules and does **not** contain `mt6359_battery.ko` or `mt6359-accdet.ko`. Neither MT6359 module is present in the stock `/vendor/lib/modules` directory or in its `modules.dep`. The init scripts' explicit vendor `insmod` paths also target the listed Connsys/Wi-Fi/GPS modules, not either MT6359 module.

**Updated interpretation:** the MT6359 duplicate-export warnings in the CI build remain real for the extra MT6359 module artifacts produced by that build, and Samsung's loader would reject a duplicate if such a module were presented. However, those two MT6359 modules are not part of the stock BEYE4 vendor module set and are not requested by its stock `modules.load`; the earlier concern that stock init might load them is therefore not supported by the now-available vendor inventory. Do not treat those warnings as an established stock-runtime blocker. Keep the extra modules out of any future stock-matched module set unless there is separate evidence they are required.

The actual stock-vendor compatibility blocker remains the KernelSU ABI delta: the current KSU build has 344 CRC mismatches across the ten stock vendor modules, while the stock-config control matches all 909 kernel exports and resolves the remaining 74 imports through vendor module dependencies/one weak optional reference. See [the full ABI comparison](stock-vendor-module-abi-comparison-2026-12-01.md).
