# SM-T225 BEYE4 — offline validation matrix

Date: 2026-12-01  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225), T225XXSBEYE4, Linux 4.19.191  
Latest successful offline evidence: GitHub Actions run 199, commit `77969e782bc99df5f25b8cf74a685b4c21dd61f4` (artifact `15467492099`). Earlier compile and preflight evidence is retained in runs 193 and 198.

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

## Completed offline checks (run #199)

- **Kernel image:** `Image.gz` passes gzip integrity; ARM64 Image magic is present at offset `0x38`; embedded release is `4.19.191`; text offset is `0x80000`; decompressed image size is 32,583,696 bytes.
- **DTB:** `dtc` successfully decompiles the generated DTB. Its compatible strings identify `Samsung,Tab-A7-Lite EUR OPEN 00` and `Mediatek,MT8768T`.
- **Modules:** all nine `.ko` files are archived. Every file is ELF64 little-endian AArch64 and has `vermagic=4.19.191 SMP preempt mod_unload modversions aarch64`. The metadata audit reports 452 undefined-symbol references across the modules; all 452 names are present in the build's `Module.symvers` (12,601 exported-symbol entries). This is static symbol-table coverage, not proof of runtime module loading.
- **Module metadata and dependency graph:** `sdhci-pltfm.ko` declares `depends=sdhci`; the remaining modules have no declared module dependency. An offline `depmod -e -F System.map` pass generated `modules.dep` with the expected `sdhci-pltfm.ko → sdhci.ko` edge and emitted no unresolved-symbol diagnostics. It did warn that `modules.builtin` and `modules.builtin.modinfo` were not included in the evidence archive, so this is a partial generated dependency graph, not a complete stock-firmware module-tree validation. No stock module manifest/dependency tree is available for comparison.
- **ABI:** stock-vs-build `module_layout` symtypes comparison passes; MODPOST succeeds. This does not prove that modules load on the tablet.
- **KSU:** driver reports UAPI 5, matching the selected KernelSU Next Stable Manager target (3.4.2, build 33355, UAPI 5). Driver source remains pinned to `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.

Artifact hashes from run #199:

| Output | SHA-256 |
|---|---|
| `Image.gz` | `d5225e8f2db4bca2dfc1e6383028bd1e0124fc8b0cfda4f6fc4c69ab652fb9ff` |
| DTB | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |

## CI audit-script corrections

The image-header audit was corrected after a `pipefail`/SIGPIPE issue in run #195. The DTB compatible-string check was corrected after run #197 searched for a `model =` property that this DTS does not provide. The module metadata audit was hardened after review identified early-closing `grep -q`/`head` pipelines that could also trigger SIGPIPE. Run #199 completed successfully with all three corrections in place.

## Checks that cannot be completed without the SM-T225

- Bootloader acceptance and successful hand-off to the kernel.
- Early boot, initramfs/root filesystem mount, and Android userspace startup.
- Actual panel, touch controller, Wi-Fi, Bluetooth, LTE/modem, audio, cameras, USB, and storage operation.
- Runtime module loading in the vendor environment.
- Suspend/resume, thermal throttling, charging, battery behavior, and sustained stability.
- Real-world performance and regression testing.

## Release gate

Before describing the build as device-tested, all offline checks above must pass and the exact stock firmware baseline must be matched. Even then, without a physical SM-T225 test, the honest status remains **static-preflighted / unverified on hardware**, not boot-tested or ready for use.


## Important DTBO clarification (2026-12-01)

A deeper inspection of the run #199 artifact's decompiled `mt8768t_gta7lite_eur_open_00.dtb` shows that this board-specific blob is a **device-tree overlay (DTBO)**, not a standalone base DTB. Its structure contains `fragment@...` nodes, `__fixups__`, `__local_fixups__`, `__symbols__`, and `dtbo-hw_rev` metadata. The compatible strings identify the Samsung Tab A7 Lite / MT8768T target, but they do not prove that the matching base device tree is present or correctly paired.

Therefore, the earlier wording “DTB validation passed” was too broad. What passed in run #199 was decompilation and compatible-string detection of the overlay blob. It did **not** validate the base DTB, the complete DTBO/base-tree pairing, or the stock BEYE4 boot image.

The CI audit is being corrected to identify this artifact explicitly as a DTBO overlay and to require overlay-specific structure: hardware-revision metadata, fragment nodes, fixups, symbols, and target compatible strings. The resulting evidence file is `dtbo-overlay-audit.txt`. A successful rerun will validate the overlay structure only.

## Exact stock boot-image baseline — pending

No exact stock BEYE4 `boot.img`, `vendor_boot.img` (if present in the firmware package), base DTB, or stock `dtbo.img` is included in the run #199 compile-only artifact or the repository branch. The current build artifact contains the kernel `Image.gz`, the board DTBO overlay, modules, and static audit evidence only.

Without the exact stock firmware images, this project cannot compare boot-image header version, page size, kernel/ramdisk offsets, cmdline, base-DTB placement, DTBO table metadata, or the stock overlay pairing. These checks remain pending and must not be inferred from the kernel build.

## Corrected release status

- Kernel compile and offline ARM64 image/module checks: **passed** in run #199.
- Samsung board DTBO overlay structural check: corrected CI audit pending rerun.
- Base DTB / DTBO pairing and exact BEYE4 boot-image metadata: **not yet validated**.
- Physical SM-T225 boot and peripheral testing: **not performed**.

The overall status remains **compile-verified / partially static-preflighted / unverified on hardware**. No bootability or device-readiness claim is made.
