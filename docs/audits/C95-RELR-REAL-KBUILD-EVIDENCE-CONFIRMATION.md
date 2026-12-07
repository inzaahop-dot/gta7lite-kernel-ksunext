# C95 — RELR Real Kbuild Evidence Confirmation

Date: 2026-12-07  
Scope: Samsung SM-T225 / T225XXSBEYE4 source configuration audit only  
Disposition: **PASS for the isolated RELR configuration experiment; not a kernel build or bootability result**

## Run and artifact

- Workflow run: [#47702859757, attempt 2](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47702859757)
- Run conclusion: `success`
- Job: `146252625675`
- Artifact: `t225-relr-real-two-arm-config-audit`
- Artifact ID: `16010053967`
- Artifact size: `84,030 bytes`
- Artifact ZIP SHA-256: `007c6006bb3d092d548fdd23f6baba874c41019d6cf2c2d33c56a9e027f2b5ae`

The first attempt in this run failed because the downloaded Clang archive was truncated (`gzip: unexpected end of file`). Attempt 2 completed successfully; its Clang archive extracted and the compiler/tool checks passed. The failed 861-byte diagnostic artifact (ID `16009374329`) is superseded and is not the evidence artifact used for this report.

## Controlled experiment

The workflow downloaded and checksum-verified the pinned Samsung OSRC base and T225 delta archives, extracted the source, and ran the isolated helper against the target source tree. It used two fresh output directories and ran `olddefconfig` only.

Both arms used the same:
- Samsung source snapshot and checked-in stock config input;
- Clang 11.0.1 from the pinned AOSP r383902 toolchain;
- LLD 11.0.1;
- host compiler, architecture and cross-compile prefix.

Only `NM` and `OBJCOPY` changed between arms.

### Observed result

| Evidence | Arm A: existing resolved tools | Arm B: LLVM tools |
|---|---|---|
| CC | pinned Clang | same pinned Clang |
| LD | pinned LLD | same pinned LLD |
| NM | `aarch64-linux-gnu-nm` | `llvm-nm` |
| OBJCOPY | `aarch64-linux-gnu-objcopy` | `llvm-objcopy` |
| RELR probe exit | 1 | 0 |
| Generated RELR option | disabled (`n`; omitted hidden bool in .config) | `y` |

The helper's comparison summary records:
- `IDENTICAL_STOCK_CONFIG_INPUTS=TRUE`
- `ONLY_RELR_OPTION_DIFFERS=TRUE`
- `EXPECTED_TOOL_CAPABILITY_TRANSITION=TRUE`
- `TOTAL_CONFIG_DIFFERENCES=1`
- `RESULT=PASS`

A direct diff of the two archived .config files independently confirms exactly one line-level difference: `CONFIG_TOOLS_SUPPORT_RELR=y` appears in Arm B and is absent in Arm A. The absent hidden boolean is the Kconfig representation of disabled (`n`); the helper normalizes that specific option accordingly.

Arm A's probe log reports that GNU `objcopy` could not recognize the temporary probe input. Arm B's probe completed successfully with exit code 0.

## Interpretation and limits

This confirms the specific cause of the RELR config normalization discrepancy in the audited workflow environment: the default cross GNU `NM`/`OBJCOPY` pair fails the source's RELR capability probe, while LLVM `NM`/`OBJCOPY` passes it when CC and LD are held constant.

This is a **configuration capability experiment**, not evidence that:
- a complete kernel was compiled with the corrected tool tuple;
- RELR is safe or required for this target's runtime;
- a candidate kernel boots on SM-T225;
- AVB accepts a modified image;
- KernelSU Next works at runtime;
- recovery or rollback is verified.

No boot image, partition, device state, or installation path was changed.

## Final status

- RELR controlled olddefconfig experiment: **PASS**
- Main kernel configuration parity with the original stock config: still requires its own reconciliation; this experiment does not erase the previously identified RELR delta.
- Device installation / boot: **NO-GO**
- Project: **HOLD** for further static and compile-only work pending independent AVB and exact-device recovery evidence.
