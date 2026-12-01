# SM-T225 BEYE4 — offline validation matrix

Date: 2026-12-01  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225), T225XXSBEYE4, Linux 4.19.191  
Baseline build evidence: GitHub Actions run 193, commit `cdf7a28affc713af14c03c3fd195875c84f62b41`

## Purpose and limit

This matrix separates checks that can be performed on a build server from checks that require the actual tablet. Static checks can eliminate packaging, architecture, ABI, configuration, and device-tree mistakes. They cannot prove that Samsung's boot chain accepts the kernel or that the physical peripherals work.

A generic ARM64 QEMU machine is not an SM-T225/MT8768T emulator. Booting an image under `virt` would not validate this tablet's clocks, regulators, PMIC, display, touch, modem, storage, or power-management paths.

## Verified against the captured stock configuration

The stock config and KernelSU build config agree on the module framework settings:

- `CONFIG_MODULES=y`
- `CONFIG_MODULE_UNLOAD=y`
- `CONFIG_MODVERSIONS=y`
- `# CONFIG_MODULE_SIG is not set`
- `# CONFIG_MODULE_COMPRESS is not set`

The nine module outputs recorded in build #193 correspond to stock-config module selections:

| Built module | Stock config selection |
|---|---|
| `drivers/mmc/host/sdhci-pltfm.ko` | `CONFIG_MMC_SDHCI_PLTFM=m` |
| `drivers/mmc/host/sdhci.ko` | `CONFIG_MMC_SDHCI=m` |
| `drivers/power/supply/mt6359_battery.ko` | `CONFIG_BATTERY_MT6359=m` |
| `drivers/tty/serial/8250/8250_of.ko` | `CONFIG_SERIAL_OF_PLATFORM=m` |
| `drivers/usb/gadget/udc/dummy_hcd.ko` | `CONFIG_USB_DUMMY_HCD=m` |
| `kernel/trace/trace_mmstat.ko` | `CONFIG_TRACE_MMSTAT=m` |
| `net/ipv4/tcp_htcp.ko` | `CONFIG_TCP_CONG_HTCP=m` |
| `net/ipv4/tcp_westwood.ko` | `CONFIG_TCP_CONG_WESTWOOD=m` |
| `sound/soc/codecs/mt6359-accdet.ko` | `CONFIG_SND_SOC_MT6359_ACCDET=m` |

This establishes that the generated module list is consistent with the captured stock `.config`; it does **not** establish that each module is loaded on every boot or that the stock firmware's module search paths and dependency files match.

## Offline checks to complete

1. **Kernel image:** decompress `Image.gz`; validate the ARM64 Image magic, embedded Linux release, text offset, and image-size header fields.
2. **DTB:** parse with `dtc`; confirm the Samsung Tab A7 Lite model and MT8768T compatible identifiers; review the board's chosen DTS and included PMIC/clock/regulator nodes.
3. **Modules:** archive every generated `.ko`; check AArch64 ELF class/machine, exact `vermagic`, module metadata, undefined-symbol set, and hashes.
4. **Module dependency graph:** run `depmod` against the archived modules and matching `System.map`; inspect `modules.dep`, aliases, and unresolved-symbol reports. Compare the resulting graph with stock module manifests if those are available.
5. **ABI:** retain the passing stock-vs-build `module_layout` symtypes comparison and MODPOST results; do not infer runtime load success from CRC matches alone.
6. **KSU:** keep the driver UAPI at version 5 to match the selected Stable Manager APK UAPI 5; verify the exact pinned source commit and build-time feature flags.
7. **Boot-image metadata:** if an exact stock BEYE4 boot image and its header metadata are available, inspect format, page size, header version, kernel/ramdisk offsets, cmdline, and DTB placement offline. This is inspection only, not a repackaging or flashing step.

## Current CI audit-script correction

Run #195 compiled the kernel, but its additional image-header preflight step failed because a short-reading `dd` pipeline closed gzip's stdout early under `pipefail` (SIGPIPE). This is an audit-script error, not a kernel compiler error. The check has been changed to decompress the complete gzip stream in Python before validating the ARM64 header and embedded release. The corrected workflow is being rechecked in subsequent CI runs.

Until that rerun completes, image-header, DTB-decompile, and module-archive preflight results are pending. Do not mark those checks as passed based only on the earlier compile result.

## Checks that cannot be completed without the SM-T225

- Bootloader acceptance and successful hand-off to the kernel.
- Early boot, initramfs/root filesystem mount, and Android userspace startup.
- Actual panel, touch controller, Wi-Fi, Bluetooth, LTE/modem, audio, cameras, USB, and storage operation.
- Runtime module loading in the vendor environment.
- Suspend/resume, thermal throttling, charging, battery behavior, and sustained stability.
- Real-world performance and regression testing.

## Release gate

Before describing the build as device-tested, all offline checks above must pass and the exact stock firmware baseline must be matched. Even then, without a physical SM-T225 test, the honest status remains **static-preflighted / unverified on hardware**, not boot-tested or ready for use.
