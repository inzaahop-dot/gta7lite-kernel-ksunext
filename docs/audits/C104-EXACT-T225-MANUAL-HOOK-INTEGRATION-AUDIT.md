# C104 — Exact T225 manual hook integration audit (draft scaffold)

Status: **draft scaffold** created in-repo; must be finalized from GitHub Actions artifact `c104-exact-t225-hook-integration-audit` produced by workflow `.github/workflows/c104-exact-t225-hook-integration-audit.yml` on branch `audit/c104-exact-t225-hook-integration`.

## Scope and constraints (as specified)
- Read-only audit. No kernel source/defconfig/workflow logic changes intended beyond this audit scaffolding; no builds, no flashing.
- Base branch: `audit/c104-exact-t225-hook-integration` (from `audit/c103-exact-t225-source`).
- Pinned KernelSU Next commit (expected): `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.

## What the C104 workflow does (current implementation)
1. Downloads and verifies pinned Samsung OSRC archives (SHA256 as in prior workflow):
   - `SM-T220_14_Opensource.zip` = `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`
   - `SM-T225_T225N_T227_14_Opensource_dts.zip` = `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`
2. Extracts T220 `Kernel.tar.gz` then overlays `T225XXSBEYE4_kernel.tar.gz` (strip-components=1).
3. Clones KernelSU Next at `e5f5ec9` (recorded in artifact).
4. Snapshots BEFORE key files: `fs/stat.c, fs/open.c, fs/exec.c, fs/read_write.c, kernel/reboot.c, drivers/input/input.c, drivers/Makefile, drivers/Kconfig, arch/arm64/configs/gta7lite_defconfig`.
5. Applies the **exact Python integration block** (reproduced from `t225-beye4-kernelsu-compile-test.yml` step “Integrate pinned KernelSU Next manual hooks”) on a disposable copy (`work/source_copy`) and snapshots AFTER + produces unified diffs under `c104_out/diffs/` (artifact name `c104-exact-t225-hook-integration-audit`).

## Required follow-up (to make this report complete)
After a successful workflow run, download the artifact and fill in:
- Exact archive SHA256 verification log (from `evidence/archive-sha256.txt`).
- `evidence/kernelsu-pinned-commit.txt` contents.
- Full unified diffs for each listed file (from `diffs/*.diff`) with line-level notes.
- Per-insertion checklist (function sig, insert site, handler decl, arg types, entry vs return, `#ifdef CONFIG_KSU`, control-flow context, idempotency behavior observed).
- Native/AArch32 syscall matrix for stat family (from exact `arch/arm64/include/asm/unistd32.h` and `fs/stat.c` in extracted tree) mapped to coverage.
- Backend analysis: `CONFIG_KSU_MANUAL_HOOK`, tracepoint/kprobe conditions, syscall-table-hook, `__NR_fstatat64` visibility, duplicate-call risk.
- Explicit separation: path rewrite (`ksu_handle_stat`, `ksu_handle_faccessat`) vs return-side (`ksu_handle_newfstat_ret`, `ksu_handle_fstat64_ret`).
- Unresolved risks and “not proven” items.

## Notes
- This scaffold does **not** claim the workflow run has completed successfully in this environment.
- No kernel build, no device actions were performed.
