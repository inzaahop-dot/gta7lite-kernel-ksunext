# Build #311 follow-up — RELR probe and duplicate exports

Run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47553954695
Branch: `work/t225-beye4-lld-validation`
Build commit: `8a215d1099d4fd800d42d93d42a9d3ac4cd4adb9`

## RELR discrepancy: root-cause direction established

The captured SM-T225 config contains `CONFIG_TOOLS_SUPPORT_RELR=y`; the Build #311 generated config does not. The same omission is present in the stock-control and KernelSU configurations, so it is not caused by enabling KernelSU.

Confirmed from the repository:
- The workflow sets `CC=clang`, `CROSS_COMPILE=aarch64-linux-gnu-`, and pins `LD=ld.lld`.
- The workflow does not explicitly set `NM` or `OBJCOPY` in either the main configure step or the stock-control script.
- The pinned toolchain archive contains `llvm-nm` and `llvm-objcopy`.
- The captured stock config contains `CONFIG_TOOLS_SUPPORT_RELR=y`, but does not contain `CONFIG_RELR`.

The upstream Kconfig probe for `TOOLS_SUPPORT_RELR` runs `scripts/tools-support-relr.sh` with `CC`, `LD`, `NM`, and `OBJCOPY`. The test compiles a tiny object, links it with `--pack-dyn-relocs=relr`, then checks that NM emits no diagnostic and that OBJCOPY can convert the result. The upstream documentation notes that LLVM NM/OBJCOPY are compatible; GNU NM can print an error for RELR while still exiting successfully, which is why the script checks stderr.

Likely explanation: Kbuild is getting the linker from the explicit LLD override but is deriving NM/OBJCOPY from the cross-prefix, so the capability probe is likely using GNU cross tools instead of the available LLVM tools. This is a strong evidence-based hypothesis, not yet a confirmed execution trace of the exact resolved `NM` and `OBJCOPY` command paths.

Important scope:
- `TOOLS_SUPPORT_RELR` is a tool-capability probe, not itself the switch that packs kernel relocations.
- The captured device config has no `CONFIG_RELR` entry. Do not equate the missing capability flag with proof that the CI image uses a different relocation format.
- Do not force the symbol to `y` or change linker/tool selection without a controlled diagnostic. First record the resolved `CC`, `LD`, `NM`, and `OBJCOPY` values and run the existing probe once with the current defaults and once with the pinned LLVM NM/OBJCOPY. Compare generated config and image evidence before considering any build change.

## Duplicate exports: prior root-cause audit applies

Build #311 repeats the same three warnings in stock-control and KernelSU builds:
- `tpd_get_boot_mode`: built-in MT6357 battery common object and MT6359 battery module
- `accdet_read_audio_res` and `accdet_late_init`: built-in MT6357 ACCDET and MT6359 ACCDET module

The existing Build #263 source audit traced these to the mixed stock configuration (`CONFIG_BATTERY_MT6357=y`, `CONFIG_BATTERY_MT6359=m`, `CONFIG_SND_SOC_MT6357_ACCDET=y`, `CONFIG_SND_SOC_MT6359_ACCDET=m`). They are inherited baseline warnings, not KernelSU regressions. No exports or PMIC options should be removed merely to silence MODPOST.

## Built-in inventory

Build #311 archived `modules.builtin` with SHA-256:
`1aece5a5777508e2ea4b98a8a89c17cbedd75b4fd43e120850a2d4618c87c9e4`

`modules.builtin.modinfo` was absent or empty. This is recorded as an inventory limitation, not a build failure.

## Next audit-only action

Add a non-mutating CI diagnostic that records the resolved tool paths and executes the RELR capability probe with:
1. the current Kbuild defaults;
2. the pinned `llvm-nm` and `llvm-objcopy`.

Do not alter the kernel source, force Kconfig values, or change the production build tools until the diagnostic output is reviewed.

## Gate

**BUILD #311 PASS. RELR tool-probe mismatch under investigation. Duplicate exports classified as inherited stock baseline. Built-in/loadable module mapping still open. BOOT COMPATIBILITY NOT PROVEN. HOLD — DO NOT FLASH.**
