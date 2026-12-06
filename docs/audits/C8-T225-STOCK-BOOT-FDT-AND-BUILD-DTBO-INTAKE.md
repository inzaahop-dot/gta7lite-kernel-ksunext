# C8 — T225 stock boot FDT and build DTBO intake audit

**Status: INCOMPLETE / HOLD**  
**Target:** Samsung Galaxy Tab A7 Lite LTE, SM-T225 (gta7lite), stock Android 14 firmware family T225XXSBEYE4  
**Kernel build reference:** Build #336, compile-only run [47648415290](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47648415290)  
**Branch:** work/t225-beye4-lld-validation

## Purpose

Record the newly recovered on-device stock boot DTB and the build-side DTBO evidence. This report is an intake record, not a compatibility verdict. No image was modified and no device partition was accessed or changed.

## User-provided Termux evidence

### Stock boot image

The local read-only inspection of ~/t225-ap-audit/boot-audit/boot.img reported:

- Android boot magic: ANDROID!
- Boot header version: 2
- Product name: SRPTL16A011
- Kernel size: 15,842,433 bytes
- Ramdisk size: 1,480,439 bytes
- DTB container size: 407,377 bytes
- DTB load address: 0x47880000
- Kernel command line includes androidboot.hardware=mt6765
- OS patch level: 2025-05

The extracted DTB container has a 64-byte prefix. The FDT header begins at byte offset 64:

| Field | Observed value |
|---|---:|
| Container size | 407,377 bytes |
| Prefix before FDT | 64 bytes |
| FDT magic | d00dfeed |
| FDT total size | 407,313 bytes |
| Structure offset | 56 |
| Strings offset | 390,252 |
| FDT version | 17 |
| Boot CPU ID | 16 |
| FDT end offset | 407,377 |

The extracted standalone FDT is ~/stock-base-fdt.dtb, 407,313 bytes, SHA-256:

~~~
9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52
~~~

The original container was retained unchanged. The earlier failed dtc invocation against the whole container is explained by the 64-byte prefix; it is not evidence that the embedded FDT is corrupt.

### Build-side Device Tree object

The local build-side file ~/t225-audit325/mt8768t_gta7lite_eur_open_00.dtb has:

- Size: 37,357 bytes
- FDT magic at offset 0
- FDT total size: 37,357 bytes
- FDT version: 17
- SHA-256: 6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31

Its strings include fragment@0, __overlay__, and the root-compatible text Samsung,Tab-A7-Lite EUR OPEN 00 / Mediatek,MT8768T. This is structurally an overlay, not a standalone base tree. It must not be compared to the stock base DTB as though both were equivalent full device trees.

The user also inspected target-dtbo.dts (42,508 bytes). Its fragments use placeholder target = <0xffffffff> entries, with overlay fixups expected to resolve those placeholders. The separate DTS decompilation emitted warnings such as reg_format, unit_address_vs_reg, and interrupts_property. Such standalone-overlay warnings are not, by themselves, proof of a malformed DTBO.

## Important unresolved platform identity discrepancy

The stock boot DTB strings and kernel command line identify MT6765 / mediatek,MT6765. The build-side overlay identifies Mediatek,MT8768T and the Tab A7 Lite EUR OPEN 00 board description.

This discrepancy is not resolved by the current evidence. It may reflect platform-family naming and board-specific overlay conventions, but that explanation must not be assumed. The exact stock base DTB and overlay must be compared structurally, including target fixups and referenced symbols, before making a compatibility claim.

## Required follow-up evidence

1. Decompile the extracted standalone stock-base-fdt.dtb successfully and retain the complete dtc diagnostics.
2. Decompile the overlay and extract its __fixups__, __local_fixups__, __symbols__, fragment targets, and fragment count.
3. Check every external fixup symbol referenced by the overlay against the stock base DTB's __symbols__.
4. Check every target-path (if any) against an actual node in the stock base tree.
5. Where a symbol resolves, compare its resolved base-tree path and relevant parent cell properties with the overlay fragment's assumptions.
6. Keep unresolved targets explicitly unresolved; do not infer phandle compatibility from matching strings or from the successful compile.
7. Record the exact base FDT hash and overlay hash in the final audit.

## Current conclusion

- **Confirmed:** a valid FDT begins at offset 64 in the recovered stock boot DTB container.
- **Confirmed:** the standalone stock FDT was extracted with the hash above.
- **Confirmed:** the build-side 37,357-byte object is an overlay structure, not the base DTB.
- **Not yet confirmed:** overlay fixup resolution against the exact stock base tree.
- **Not yet confirmed:** DTBO application, kernel boot, runtime hardware operation, or KernelSU Next functionality on the tablet.

**Release gate remains HOLD.** Build #336 is a successful compile-only result; it is not device validation. No flashable package or installation procedure is authorized by this report.
