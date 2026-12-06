# C82 — resolve RELR stock-config normalization discrepancy

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Build source: Build #350, run `47676527213`, artifact ID `16000666249`  
Artifact ZIP SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`  
Scope: read-only reconciliation of the checked-in stock config, workflow RELR probe, and archived generated configs. No source/config edits, device access, or build changes.

## Result

**C82: PASS — the C81 discrepancy is explained. The checked-in stock config has `CONFIG_TOOLS_SUPPORT_RELR=y`, while the build's Kconfig capability probe fails with the default GNU `nm/objcopy` pair and passes with pinned LLVM `llvm-nm/llvm-objcopy`. The workflow uses the default GNU tools for `olddefconfig` and does not apply the passing LLVM tool pair to configuration. Consequently, the generated stock-control and KernelSU configs omit the RELR capability option.**

This is a real non-KSU configuration difference in Build #350, not a harmless reporting mismatch. The previous narrow claim that stock and KernelSU differ only by six KSU options applies only after both configs have been normalized with the build's tool capability environment; it does not mean the final build config fully preserves the checked-in stock config.

## Exact stock config input

The workflow's comparison step reads `T225-stock-config.txt` as its stock reference. The file was fetched from the exact Build #350 head branch `work/t225-beye4-lld-validation`.

- GitHub blob SHA: `b1c9ccf88b12c75d20f5d65807d111806ec07c1d`
- The file explicitly contains `CONFIG_TOOLS_SUPPORT_RELR=y`.
- The same workflow later runs `olddefconfig` with `CC=clang`, `LD=ld.lld`, but `NM=aarch64-linux-gnu-nm` and `OBJCOPY=aarch64-linux-gnu-objcopy` as resolved defaults.

## Exact capability diagnostic

Archived member: `relr-toolchain-diagnostic.txt`  
SHA-256: `8393b2327ee4d8539200b53c60a6b6ba759cc20e11c9a9cadd8dc4d0845e4970`

The recorded result is:

- `DEFAULT_PROBE_EXIT=1`
- `LLVM_PROBE_EXIT=0`
- `RESULT=LLVM_TOOLS_PASS_DEFAULT_TOOLS_FAIL`

The workflow explicitly performs this probe without changing the build configuration. It resolves the tool variables from Kbuild, runs the probe once with the default tools, and a second time with pinned LLVM `llvm-nm` and `llvm-objcopy`. Only the latter succeeds.

## Why the archived configs omit RELR

The workflow's stock-control path copies `T225-stock-config.txt` to `source/out/.config` and invokes `olddefconfig` with the default resolved GNU `NM/OBJCOPY` tools. Kbuild's tools-support-relr capability test therefore does not preserve `CONFIG_TOOLS_SUPPORT_RELR=y`. The resulting `kernel-config-stock-baseline` omits the option.

The same tool environment is used to configure the KernelSU build, so `kernel-config` and `kernel-config-ksu` are byte-identical and both omit the RELR option. This explains why the post-normalization six-option comparison in C81 passes while the original stock-config comparison reports one additional non-KSU difference.

## Corrected configuration interpretation

| Comparison | Result |
|---|---|
| Checked-in stock config vs generated stock-control config | One identified difference: `CONFIG_TOOLS_SUPPORT_RELR` is lost during `olddefconfig` capability detection |
| Generated stock-control config vs generated KernelSU config | Six KSU-related differences; no other option differences |
| Actual Build #350 config vs checked-in stock config | At least one non-KSU difference remains: RELR capability |
| RELR tool probe | Default GNU tools fail; LLVM tools pass |

This report does not determine whether the loss of RELR changes boot behavior or whether enabling the option is appropriate for this exact target. It does establish that the generated config is not fully stock-equivalent and that the previous six-option parity statement must be qualified.

## Follow-up

A future compile-only validation should explicitly pass the successful LLVM tool pair during the configuration phase, regenerate both stock-control and KernelSU configs under the same tool environment, and compare them again. Any such change must be independently reviewed; this audit does not alter workflow or config.

## Final disposition

**C82: PASS — RELR discrepancy explained and reclassified as a genuine stock-to-build configuration delta.**  
**Build #350 is not fully stock-config equivalent. No config repair or new build is performed by this report.**  
**Overall project: HOLD / NO-GO — DO NOT FLASH.**
