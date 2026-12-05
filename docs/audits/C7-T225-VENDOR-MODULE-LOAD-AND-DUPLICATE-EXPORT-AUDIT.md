# C7 — T225 vendor module-load policy and duplicate-export audit

Date: 2026-12-05  
Target: Samsung SM-T225 LTE, T225XXSBEYE4, Linux 4.19.191  
Latest compile evidence: Build #313, run `47557314652`  
Branch: `work/t225-beye4-lld-validation`

## Decision

**The duplicate-export risk is conditional, not demonstrated as an active stock-boot failure.** Samsung's exact module loader rejects a module that re-exports a name already present in the kernel's export namespace. However, the available matching BEYE4 vendor evidence does not list either MT6359 duplicate-export module in the vendor module load manifest.

This is sufficient to avoid changing PMIC configuration merely to silence MODPOST. It is not sufficient to claim runtime safety or prove no alternate loader path can request those modules.

## 1. Loader behavior is established from Samsung source

The earlier source audit `docs/build-reports/run-46710910687-duplicate-export-loader-audit.md` reviewed the exact assembled Samsung OSRC `source/kernel/module.c` implementation:

- `verify_export_symbols()` searches the existing export namespace for each candidate module export.
- A duplicate causes diagnostic output and `-ENOEXEC`.
- `complete_formation()` calls this validation before the module enters `MODULE_STATE_COMING`.

Therefore matching MODVERSIONS CRCs do not make duplicate export names acceptable to this Samsung loader.

## 2. Duplicate providers in Build #313

Build #313 reproduces three warnings in the KernelSU build and stock-control baseline:

| Symbol | Built-in provider | Module provider |
|---|---|---|
| `tpd_get_boot_mode` | `vmlinux` | `mt6359_battery.ko` |
| `accdet_read_audio_res` | `vmlinux` | `mt6359-accdet.ko` |
| `accdet_late_init` | `vmlinux` | `mt6359-accdet.ko` |

All three CRCs match between the built-in and module exports. This confirms signature compatibility as represented by MODVERSIONS, not behavioral equivalence or loader acceptance.

The mixed stock configuration is:
- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`

The source-level reason for the repeated names is documented in `docs/audits/BUILD263_DUPLICATE_EXPORT_ROOT_CAUSE_2026-12-02.md`.

## 3. Matching BEYE4 vendor module manifest

The inspected vendor image contains these ten modules under `/vendor/lib/modules`:

```text
trace_mmstat.ko
bt_drv_connac1x.ko
wmt_drv.ko
connfem.ko
fmradio_drv_mt6631.ko
gps_drv.ko
wmt_chrdev_wifi.ko
wlan_drv_gen4m.ko
fpsgo.ko
met.ko
```

Its `modules.load` list contains the same ten entries in the recorded order. Neither `mt6359_battery.ko` nor `mt6359-accdet.ko` appears in that manifest or in the inspected vendor module directory inventory.

The vendor dependency file records connectivity dependencies such as Wi-Fi, Bluetooth, GPS and FM drivers depending on `wmt_drv.ko`; it does not declare either MT6359 module.

## 4. Init-path evidence and limits

The inspected normal-boot vendor init scripts explicitly reference selected connectivity drivers, `fpsgo.ko`, `wmt_drv.ko`, `connfem.ko`, and `trace_mmstat.ko`. The factory-specific scripts reference additional connectivity drivers and factory-only modules.

No normal-boot reference to `mt6359_battery.ko` or `mt6359-accdet.ko` was found in the inspected vendor init scripts. The generic Android first-stage module-loader strings in the ramdisk show that generic module-loading support exists, but do not prove that the generic loader is invoked for these two files.

The vendor helper `init.insmod.sh` can consume configuration actions and may invoke module loading, but no corresponding `init.insmod.cfg` or normal-boot invocation was found in the inspected vendor init and etc paths. Absence in the inspected paths is not proof that no alternate service, property-triggered action, or vendor binary can request a module.

Earlier archive inventory established that one AP archive subset lacked `super.img`; a later vendor image was separately inspected and supplied the module inventory above. This report relies on that previously inspected vendor image evidence; it does not claim a fresh re-hash of the original firmware bytes in this run.

## 5. Build output versus stock vendor package

Build #313 archives nine kernel modules selected by the captured kernel configuration. The two MT6359 modules are among those build outputs, but they are not in the inspected ten-module vendor package list.

This distinction matters: a module being built and archived by CI does not mean that the stock Android init system installs or loads it. The project has not established a deployment policy for these extra build outputs, and they must not be added to a vendor module directory or load manifest on the basis of compile success alone.

## 6. Safe disposition

1. Keep the captured stock Kconfig unchanged; do not remove MT6359 options just to silence MODPOST.
2. Do not add the two MT6359 modules to a vendor module package or load list.
3. Preserve the three duplicate-export warnings in reports as inherited stock-baseline warnings.
4. Before any future packaging decision, obtain a complete inventory of every matching vendor init script, service, helper configuration, and module directory from the exact BEYE4 firmware set, then review all possible requests for these filenames.
5. Treat actual runtime module loading and device behavior as unverified.

## Result

- Samsung duplicate-export rejection behavior: **CONFIRMED from source**.
- Duplicate provider pairs in Build #313: **CONFIRMED**.
- Both MT6359 modules in inspected vendor `modules.load`: **NO**.
- Both MT6359 modules in inspected vendor `/vendor/lib/modules` inventory: **NO**.
- Explicit normal-boot init references to either MT6359 module in inspected scripts: **NOT FOUND**.
- Complete proof that no alternate runtime path requests them: **NOT ESTABLISHED**.

**Release gate: HOLD — DO NOT FLASH.** Build #313 remains compile/static-audit evidence only. No boot image, flashable package, or device operation is approved by this report.
