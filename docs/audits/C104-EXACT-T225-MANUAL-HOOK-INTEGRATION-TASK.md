# C104 — Exact T225 KernelSU manual-hook integration audit

Status: task specification; not an audit result.
Base branch: `audit/c103-exact-t225-source`
Prerequisites:
- C103 report: `docs/audits/C103-EXACT-T225-SOURCE-AND-VFS-CALLGRAPH.md`
- Exact source artifact from workflow run 49108859380.
- Pinned KernelSU Next commit: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.

## Objective

Before any kernel rebuild or tablet test, prove exactly what the current compile workflow changes in the extracted T225 BEYE4 source and whether the selected KernelSU hook backend covers the required native and AArch32 stat-family syscall paths without missing or duplicate calls.

## Strict scope

Read-only audit only. Do not edit kernel source, defconfig, compile workflow, scripts, PRs, or release artifacts. Do not run a kernel build. Do not flash or issue commands to the tablet.

## Required work

1. Inspect the complete current compile workflow and all scripts it invokes. Record exact commit and branch for every input.
2. Reproduce the workflow's source extraction from the two pinned Samsung archives and verify both SHA256 digests before extraction.
3. Reproduce, in a disposable copy only, the workflow's KernelSU integration transformations. Do not commit the transformed tree.
4. Save before/after unified diffs for at least:
   - `fs/stat.c`
   - `fs/open.c`
   - `fs/exec.c`
   - `fs/read_write.c`
   - `drivers/input/input.c`
   - relevant Kconfig/Makefile files
5. For each inserted call, record exact target function, source line before/after, handler declaration, argument types, whether the call is entry-time or return-time, and the original error/success control-flow location.
6. Build a matrix for all exact T225 entries found by C103:
   - `stat`, `lstat`, `fstat`
   - `newstat`, `newlstat`, `newfstatat`, `newfstat`
   - `stat64`, `lstat64`, `fstat64`, `fstatat64`
   - compat `newstat`, `newlstat`, `newfstatat`, `newfstat`
   - AArch32 syscall table mappings from exact `unistd32.h`.
7. Inspect pinned KernelSU Next dispatch backends and selected config together:
   - `CONFIG_KSU_MANUAL_HOOK`
   - tracepoint/kprobe backend conditions
   - syscall-table-hook conditions
   - `__NR_fstatat64` and compat syscall macro visibility
   - whether multiple backends can be active and duplicate a handler.
8. Distinguish path rewrite coverage (`ksu_handle_stat`, `ksu_handle_faccessat`) from return-side init.rc size adjustment (`ksu_handle_newfstat_ret`, `ksu_handle_fstat64_ret`). Do not treat them as interchangeable.
9. Validate generated patches are idempotent and fail closed when expected function signatures or markers are missing/ambiguous. Record any substring matcher hazards.
10. Produce a complete evidence artifact with hashes, diffs, source excerpts, matrix, and limitations.

## Deliverables

- `docs/audits/C104-EXACT-T225-MANUAL-HOOK-INTEGRATION-AUDIT.md`
- Artifact: `c104-exact-t225-hook-integration-audit`
- Workflow: `.github/workflows/c104-exact-t225-hook-integration-audit.yml`

## Acceptance gates

C104 may be marked successful only if:
- exact Samsung archive hashes are verified;
- the transformed source tree is generated from exact BEYE4 source;
- every actual insertion is shown in a diff;
- every target syscall is marked covered / not covered / conditional / not applicable with direct evidence;
- hook backend selection and duplicate-call risk are resolved or explicitly left open;
- no kernel source or defconfig is changed.

A successful C104 audit does not mean compile success, runtime success, or installation readiness.

## Safety decision

Until C104 and subsequent compile/image-validation gates pass, tablet installation remains **HOLD / NO-GO**. No flashing is authorized by this task.
