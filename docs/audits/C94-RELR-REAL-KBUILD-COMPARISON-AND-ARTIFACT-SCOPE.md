# C94 — Real RELR Kbuild comparison PASS and evidence-artifact scope

Date: 2026-12-06  
Device target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Scope: isolated Kconfig `olddefconfig` comparison only; no kernel image build or device operation.

## Result

The real Samsung-source two-arm comparison completed in GitHub Actions run [47701423085](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47701423085), job 146246119555, with workflow conclusion `success`.

The job log records:

- Arm A (existing resolved NM/OBJCOPY): `CONFIG_TOOLS_SUPPORT_RELR=n`; RELR probe exit 1.
- Arm B (LLVM NM/OBJCOPY): `CONFIG_TOOLS_SUPPORT_RELR=y`; RELR probe exit 0.
- Identical stock-config input hashes: TRUE.
- Only RELR config option differs: TRUE.
- Expected tool-capability transition: TRUE.
- Total normalized config differences: 1.
- Helper summary: `RESULT=PASS`.

The experiment held source, stock config, CC, LD, host compiler tuple, architecture, and cross prefix constant; only NM and OBJCOPY were changed for Arm B. The hidden disabled bool is serialized as an omitted line by Kconfig in Arm A; the helper normalizes that specific option to `n` for comparison. The raw summary consequently prints Arm A as `<missing>` versus Arm B `y`, while the dedicated RELR value files record `n` and `y`.

This establishes the RELR Kconfig/tool-resolution cause for the previously observed generated-config delta. It does not prove that changing the option is required for device boot, nor does it establish bootability, AVB acceptance, KernelSU runtime behavior, or peripheral compatibility.

## Artifact handling follow-up

The first successful run uploaded an oversized 543,749,411-byte artifact because recursive artifact globs traversed Kbuild output `source` symlinks and captured 165,194 files. The artifact's published SHA-256 is `328432f8e31b2782c3f1a3332843b67d171bf46e0a874575273f9e563c5104b0`. The GitHub connector could not download it because it exceeds its 512 MiB limit.

C94 narrows the workflow artifact paths to top-level evidence files only:

- `evidence/relr-two-arm/*.txt`
- `evidence/relr-two-arm/*.config`
- `evidence/relr-two-arm/*.log`

The source tree and Kbuild output directories are no longer recursively included. A follow-up workflow run must confirm that the artifact is small and contains the expected evidence files before the artifact-slimming change is considered validated.

## Disposition

- RELR config/tool-resolution audit: **PASS** (real Samsung source; olddefconfig only).
- RELR artifact slimming: **PENDING** follow-up Actions confirmation.
- Overall project: **HOLD / NO-GO for installation or device testing**. Exact-device recovery, AVB acceptance, boot, KernelSU runtime, and peripheral validation remain unproven.
