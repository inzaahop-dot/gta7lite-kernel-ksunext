# C91 — mock-only RELR helper functional test

**Status: PASS — mock harness completed in GitHub Actions.**  
**Scope:** script control-flow validation with a fake `make` and fake RELR capability probe. This is not a real Kbuild/RELR result.

## Exact CI evidence

- Tested commit: `3087fa4a40fa2f2ea9cdef1e364b8a0a205c77e8`
- Workflow run: [47698117455](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47698117455)
- Workflow: `T225 RELR audit helper checks`
- Job: `helper-checks` (job ID `146235680151`)
- Conclusion: `success`
- Steps `Validate Bash syntax` and `Run mock-only functional test`: completed successfully.

## Defect found and fixed

The first mock run exposed a real filename mismatch in the helper's Python summary stage. Arm A writes evidence using the full prefix `arm-a-existing-tools-`, while the parser had looked for shortened `arm-a-` filenames. The helper now reads the exact filenames emitted by Arm A.

The corrected helper passed the mock run.

## What the mock test exercises

- Both simulated `olddefconfig` arms.
- Arm A and Arm B resolved-tool capture.
- Simulated RELR probe failure/success transition.
- Identical stock-config input hash comparison.
- Full generated-config diff classification, expecting only `CONFIG_TOOLS_SUPPORT_RELR` to differ.
- Final summary classification as PASS.
- Fail-closed refusal to reuse a non-empty evidence directory.

## Validation boundary

The harness substitutes a fake `make` and a small shell probe. It does **not** invoke the Samsung kernel's real Kbuild, read the actual pinned toolchain, compile the RELR probe from the Samsung source, or prove that real generated configurations differ only in RELR.

The actual controlled two-arm execution against the exact Samsung source, stock config, and pinned toolchain remains **NOT RUN**. Kernel config parity therefore remains **PARTIAL**.

## Disposition

C91 validates helper control flow only. Overall project disposition remains **HOLD — DO NOT FLASH**. No kernel image packaging or device operation is performed.
