# Build #311 — Final static audit addendum

- Workflow run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47553954695
- Job: `compile-ksu-kernel`
- Branch: `work/t225-beye4-lld-validation`
- Commit built: `8a215d1099d4fd800d42d93d42a9d3ac4cd4adb9`
- Workflow conclusion: `success`

## Confirmed results

- Stock-control and KernelSU `Module.symvers`: 12,601 exported symbols each; zero missing symbols, zero CRC mismatches, zero conflicting duplicate names.
- Stock-control vs KernelSU configuration parity: six KSU-related changes; zero unexpected non-KSU changes between those two CI outputs.
- Kernel image: gzip integrity and ARM64 image magic passed; release string is `4.19.191-28847731-abT225XXSBEYE4`.
- DTBO: decompilation, Samsung/MT8768T compatibility markers, overlay fixups and symbols passed; 61 root fragments and 9 nested local-fixup fragment records.
- KernelSU image is 57,170 bytes larger compressed and 196,608 bytes larger decompressed than the CI stock-control image.
- `modules.builtin` was archived. `modules.builtin.modinfo` was absent or empty.

## Open findings

### 1. RELR capability/config discrepancy — investigate before any boot-readiness conclusion

The archived comparison against the tablet's captured `/proc/config.gz` reports:
- Device: `CONFIG_TOOLS_SUPPORT_RELR=y`
- CI KernelSU output: option absent

The CI stock-control configuration also lacks this option, so this is not introduced by enabling KernelSU. It is a difference between the captured device configuration and both CI-generated configurations.

The option is toolchain-capability detection in Kconfig. Build #311 used pinned Android Clang 11.0.1 / r383902 and pinned LLD. The available configure log only confirms `olddefconfig` completed; it does not record the RELR detection test result. Do not force the option on without checking the exact vendor Kconfig test and toolchain support. Next audit should identify why the capability test evaluates differently and whether this changes any relevant arm64 kernel output.

### 2. Duplicate exported symbols

The build still emits three duplicate-export warnings:
- `tpd_get_boot_mode` in `mt6359_battery.ko` and `vmlinux`
- `accdet_read_audio_res` in `mt6359-accdet.ko` and `vmlinux`
- `accdet_late_init` in `mt6359-accdet.ko` and `vmlinux`

The archived audit shows matching CRC values for each pair. Matching CRCs do not establish that loading both providers at runtime is safe. Check stock module packaging, built-in/module configuration, and normal init load paths before classifying these warnings.

### 3. Built-in module metadata

`modules.builtin` is present, while `modules.builtin.modinfo` is absent or empty. Compare this with the exact kernel tree's expected generated outputs and record which drivers are built-in versus loadable. Do not infer runtime loading from the inventory alone.

## Boot-image boundary

Build #311 produced a kernel image, DTB and module evidence; it did not produce a rebuilt Samsung `boot.img`, Samsung-signed image, or validated install package. Static image checks do not establish boot success, bootloader acceptance, AVB/signature compatibility, or device runtime behavior.

## Gate

**BUILD PASS — STATIC AUDIT INCOMPLETE — HOLD / DO NOT FLASH.**

Next work: resolve the RELR configuration discrepancy, then complete built-in/loadable/vendor module mapping and boot-container compatibility review. No device-side boot test or flashing is authorized by these results.
