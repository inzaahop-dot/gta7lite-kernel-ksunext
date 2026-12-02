# Build #263 toolchain/config parity audit — 2026-12-02

## Scope

Compared the pinned stock configuration snapshot `T225-stock-config.txt` with the generated configuration archived in Actions run #263, and checked the actual linker identity recorded in both build logs.

## Findings

### 1. Linker differs from stock

The stock snapshot contains:

- `CONFIG_LD_IS_LLD=y`
- `CONFIG_CC_IS_CLANG=y`
- Clang version 11.0.1 (recorded in the stock config header)

The Build #263 generated config does not contain `CONFIG_LD_IS_LLD`. Both `kernel-build.log` and `stock-baseline-build.log` explicitly show the linker executable as:

`toolchain/bin/aarch64-linux-gnu-ld`

and emit GNU ld diagnostics such as `-z norelro ignored` and `LOAD segment with RWX permissions`. This is not LLD. Therefore the CI build's linker environment is not the same as the stock environment represented by the device config.

This difference applies equally to the stock-config control build and KernelSU build in run #263. Their mutual ABI comparison remains useful, but it does not establish parity with the stock LLD-linked kernel.

### 2. RELR capability flag

The stock snapshot has `CONFIG_TOOLS_SUPPORT_RELR=y`; the generated CI config omits it. In this kernel tree, `TOOLS_SUPPORT_RELR` is a hidden tool capability probe in `init/Kconfig`, evaluated using the selected CC/LD/NM/OBJCOPY tools. The CI's GNU linker/tool set therefore does not reproduce the stock capability result.

However, neither the stock snapshot nor the archived CI config has `CONFIG_RELR` or `CONFIG_ARCH_HAS_RELR` enabled. The available evidence does **not** show that RELR relocation packing was enabled in the stock kernel. The missing capability flag is a toolchain-parity difference, not evidence that the kernel image's RELR feature was active.

### 3. LTO is not an effective config difference

The stock snapshot explicitly records `# CONFIG_LTO_CLANG is not set` and `CONFIG_LTO_NONE=y`. The CI generated config omits the disabled `CONFIG_LTO_CLANG` line but retains `CONFIG_LTO_NONE=y` and `CONFIG_ARCH_SUPPORTS_LTO_CLANG=y`.

The earlier nine-difference report treated an omitted disabled boolean as different from explicit `n`. Semantically, LTO is disabled in both. This item is a config-diff normalization artifact, not a functional LTO change.

## Impact

- The six-option KSU-vs-stock-control parity result remains valid for the two Build #263 outputs, which used the same CI toolchain.
- The 12,601-symbol ABI comparison and module CRC checks remain valid for that CI build pair.
- They do not prove full toolchain parity with the shipped BEYE4 kernel because the CI linked with GNU `aarch64-linux-gnu-ld` while the stock configuration records LLD.
- The current evidence does not establish a RELR feature regression, because `CONFIG_RELR` is absent in both configs.

## Required next build

Create a separate, non-release validation run using the stock-compatible Clang/LLD toolchain:

1. Set the linker explicitly to the matching `ld.lld` and ensure Kbuild's `LD_IS_LLD` probe evaluates to `y`.
2. Preserve the same stock BEYE4 config and build source, changing only the linker/toolchain selection for this comparison.
3. Build both `CONFIG_KSU=n` control and `CONFIG_KSU=y` variants.
4. Record compiler, linker, `llvm-nm`, `llvm-objcopy`, and RELR capability probe results.
5. Re-run Image, Module.symvers, module CRC, module_layout, DTBO, and warning comparisons.
6. Compare the LLD-linked control build against the current GNU-ld control build before deciding whether the new output supersedes Build #263.

Do not silently replace the existing artifact or change the release branch configuration based on this audit alone.

## Decision

**Toolchain parity is not yet demonstrated.** Build #263 remains valuable compile/ABI evidence but is not a stock-toolchain-equivalent validation. Keep the overall **HOLD — DO NOT FLASH** status. No device action is authorized or implied.
