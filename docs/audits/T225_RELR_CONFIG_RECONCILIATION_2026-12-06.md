# SM-T225 BEYE4 — RELR configuration reconciliation

Date: 2026-12-06  
Target: SM-T225 LTE, T225XXSBEYE4, Linux 4.19.191  
Evidence: Build #314 artifact downloaded locally and verified against GitHub artifact digest  
Branch: `audit/t225-pmic-export-resolution`

## Scope

Read-only review of the RELR-related configuration discrepancy. No kernel source, build configuration, toolchain, active workflow, or device state was changed.

## 1. Observed discrepancy

Build #314's `stock-vs-build-config-diff.txt` reports:

```text
CONFIG_TOOLS_SUPPORT_RELR: stock=y | build=<missing>
```

The same artifact's generated stock-control and KernelSU `.config` files contain none of:
- `CONFIG_TOOLS_SUPPORT_RELR`
- `CONFIG_ARCH_HAS_RELR`
- `CONFIG_RELR`

The diagnostic recorded:
- default selected GNU `aarch64-linux-gnu-nm` / `aarch64-linux-gnu-objcopy` probe: exit 1;
- pinned LLVM `llvm-nm` / `llvm-objcopy` probe: exit 0.

This proves a tool-pair capability difference in the diagnostic. It does not prove that the produced Image uses RELR relocation packing.

## 2. Meaning and limits

In upstream Linux versions where `CONFIG_RELR` is available, RELR packing depends on both architecture support and `CONFIG_TOOLS_SUPPORT_RELR`; the tool capability check is associated with the selected CC/LD/NM/OBJCOPY utilities. The upstream documentation describes the requirement for compatible linker, NM, and OBJCOPY tools.

References:
- LKDDb `CONFIG_TOOLS_SUPPORT_RELR`: https://cateee.net/lkddb/web-lkddb/TOOLS_SUPPORT_RELR.html
- LKDDb `CONFIG_RELR`: https://cateee.net/lkddb/web-lkddb/RELR.html
- Linux Kconfig history explaining the NM/OBJCOPY capability check: https://lkml.rescloud.iu.edu/hypermail/linux/kernel/1908.0/06847.html

These references describe upstream Kconfig history and later kernels; they are not proof that every detail maps unchanged to Samsung's 4.19.191 tree.

## 3. Interpretation for this target

- The stock device's exported config contains `CONFIG_TOOLS_SUPPORT_RELR=y`.
- Build #314's generated configs omit that symbol.
- The artifact's diagnostic shows that the default GNU utility pair fails the probe while the pinned LLVM pair passes.
- No `CONFIG_RELR` or `CONFIG_ARCH_HAS_RELR` entry appears in either generated build config.
- The artifact does not include `vmlinux` or a relocation-section report sufficient to establish whether RELR-packed dynamic relocations were emitted.

Therefore the correct classification is **configuration/probe discrepancy; runtime and image-format impact not established**. Do not force the symbol on, switch production tool variables, or change linker flags based only on the diagnostic.

## 4. Next static checks

Before considering any change:
1. Inspect the exact Samsung 4.19.191 `init/Kconfig`, `arch/Kconfig`, `arch/arm64/Kconfig`, and `scripts/tools-support-relr.sh` from the exact source assembly used by Build #314.
2. Determine whether `CONFIG_TOOLS_SUPPORT_RELR` is defined in that source revision or is only present in the device's exported config.
3. Trace the exact Kconfig evaluation environment and the values of `CC`, `LD`, `NM`, and `OBJCOPY` used during `olddefconfig`.
4. If RELR support exists in the source, inspect the actual final ELF dynamic relocation sections and linker command before deciding whether the output format differs from stock.
5. Keep stock-control and KernelSU configs identical outside the six KernelSU options.

## Verdict

- Config discrepancy: **CONFIRMED**
- LLVM utility pair passes the diagnostic: **CONFIRMED**
- Default GNU utility pair passes the diagnostic: **NO**
- RELR packing enabled in Build #314: **NOT ESTABLISHED**
- Need for a production toolchain/configuration change: **NOT ESTABLISHED**
- Source or build changes applied: **NONE**

This is a documentation-only audit. Build #319 is unaffected.
