# SM-T225 Build #310 — vendor module CRC audit result

**Date:** 2026-12-05  
**Target:** Samsung SM-T225 / gta7lite / T225XXSBEYE4  
**Tool:** `tools/vendor-module-crc-audit.py`  
**Input modules:** ten original stock vendor modules extracted from the target AP image  
**Kernel symbol database:** Build #310 `Module.symvers`

## Console result

The user ran the committed audit script against the extracted stock module directory and supplied this output:

```text
Vendor module CRC/provider audit
KERNEL_MATCH: 909
VENDOR_MATCH: 74
JSON: /data/data/com.termux/files/home/t225-vendor-module-crc-audit.json
```

## Interpretation

| Classification | Count | Meaning |
|---|---:|---|
| KERNEL_MATCH | 909 | Imported symbol CRC matched Build #310 `Module.symvers` |
| VENDOR_MATCH | 74 | Imported symbol CRC matched a candidate provider CRC found in the supplied vendor-module set |

No mismatch, unresolved, or ambiguous-provider classification appeared in the reported console summary.

This closes the earlier **candidate provider CRC mapping** for all 74 imports absent from kernel `Module.symvers`, according to the script's current static method.

## Important parser limitation

The current script intersects names in `__ksymtab_strings` with `__crc_<symbol>` metadata. It does **not yet fully decode each `__ksymtab` entry and its architecture-specific relocation** to prove that every candidate is a live export record. Therefore, the 74 results are strong static CRC/provider evidence, but they are not final proof of kernel module loader resolution.

The generated JSON file remains on the user's Termux device at:

`$HOME/t225-vendor-module-crc-audit.json`

It was not uploaded to this repository in this commit; the repository records the console summary only.

## Updated status

- Kernel symbol CRC comparison: **PASS — 909 matches, 0 mismatches reported**
- Vendor provider CRC candidate comparison: **PASS — 74 matches reported**
- Exact `__ksymtab` relocation/export-record verification: **PENDING**
- Full runtime module loading: **NOT TESTED**
- Device boot test: **NOT TESTED**
- Samsung boot-chain acceptance: **NOT ESTABLISHED**
- Installation approval: **HOLD — DO NOT FLASH**

## Next engineering task

Extend the parser to decode `__ksymtab` records and relocations, then re-run the audit with explicit per-import provider evidence. After that, verify module load order and the full runtime module inventory. This audit result does not authorize installing or flashing Build #310.

## Follow-up: exact export-record and full import audit

The user subsequently ran two independent Termux checks against the ten extracted stock modules and the Build #310 ZIP.

### Exact export-record/CRC pairing

A corrected parser paired the relocation to each __ksymtab_strings entry with its corresponding __kcrctab record by table slot. It returned:

```text
wmt_drv.ko:
Exports: 110 CRCs: 110
MATCH: 110
ERRORS: 0

wmt_chrdev_wifi.ko:
Exports: 18 CRCs: 18
MATCH: 18
ERRORS: 0

FINAL: PASS
```

This resolved the earlier false failure caused by the first script treating the relocation symbol .text as the export name for fw_log_wifi_write_log_to_file. The actual export name is obtained from the string-table relocation; the CRC record matches that name.

### Full ten-module import audit

The follow-up audit used the original ten stock vendor modules, their __versions sections, the Build #310 Module.symvers, and the export/CRC records parsed from the stock modules. User-provided console output:

```text
Kernel Module.symvers entries: 12601
Kernel CRC matches: 909
Kernel CRC mismatches: 0
Imports absent from Module.symvers: 74
Matched by vendor module exports: 74
Vendor CRC mismatches: 0
Unresolved imports: 0
Duplicate provider cases: 0
Export-table errors: 0
RESULT: PASS
```

Five stock modules emitted a readelf warning that __ksymtab_strings was absent and were parsed as having zero exports; the remaining parsed providers included 110 exports from wmt_drv.ko, 18 from wmt_chrdev_wifi.ko, and the other discovered exports from the relevant stock modules. The 74 imports absent from kernel Module.symvers all matched a provider export CRC with no duplicate provider reported.

### Interpretation and boundaries

- Static imported-symbol CRC audit: PASS — 983/983 imports accounted for (909 kernel + 74 stock-vendor providers).
- Provider export/CRC pairing: PASS for the parsed vendor export tables; the two principal provider modules independently passed 110/110 and 18/18.
- CRC mismatches: 0; unresolved imports: 0; duplicate providers: 0.
- The full audit script was run locally from Termux; this report records the user-supplied output. The local script itself has not yet been committed as a reproducible repository tool.
- This remains a static audit. It does not prove that modules load successfully at runtime, that module initialization/order and device-tree bindings work, that Wi-Fi/Bluetooth/GPS function on hardware, or that Samsung's boot chain accepts a resulting image.

## Updated status after follow-up

- Kernel Module.symvers CRC comparison: PASS — 909 matches, 0 mismatches
- Vendor provider export/CRC comparison: PASS — 74 matches, 0 mismatches
- Unresolved imports: 0
- Duplicate providers: 0
- Runtime module loading and hardware behavior: NOT TESTED
- Boot image integration/signing and boot-chain acceptance: NOT ESTABLISHED
- Installation approval: HOLD — DO NOT FLASH

## Follow-up: stock boot module inventory versus Build #310

The user inspected the original target AP's `vendor.img`, the extracted vendor init scripts, and the Build #310 artifact ZIP.

### Build #310 module payload

The artifact contains these nine modules:

```text
modules/drivers/mmc/host/sdhci-pltfm.ko
modules/drivers/mmc/host/sdhci.ko
modules/drivers/power/supply/mt6359_battery.ko
modules/drivers/tty/serial/8250/8250_of.ko
modules/drivers/usb/gadget/udc/dummy_hcd.ko
modules/kernel/trace/trace_mmstat.ko
modules/net/ipv4/tcp_htcp.ko
modules/net/ipv4/tcp_westwood.ko
modules/sound/soc/codecs/mt6359-accdet.ko
```

### Stock vendor modules.load

The target stock `/vendor/lib/modules/modules.load` contains:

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

Only `trace_mmstat.ko` overlaps between the nine Build #310 artifact modules and this ten-entry vendor modules.load list. The other eight Build #310 modules are not named in this vendor modules.load file. This fact alone does not establish that they are unused or incompatible; they may be loaded by another mechanism, supplied from another partition, built in, or simply not needed by this vendor configuration. Their intended deployment and load policy must be justified before packaging.

### Normal MT6765 init evidence

The user searched the extracted vendor init scripts for the target MT6765 boot path. The relevant observed rules were:

- `init.project.rc`: `exec_background ... /vendor/bin/modprobe -a -d /vendor/lib/modules helloworld.ko trace_mmstat.ko`
- `init.mt6765.rc`: active `insmod /vendor/lib/modules/fpsgo.ko`; references to `mali.ko`, `m4u.ko`, `vcodec_kernel_driver.ko`, and `mjc_kernel_driver.ko` in the inspected region are commented out.
- `init.wmt_drv.rc`: loads `wmt_drv.ko` on boot.
- `init.connfem.rc`: loads `connfem.ko` on boot.
- `init.bt_drv.rc`: loads the configured Bluetooth module on Connsys property events.
- `init.wlan_drv.rc`: loads the configured Wi-Fi character module and configured WLAN generation module on Connsys readiness.
- `init.gps_drv.rc`: loads the configured GPS character module on Connsys readiness.
- `init.fmradio_drv.rc`: loads the configured FM module on Connsys readiness.

No normal MT6765 init-script reference to `met.ko` was found in the inspected extracted files. It is present in `modules.load`, but its actual invocation path remains unconfirmed. The vendor image also contains `/bin/init.insmod.sh`, a script capable of processing a config file and invoking modprobe on `modules.load`; however, no `init.insmod.cfg` or invocation of this script was found in the inspected vendor/system init files. Do not infer that the full modules.load list is automatically loaded from the script's presence alone.

The factory init path contains a modprobe command mentioning `helloworld.ko` and `mt6357-accdet.ko`; this is factory-mode configuration and is not evidence that Build #310's `mt6359-accdet.ko` is part of normal MT6765 boot.

### Current assessment

- Build #310 payload inventory: recorded, 9 modules.
- Stock vendor modules.load inventory: recorded, 10 modules.
- Direct overlap: 1 module (`trace_mmstat.ko`).
- Other Build #310 modules absent from this vendor modules.load list: 8.
- Normal MT6765 init rules: partially mapped as listed above.
- `met.ko` load mechanism: unresolved.
- `init.insmod.sh` invocation/configuration: not found in inspected locations.
- Runtime module loading, module initialization, device-tree binding, and hardware function: not tested.

This is a static inventory comparison, not proof that the eight non-overlapping modules should be removed. Before any image packaging, establish each module's intended source partition, built-in/module status, required init rule, dependency/load order, and whether the target stock kernel expects it as a loadable module.

**Release gate: HOLD — DO NOT FLASH.** Build #310 is still compile/audit output only; no verified flashable boot image, Samsung signing/boot-chain acceptance, or runtime validation has been established.

## Follow-up: Build #310 config and module metadata inventory

The user inspected the Build #310 audit ZIP. The archive contains these relevant top-level metadata entries:

```text
System.map
configure.log
modules.order
modules.order-stock-baseline
vmlinux-program-headers.txt
vmlinux-section-headers.txt
vmlinux-stock-baseline-section-headers.txt
```

It does not contain a file literally named `.config`; however, inspection of the Build #310 workflow shows that the final generated `source/out/.config` is copied into the artifact as `evidence/kernel-config`. The artifact also contains `configure.log`, `modules.order`, `Module.symvers`, and the nine `.ko` outputs. The inventory did not identify `modules.builtin` or a generated runtime `modules.load` file in the artifact.

Therefore, the effective Build #310 configuration is preserved as `evidence/kernel-config`; the earlier wording that implied the final generated configuration was absent was incorrect. The remaining metadata gap is the built-in module inventory (`modules.builtin` and, if generated, `modules.builtin.modinfo`). Do not infer runtime loading from `modules.order` or from the presence of a `.ko` alone.

### Current question

Why are eight Build #310 modules outside the stock vendor `modules.load` inventory present in the artifact, and are they intended to be loadable modules, built-in replacements, or optional features? This remains unresolved pending order/config/source analysis.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: Build #310 modules.order comparison

The user extracted and compared the two files from the Build #310 audit ZIP.

### Build #310 modules.order

```text
kernel/kernel/trace/trace_mmstat.ko
kernel/drivers/tty/serial/8250/8250_of.ko
kernel/drivers/usb/gadget/udc/dummy_hcd.ko
kernel/drivers/power/supply/mt6359_battery.ko
kernel/drivers/mmc/host/sdhci.ko
kernel/drivers/mmc/host/sdhci-pltfm.ko
kernel/sound/soc/codecs/mt6359-accdet.ko
kernel/net/ipv4/tcp_westwood.ko
kernel/net/ipv4/tcp_htcp.ko
```

### Stock-baseline modules.order

The stock-baseline file contains the exact same nine entries in the exact same order. The user's `diff -u modules.order-stock-baseline modules.order` returned no differences.

### Interpretation

- All nine modules in the Build #310 artifact's `modules.order` were already present in the stock-baseline build's module order.
- This is evidence that the KSU build did not introduce these nine module entries relative to the supplied stock-baseline build.
- It does **not** prove that these modules are loaded by Samsung's normal boot configuration, that they are installed in the stock vendor partition, or that each one is required by this device. `modules.order` describes build output ordering, not the vendor's runtime module-load policy.
- The eight modules outside the stock vendor `modules.load` remain a packaging/load-policy question, but they should not be characterized as newly added by the KSU patch on the basis of this artifact comparison.
- The user's grep against `configure.log` for relevant config names returned no lines. No effective `.config` was identified in the ZIP inventory so far.

### Updated conclusion

The previous concern that the eight non-overlapping modules were newly introduced by Build #310 is not supported. The exact stock-baseline `modules.order` match indicates they were also emitted by the baseline build. Continue by tracing their Kconfig/defconfig selections and comparing the actual stock defconfig with the Build #310 configuration evidence.

**Release gate: HOLD — DO NOT FLASH.** Runtime loading, hardware behavior, boot image integration, and Samsung boot-chain acceptance remain untested or unestablished.

## Follow-up: Build #310 configuration provenance and module selection

The Build #310 workflow for run #310 (run ID `47496650669`, head commit `0a2bc65e53df74878ee32d4c39d980e559c35897`) was inspected directly from GitHub.

The workflow's `Configure LTE BEYE4 kernel` step explicitly states that it starts from the captured SM-T225 BEYE4 running-kernel configuration for BOTH the stock ABI baseline and the KernelSU build. It performs:

```bash
cp T225-stock-config.txt source/out/.config
source/scripts/config --file source/out/.config --enable KSU
source/scripts/config --file source/out/.config --enable KSU_MANUAL_HOOK
make ... olddefconfig
```

The same workflow later preserves/enforces `CONFIG_CC_OPTIMIZE_FOR_SIZE=y`. The build's stock-control and KernelSU configurations are compared in the workflow; earlier Build #310 evidence records only the six expected KSU-related config differences and zero unexpected non-KSU changes.

The repository's `T225-stock-config.txt` is therefore the exact seed configuration named by the Build #310 workflow, not an unrelated defconfig guess. Its relevant module settings include:

```text
CONFIG_TCP_CONG_WESTWOOD=m
CONFIG_TCP_CONG_HTCP=m
CONFIG_SERIAL_OF_PLATFORM=m
CONFIG_BATTERY_MT6359=m
CONFIG_SND_SOC_MT6359_ACCDET=m
CONFIG_USB_DUMMY_HCD=m
CONFIG_MMC_SDHCI=m
CONFIG_MMC_SDHCI_PLTFM=m
CONFIG_TCP_CONG_WESTWOOD=m
CONFIG_TCP_CONG_HTCP=m
CONFIG_SERIAL_OF_PLATFORM=m
CONFIG_BATTERY_MT6359=m
CONFIG_SND_SOC_MT6359_ACCDET=m
CONFIG_USB_DUMMY_HCD=m
CONFIG_MMC_SDHCI=m
CONFIG_MMC_SDHCI_PLTFM=m
```

The nine entries in Build #310 `modules.order` are unchanged relative to `modules.order-stock-baseline`. The configuration confirms that the named SDHCI, TCP congestion, USB dummy-HCD, MT6359 battery, MT6359 audio accessory-detect, and serial platform modules are selected as modules where their symbols are shown as `=m`. The module order itself supplies the nine output paths; `T225-stock-config.txt` supplies the captured stock configuration values.

### Interpretation

- The nine module outputs are not newly introduced by the KernelSU integration: Build #310 and stock-baseline `modules.order` are byte-for-byte identical.
- The Build #310 workflow intentionally seeds both builds from the captured running SM-T225 configuration, then enables KernelSU and its manual hooks.
- The original concern that eight of the nine modules were newly added by KSU is disproven.
- The stock vendor `modules.load` is a separate runtime loading list; the presence of modules in `modules.order` does not mean they are listed for vendor boot loading. Their normal runtime role/load path must still be checked where applicable.
- The final generated `source/out/.config` is preserved in the Build #310 artifact as `evidence/kernel-config` (the artifact does not use the literal filename `.config`). The remaining reproducibility improvement is to archive `modules.builtin` and `modules.builtin.modinfo` when generated, alongside the existing `modules.order` and `Module.symvers`.

**Release gate: HOLD — DO NOT FLASH.** This configuration provenance does not validate boot-image integration, runtime module loading, hardware behavior, or Samsung boot-chain acceptance.

## Follow-up: AP archive image inventory

The user inspected the original SM-T225 BEYE4 AP TAR.MD5 archive. The outer archive contains these image payloads:

```text
boot.img.lz4
recovery.img.lz4
super.img.lz4
userdata.img.lz4
vbmeta.img.lz4
dtbo.img.lz4
gz-verified.img.lz4
spmfw-verified.img.lz4
scp-verified.img.lz4
sspm-verified.img.lz4
tee-verified.img.lz4
tzar.img.lz4
vbmeta_system.img.lz4
```

No separate `vendor_boot`, `init_boot`, `vendor_dlkm`, `system_dlkm`, or `odm_dlkm` image was listed in the outer AP archive. The user's first grep for module paths returned no results because the AP archive stores compressed image payloads rather than loose `.ko` files.

The next investigation target is the contents of the stock `boot.img.lz4` ramdisk and its init configuration, after extracting/decompressing it read-only. The vendor partition remains the known location of the ten stock vendor modules already audited. Do not infer that the boot image contains modules until unpacked and inspected.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: stock boot image extraction

The user extracted the original `boot.img.lz4` from the SM-T225 BEYE4 AP archive to:

`$HOME/t225-ap-audit/boot-audit/boot.img.lz4`

Observed:
- File size: approximately 17 MiB
- SHA-256 of compressed LZ4 payload: `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df`
- Available tools: `lz4`, `unpack_bootimg`, and `file`
- `magiskboot` was not found in PATH.

Next step: decompress the LZ4 payload into a separate file and inspect its file type/hash before any unpacking. No boot image contents have been altered and no image has been flashed.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: stock boot image header audit

The user decompressed the stock AP's `boot.img.lz4` and inspected it with `file` and `unpack_bootimg`.

Observed:
- Android boot image format: **v2**
- Decompressed boot image size: 32 MiB
- SHA-256: `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`
- Kernel payload size: 15,842,433 bytes
- Ramdisk size: 1,480,439 bytes
- DTB size: 407,377 bytes
- Page size: 2,048 bytes
- Header OS version: 12.0.0
- Header OS patch level: 2025-05
- Header version: 2
- Recovery DTBO size: 0
- Product name: `SRPTL16A011`
- Boot command line identifies Tab A7 Lite platform.

The stock boot image therefore contains a kernel, a non-empty ramdisk, and a DTB. This header inspection does not yet reveal whether the ramdisk carries module-loading rules or additional kernel modules. The extracted image is being inspected read-only; no modifications or flashing were performed.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: stock boot payload extraction

The user successfully unpacked the stock boot image into three payload files:
- `kernel` — approximately 16 MiB
- `ramdisk` — approximately 1.5 MiB
- `dtb` — approximately 398 KiB

The available `unpack_bootimg` supports info and mkbootimg output formats. The current listing confirms the ramdisk payload is extracted as a single file, but its compression/archive format and contents have not yet been identified. No ramdisk extraction or modification has occurred.

Next read-only check: identify the ramdisk file format and inspect its first bytes, then select the matching decompressor/archive listing method.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: stock boot ramdisk format

The extracted stock boot ramdisk is gzip-compressed:
- `file` identifies it as gzip data.
- Magic bytes begin `1f 8b 08`.
- Available tools include `gzip` and `/system/bin/cpio`; no `magiskboot` or `lzop` was found in PATH.

Next step: validate gzip integrity and list the CPIO archive entries without extracting or modifying the original ramdisk. Its contents and any module-loading configuration remain unverified.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: stock boot ramdisk archive listing

The user verified gzip integrity successfully (`gzip -t` passed). Toybox CPIO identifies support for newc archives. A read-only archive listing showed these top-level entries:
`debug_ramdisk`, `dev`, `dpolicy`, `fstab.mt6765`, `fstab.mt8768`, `init`, `metadata`, `mnt`, `proc`, `second_stage_resources`, `sys`, `system`, and `system/etc/ramdisk/build.prop`.

The listing does not yet establish whether `init` is a file or directory, nor whether the archive contains kernel modules or module-loading scripts. Next step: extract this verified archive into a separate audit-only directory, then inventory file types and search the extracted tree. The original boot image and ramdisk remain untouched.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: extracted stock boot ramdisk inventory

The user extracted the verified gzip/newc ramdisk into a separate audit directory. The extracted tree contains only five regular files:
- `dpolicy`
- `fstab.mt6765`
- `fstab.mt8768`
- `init`
- `system/etc/ramdisk/build.prop`

A recursive search found no `insmod`, `modprobe`, `modules.load`, or `.ko` references in the extracted files. This is a limited ramdisk inventory result; it does not prove that the full Android boot process lacks module loading, because vendor init scripts and vendor partition contents are separate and have already shown module-loading rules.

Next step: inspect file types, sizes, fstab contents, and ramdisk build.prop. Do not execute the extracted `init` binary; only inspect it as data.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: stock ramdisk fstab and build metadata

The user inspected the extracted ramdisk:
- `init` is a stripped, statically linked 64-bit ARM Android executable (BuildID `82296f4543d11e3a9fb077d23f1150a3`); it was not executed.
- `dpolicy` is opaque binary data (4,833 bytes).
- `fstab.mt6765` and `fstab.mt8768` are ASCII text and appear identical in the supplied output. Both carry preprocessor provenance for the MT6765 fstab source.
- The fstab configures logical first-stage mounts for system, system_ext, vendor, product, and odm; userdata is F2FS with file-based encryption/metadata encryption options.
- Ramdisk build.prop identifies the target as Samsung SM-T225 / gta7lite / gta7litexx and fingerprint `samsung/gta7litexx/gta7lite:12/SP1A.210812.016/T225XXSBEYE4:user/release-keys`.
- The ramdisk bootimage properties report Android 12 / SDK 31 despite the device firmware context being described as Android 14. This is recorded as a metadata discrepancy to investigate, not proof by itself of a wrong image; no conclusion should be drawn without comparing the stock boot image against the exact AP and device build provenance.
- No kernel modules or module-loader directives were found in the extracted ramdisk file set.

Next read-only check: hash-compare the two fstab files, then inspect strings from the static `init` executable (without running it) for references to first-stage init, fstab selection, module loading, and boot configuration. Keep the opaque `dpolicy` untouched.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: stock first-stage init module-loader strings

The user confirmed `fstab.mt6765` and `fstab.mt8768` are byte-identical (SHA-256 `af47e02dbf3f2f8df28e69fc9748c59589f9cd68fef1193cb5698758658a1f39`).

Static string inspection of the extracted Android init binary (not executed) found first-stage module-loader references, including:
- `/lib/modules`
- `modules.load`, `modules.load.recovery`
- `modules.dep`, `modules.alias`, `modules.softdep`, `modules.options`, `modules.blocklist`
- `Unable to open /lib/modules, skipping module loading.`
- `Failed to load kernel modules`

This proves the init binary contains generic first-stage module-loading support. It does **not** prove this device's boot uses that path or that a `/lib/modules` directory exists in its ramdisk; the extracted ramdisk inventory did not show one. The stock vendor partition separately contains its own `/vendor/lib/modules` directory and init-driven vendor module loading rules.

The user also observed irrelevant web/UI strings embedded in the binary; those are not treated as init configuration evidence. The init binary SHA-256 is `f774211b6b32887fe9a68f506514627879445d4c0c6f92b84602af1d41f20d4c`.

Next step: inspect the actual vendor-side module metadata and first-stage module directory layout read-only, especially whether `/lib/modules` exists in any relevant partition or is supplied through a first-stage mount. Do not execute init or modify images.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: module directory placement across boot and vendor

The user generated a compact report from the stock partition images:
- Extracted boot ramdisk: no directories named `module*` or `lib*`.
- Stock vendor image: `/lib/modules` exists and contains the ten previously audited vendor modules plus `modules.alias`, `modules.dep`, `modules.load`, and `modules.softdep`.
- Stock vendor image: `/lib` is a large shared-library directory; its module subdirectory is explicitly present.
- Stock vendor image: `/etc/init` contains the vendor init RC scripts already inspected.
- Stock odm image: `/lib/modules` was not listed (the command output was empty).

This confirms the module directory is supplied by the vendor partition, not by the boot ramdisk or odm partition. The generic init binary contains first-stage module-loading code for `/lib/modules`, but no evidence yet shows that this path is active for this device's boot. The normal vendor RC rules load platform drivers from `/vendor/lib/modules` after vendor is mounted; the partition's internal filesystem path `/lib/modules` is exposed at runtime as `/vendor/lib/modules`.

Next read-only task: establish whether any first-stage init import/configuration points to a separate module directory before vendor is mounted. Search the already extracted system/vendor init RC files for `modules.load`, `/lib/modules`, `/vendor/lib/modules`, and all `import` directives, then classify references by normal boot versus factory/recovery. Do not execute init or modify images.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: classify module references through the MT6765 init import graph

The latest read-only grep output provides an import chain for the normal MT6765 vendor init configuration:
- `init.mt6765.rc` imports `init.connectivity.rc` and `init.project.rc`.
- `init.connectivity.rc` imports `init_connectivity.rc` and `init.connectivity.common.rc`.
- `init.project.rc` contains an `on early-init` `exec_background` invoking vendor `modprobe -a -d /vendor/lib/modules helloworld.ko trace_mmstat.ko` in the `vendor_modprobe` SELinux domain. This is a normal MT6765 init-import path, unlike the similarly named factory-only command in `factory_init.rc`.
- `init.mt6765.rc` has an active `on boot` FPSGO load: `insmod /vendor/lib/modules/fpsgo.ko`. The Mali, M4U, vcodec, and MJC lines in the inspected region are commented out.
- Imported connectivity RC files include normal boot/property-triggered loads for `wmt_drv.ko`, `connfem.ko`, Bluetooth, Wi-Fi, FM radio, and GPS from `/vendor/lib/modules`; exact triggers are retained in the source RC files (including boot and `vendor.connsys.driver.ready` property triggers).
- The explicit `factory_init.*` and `meta_init.*` connectivity loads belong to special factory/META init configurations and must not be counted as normal Android boot loads.
- No active normal-init reference to `met.ko`, nor a normal-init call to `init.insmod.sh` or a config file for it, was found in the searched extracted vendor/system RC files. `met.ko` remains listed in vendor `modules.load`, but its actual normal-boot loading path is unresolved.
- The system init reference to `/proc/sys/kernel/modprobe` is a comment explaining that generic kernel modprobe is disabled; it is not a vendor module-loading invocation.

This strengthens the static evidence for the normal vendor module load path, particularly `trace_mmstat` and `fpsgo`, and distinguishes it from factory/META paths. It does not prove successful runtime loading or device behavior. The five modules without `__ksymtab_strings` in the earlier full-vendor parser remain a parser-coverage caveat, though the 74 vendor-provided import matches were resolved through parsed exports with zero CRC mismatches.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: main init selects the vendor hardware RC dynamically

The extracted stock system `/etc/init/hw/init.rc` contains:
- `import /init.${ro.hardware}.rc`
- `import /vendor/etc/init/hw/init.${ro.hardware}.rc`

Therefore the normal vendor hardware init file is selected from the runtime `ro.hardware` property. The previously audited MT6765 module-load chain is applicable to normal boot only if the stock build's `ro.hardware` resolves to `mt6765`. The current grep output confirms the dynamic import expression, but does not itself establish the property value. Next verify `ro.hardware` in the stock vendor/system build properties or other authoritative build metadata before treating the MT6765 chain as fully selected.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: stock partition build-property lookup

A read-only lookup of `/build.prop` in the extracted stock images returned:
- system: no matching properties in that path;
- vendor: `ro.product.board=gta7lite` and `ro.board.platform=mt6765`;
- odm: no matching properties in that path.

Important distinction: `ro.board.platform=mt6765` supports the MT6765 platform identification, but it does not by itself prove that `ro.hardware=mt6765`. The main init imports `/vendor/etc/init/hw/init.${ro.hardware}.rc`, so the exact `ro.hardware` value must still be found in the appropriate property source (for example vendor build properties, ramdisk property files, or imported init property assignments). Until then, the MT6765 init-chain classification is strongly supported by board metadata but the dynamic import resolution remains unconfirmed.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: extracted property-file search and a conditional init trigger

A search across the already extracted ordinary files found only one property file: the stock boot ramdisk's `system/etc/ramdisk/build.prop`. No explicit `ro.hardware=` assignment was found in the extracted files.

The vendor init files `init.mt6765.rc` and `init.mt8768.rc` both contain a trigger at line 1037:
`on property:ro.board.platform=mt6753`.
This is a property-triggered action, not an assignment to `ro.board.platform` and not evidence that the device platform is MT6753. The stock vendor build properties previously read from the image reported `ro.board.platform=mt6765`, so this trigger would not match that value if it remains unchanged at runtime. The purpose of this trigger needs surrounding RC context before interpretation.

The main init's `ro.hardware` dynamic import remains unresolved. Do not equate `ro.board.platform` with `ro.hardware`.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: legacy MT6753 CPU governor trigger

The surrounding context for line 1037 in both `init.mt6765.rc` and `init.mt8768.rc` shows the same three-command action under `on property:ro.board.platform=mt6753`:
- change ownership of the interactive governor's `hispeed_freq`;
- set its mode to `0660`;
- write `1300000` to that node.

The two blocks are identical. This is a legacy CPU interactive-governor tuning trigger, not a module-loading action and not an assignment to `ro.board.platform`. Given the extracted vendor property `ro.board.platform=mt6765`, the trigger condition would not match unless the property is changed elsewhere at runtime. No such change has been established. It does not alter the previous evidence about the MT6765 module-load chain.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: connectivity driver names are property-expanded

The extracted vendor init files contain dynamic module paths:
- `bt_drv_${ro.vendor.bt.platform}.ko`
- `${ro.vendor.wlan.chrdev}.ko`
- `wlan_drv_${ro.vendor.wlan.gen}.ko`
- `fmradio_drv_${ro.vendor.fm.platform}.ko`
- `${ro.vendor.gps.chrdev}.ko`

These occur in factory/META connectivity RC files, while the normal vendor init files separately load the corresponding Bluetooth, WLAN, FM, and GPS drivers on the `vendor.connsys.driver.ready=yes` property (as previously audited). The extracted text search found no `setprop ro.vendor.*` defaults for these properties. Therefore the exact expanded module names are not yet established from the available extracted RC text. The stock vendor module directory and module dependency metadata remain the authoritative static inventory; do not infer runtime property values from filenames alone.

**Release gate: HOLD — DO NOT FLASH.**

## Follow-up: connectivity module-name mapping inferred from stock filenames

The extracted normal vendor init scripts use these property-expanded paths:
- `bt_drv_${ro.vendor.bt.platform}.ko`
- `${ro.vendor.wlan.chrdev}.ko`
- `wlan_drv_${ro.vendor.wlan.gen}.ko`
- `fmradio_drv_${ro.vendor.fm.platform}.ko`
- `${ro.vendor.gps.chrdev}.ko`

No matching property assignments were found in the extracted vendor `/etc` and init RC text. Comparing the templates with the ten actual stock vendor module filenames yields the following **filename-based inference only**:
- Bluetooth platform suffix: `connac1x`
- WLAN character-device module: `wmt_chrdev_wifi`
- WLAN generation suffix: `gen4m`
- FM platform suffix: `mt6631`
- GPS character-device module: `gps_drv`

This mapping makes the dynamic paths consistent with the stock module inventory, but does not independently prove the runtime property values. Runtime property inspection or the exact property source would be needed for that. The normal init RCs and static module inventory remain consistent at the filename level.

**Release gate: HOLD — DO NOT FLASH.**


## Follow-up: SM-T225 bootloader Fastboot transport confirmation

**Date:** 2026-12-05  
**Device:** Samsung SM-T225 / gta7lite  
**Host/tool:** TECNO POVA 5 with Bugjaeger  
**Mode observed:** tablet screen displayed `Entering fastboot mode`

The user connected the tablet to Bugjaeger while it was in the Fastboot screen. Bugjaeger displayed a device serial number and successfully executed a bootloader Fastboot variable request. The serial number is intentionally redacted from this repository report.

User-provided response:

```text
(bootloader) serialno: [REDACTED]
(bootloader) is-userspace: no
all: Done!!
Finished. Total time: 0.001s
```

A subsequent request:

```text
fastboot getvar product
```

returned:

```text
getvar:product
FAILED (remote: 'GetVar Variable not found')
Finished. Total time: 0.001s
```

### Interpretation

- **Fastboot transport: CONFIRMED.** The tablet is detected by Bugjaeger and the bootloader returned a response to a Fastboot `getvar` request.
- **Bootloader Fastboot, not fastbootd: CONFIRMED** by `is-userspace: no`.
- **Product variable: NOT EXPOSED.** The `product` variable is unsupported or unavailable on this bootloader; this does not mean Fastboot is broken.
- **Write/flash capability: NOT TESTED.** No unlock, flash, erase, boot, or partition-changing command was run.
- **Recovery capability: PARTIALLY IMPROVED, NOT VALIDATED.** Fastboot is now a confirmed communication interface, but the set of permitted commands, partition access, and ability to recover a failed boot have not been established.
- The serial number is not retained in the report to avoid publishing a device identifier.

### Next safe audit step

Continue with read-only bootloader capability discovery only. Do not infer flash permissions from successful `getvar serialno`. Any later command must be explicitly classified as read-only before use. No write operation is authorized by this result.

**Release gate: HOLD — DO NOT FLASH.**


## Follow-up: Build #310 artifact configuration correction and next-build inventory improvement

A direct inspection of the exact Build #310 workflow at commit `0a2bc65e53df74878ee32d4c39d980e559c35897` confirmed that the final generated configuration is copied after the build:

```bash
cp source/out/.config evidence/kernel-config
```

Therefore, although the artifact does not use the literal filename `.config`, the final generated configuration **is present** as `evidence/kernel-config`. Earlier wording in this report that implied the final generated config was absent has been corrected.

The workflow already archives:
- `evidence/kernel-config` — final generated KSU configuration
- `evidence/modules.order` — loadable-module build ordering
- `evidence/Module.symvers` — exported symbol/CRC database
- compiled `.ko` files and module metadata

The Build #310 artifact inventory did not identify `modules.builtin` or `modules.builtin.modinfo`. These files distinguish drivers linked into `vmlinux` from loadable `.ko` outputs and are useful for resolving the difference between the build output inventory and the stock vendor module list.

### CI change prepared for the next build

Workflow `.github/workflows/t225-beye4-kernelsu-compile-test.yml` on branch `work/t225-beye4-lld-validation` was updated in commit:

`6ebf14c66a69014dc0075b79cb4960e322f96f80`

The archive step now conditionally copies generated `modules.builtin` and `modules.builtin.modinfo` into the evidence artifact and writes `builtin-module-inventory.txt` with presence/absence and SHA-256 records. The workflow distinguishes built-in module metadata from standalone loadable modules.

This workflow-only commit does not change kernel source, configuration, KSU integration, or device images. No compile run was started as part of this metadata-only change; the workflow's push filter ignores changes to its own workflow file, and it remains manually dispatchable.

### Next audit

On the next compile-only run, inspect the archived built-in module inventory and reconcile:
1. modules linked into `vmlinux`;
2. modules emitted as `.ko` in `modules.order`;
3. modules explicitly loaded by stock vendor init rules / `modules.load`;
4. modules that are not present in the stock vendor module directory.

This is an inventory and packaging audit only. It does not authorize adding/removing drivers or loading modules on the tablet.

**Release gate: HOLD — DO NOT FLASH.**
