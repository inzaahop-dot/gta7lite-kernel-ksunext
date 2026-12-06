# C87 — RELR Kconfig evaluation path and controlled comparison specification

**Status: PASS (Kconfig mechanism identified); controlled execution remains OPEN.**  
**Scope:** exact-source static inspection and a reproducible test specification. No source, config, or workflow changes; no build triggered.

## New decisive source evidence

Exact Samsung kernel source repository: `gta7lite/android_kernel_samsung_ot8`, inspected at the project-pinned source ref `4497b689`.

| File | Blob SHA | Relevant evidence |
|---|---|---|
| `init/Kconfig` | `6583b56e16a26a44f226b5e93852c85300609bd0` | Lines 32–33 define `TOOLS_SUPPORT_RELR` with `def_bool $(success,env "CC=$(CC)" "LD=$(LD)" "NM=$(NM)" "OBJCOPY=$(OBJCOPY)" $(srctree)/scripts/tools-support-relr.sh)`. |
| `Makefile` | `eec035e516b81afed5b04d145e5b22ec26352c2e` | LLVM mode selects `ld.lld`, `llvm-nm`, and `llvm-objcopy`; non-LLVM mode selects cross-prefixed GNU tools. |
| `scripts/tools-support-relr.sh` | `45e8aa360b45745e7134a24c32e0c4343a6c3303` | The probe compiles with CC, links with LD, inspects with NM, then converts with OBJCOPY. |

This establishes that `CONFIG_TOOLS_SUPPORT_RELR` is a Kconfig capability result computed during configuration from the tools resolved at that moment. It is not simply a static stock setting and is not determined by the later kernel link alone.

## Exact workflow path inspected

Workflow: `.github/workflows/t225-beye4-kernelsu-compile-test.yml`  
Branch: `work/t225-beye4-lld-validation`  
Blob SHA: `972bace0c40b4be2e4166f67f4c98e801d2b2622`

The initial stock-config-to-KernelSU configuration step at lines 1154–1163 invokes `olddefconfig` with `CC` set to the pinned Clang executable, but without an explicit LLVM linker, NM, or OBJCOPY selection. The later RELR diagnostic at lines 1202–1253 resolves and tests the default tool set and then a separate LLVM NM/OBJCOPY pair. The diagnostic is explicitly isolated and does not regenerate the configuration.

The later stock-control and KernelSU comparison invocations at lines 1371, 1378, and 1398 also omit explicit LLVM tool overrides. Consequently both generated config snapshots can consistently omit the RELR option even though the checked-in captured stock config has it enabled.

## Controlled comparison specification

A valid next experiment must not reuse or mutate the active build output directory. It must start from the exact same immutable stock config and source tree for each arm.

### Arm A — existing tool resolution

- Fresh output directory A.
- Copy the exact checked-in `T225-stock-config.txt` into A's `.config`.
- Use the existing workflow's exact architecture, compiler, host compiler, cross prefix, and config-generation arguments.
- Run only `olddefconfig`.
- Record resolved `CC`, `LD`, `NM`, and `OBJCOPY`, the complete resulting config, stdout/stderr, and `CONFIG_TOOLS_SUPPORT_RELR`.

### Arm B — same linker, explicit LLVM NM/OBJCOPY

- Fresh output directory B.
- Copy the same byte-identical `T225-stock-config.txt` into B's `.config`.
- Keep the same source, compiler, architecture, host compiler, and cross prefix.
- Reuse the exact `LD` resolved in Arm A. Override only `NM` and `OBJCOPY` with the pinned `llvm-nm` and `llvm-objcopy`. Keep `CC`, `LD`, host compilers, architecture, and cross prefix identical to Arm A.
- Run only `olddefconfig`.
- Record resolved `CC`, `LD`, `NM`, and `OBJCOPY`, the complete resulting config, stdout/stderr, and `CONFIG_TOOLS_SUPPORT_RELR`.

### Comparison and acceptance rules

1. Verify the input stock config SHA-256 is identical for both arms.
2. Verify the source revision and the `CC`, `LD`, host compiler and cross-prefix values are identical. Only `NM` and `OBJCOPY` may differ.
3. Verify that Arm A reproduces the previously observed RELR-disabled result before interpreting Arm B.
4. Verify Arm B's RELR Kconfig probe succeeds with the same `CC`/`LD` and LLVM `NM`/`OBJCOPY` tuple.
5. Produce a complete config diff, not just a RELR grep. Identify every changed symbol and fail the audit if changes outside the expected tool-capability symbol set appear without explanation.
6. Do not copy Arm B's config into the normal build output or change the project's canonical config as part of this audit.
7. Archive both configs, logs, tool-resolution records, input hashes, and the diff as audit evidence.

This experiment tests Kconfig capability detection. It does not by itself prove that the target bootloader accepts RELR output, that enabling the option is behaviorally safe, or that a modified kernel is bootable.

## Finding and disposition

C85 correctly identified that the diagnostic LLVM probe is separate from `olddefconfig`. C87 adds the exact Kconfig expression that consumes the tool tuple during configuration. The mechanism is now source-supported end-to-end. The comparison deliberately holds `LD` constant because the existing workflow's successful LLVM probe also reuses the default resolved `LD`; it changes only `NM` and `OBJCOPY`.

**Configuration parity remains PARTIAL** until the two-arm comparison is actually executed and its complete diff reviewed. No workflow/config change is approved by this report.

## Project release gate

Overall project status remains **HOLD — DO NOT FLASH**. AVB acceptance, verified exact-device recovery/rollback, and runtime validation remain unresolved. C87 is not installation approval.
