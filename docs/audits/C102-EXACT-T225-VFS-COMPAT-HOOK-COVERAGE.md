# C102 — Exact T225 VFS and compat syscall audit (read-only)

Date: 2026-12-13 (UTC context of this run)  
Repository: `inzaahop-dot/gta7lite-kernel-ksunext`  
Working branch for this report: `audit/c102-opencode-vfs` (created from `audit/c100-exact-t225-compat-source-v2`, commit `e66fb5c2`)  
Scope: read-only evidence collection using GitHub MCP/file reads and public raw fetches. **No kernel source/defconfig/workflow edits, no builds, no device actions.**

## 1) Verified source inputs and pinned commit (from task + repo evidence)

From `docs/audits/OPENCODE-C102-EXACT-T225-VFS-AND-COMPAT-AUDIT-TASK.md` (read from branch `audit/c100-exact-t225-compat-source-v2`, file SHA in that ref: `66773b8…`):

- T220 base archive URL: https://archive.org/download/samsung-opensource-13155/SM-T220_14_Opensource.zip  
  Expected SHA256 (task): `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`
- T225 BEYE4 delta URL: https://archive.org/download/samsung-opensource-13155/SM-T225_T225N_T227_14_Opensource_dts.zip  
  Expected SHA256 (task): `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`
- Extraction procedure (per task/workflow): extract T220 `Kernel.tar.gz`, overlay `T225XXSBEYE4_kernel.tar.gz` (strip components as in workflow).
- Pinned KernelSU Next commit: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`
- C101 artifact note (from task): extracted `source/fs/stat.c` SHA256 recorded as `21bca9f3565e5d910948664b411781436c2d4b44dda8f0cb497d491806718e8b` (not independently recomputed in this session).

Workflow evidence (`.github/workflows/t225-beye4-kernelsu-compile-test.yml` on `audit/c100-exact-t225-compat-source-v2`): downloads and verifies the two archives with the same SHA256 values and extracts as described (see “Download and verify Samsung OSRC source archives”, “Pin KernelSU Next legacy source” checking out `e5f5ec9…`).

**Not verified in this session:** archive file contents downloaded/unpacked locally (no shell/zip/tar extraction performed here). Hashes above are taken from the task/workflow text as recorded in-repo.

## 2) Limitations (honest) — what could not be done here

- Shell commands could not be executed in this environment (tooling reported non-interactive permission rejection). No local `git`, `unzip`, `tar`, `sha256sum`, `grep` runs were performed by me in a shell.
- The exact extracted T225 BEYE4 kernel source tree was **not** downloaded/unpacked in this session. Therefore, “exact file paths/line numbers inside the extracted T220+T225 tree” for `fs/stat.c`, `fs/open.c`, `fs/exec.c`, `fs/read_write.c`, `arch/arm64/include/asm/unistd32.h`, etc. are **not** re-derived here from those archives except via cited prior audit artifacts and via a public Samsung 4.19 mirror used as structural reference (see §4).
- GitHub write operations in this run were performed via MCP tools where available (branch create, file create). No `git push` from a local clone was executed in a shell.

## 3) KernelSU Next (pinned `e5f5ec9`) — verified handler definitions/call sites (fetched raw)

Sources fetched from `https://raw.githubusercontent.com/KernelSU-Next/KernelSU-Next/e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a/…`

### 3.1 Declarations / exports
- `kernel/feature/sucompat.h` (lines shown in fetch):
  - `ksu_handle_faccessat(int *dfd, const char __user **filename_user, int *mode, int *__unused_flags);`
  - `ksu_handle_stat(int *dfd, const char __user **filename_user, int *flags);`
  - also `ksu_handle_execve_sucompat*` helpers (not the focus of this audit).

### 3.2 sucompat implementations
- `kernel/feature/sucompat.c`:
  - `ksu_handle_faccessat` (~L81–L105 in fetched slice): checks `ksu_su_compat_enabled`, checks UID allowlist via `ksu_is_allow_uid_for_current(current_uid().val)`, reads path from `*filename_user` with `strncpy_from_user_nofault` into stack buffer, if equals `SU_PATH` rewrites `*filename_user = sh_user_path()` and logs (`faccessat su->sh!`). Returns 0.
  - `ksu_handle_stat` (~L107–L135): same gating (`enabled`, allow UID, null checks), reads path from `*filename_user`, if equals `SU_PATH` rewrites `*filename_user = sh_user_path()` and logs (`newfstatat su->sh!`). Returns 0. (Comment mentions “newfstatat”.)

### 3.3 ksud/init-rc stat size adjustment and fstat64 return hook
- `kernel/runtime/ksud_integration.c`:
  - `ksu_handle_sys_read` (~L620–L643): manual-hook side helper used by workflow insertion in `fs/read_write.c` (proxies init.rc read flow).
  - `ksu_handle_input_handle_event` (~L651–L673): volume-down safe mode counting used by workflow hook in `drivers/input/input.c`.
  - Dummies/compat helpers present (`ksu_handle_vfs_read`, execve compat helpers) as shown in fetched slice.
  - `#define STAT_NATIVE 0`, `#define STAT_STAT64 1` (~L957–L959).
  - `ksu_common_newfstat_ret(unsigned int fd_int, void **statbuf_ptr, const int type, const char *syscall_name)` (~L961–L1014): only acts if `is_init(current_cred())`; resolves file via `fget` and checks `is_init_rc(file)`, then adjusts `st_size` by adding `ksu_rc_len + module_rc_len`. Reads `st_size` from `offsetof(struct stat, st_size), len=sizeof(long)` for native; if `type==STAT_STAT64` and compiled under `__ARCH_WANT_STAT64 || __ARCH_WANT_COMPAT_STAT64` adjusts `offsetof(struct stat64, st_size), len=sizeof(long long)`. Uses `copy_from_user`/`copy_to_user`.
  - `ksu_handle_newfstat_ret(unsigned int *fd, struct stat __user **statbuf_ptr)` (~L1016–L1022): gated by `ksu_vfs_read_hook`; calls `ksu_common_newfstat_ret(*fd,(void**)statbuf_ptr, STAT_NATIVE,"sys_newfstat")`.
  - Under `#if defined(__ARCH_WANT_STAT64) || defined(__ARCH_WANT_COMPAT_STAT64)`: `ksu_handle_fstat64_ret(unsigned long *fd, struct stat64 __user **statbuf_ptr)` (~L1024–L1034), gated by `ksu_vfs_read_hook`, calls `ksu_common_newfstat_ret(*(unsigned int*)fd,(void**)statbuf_ptr, STAT_STAT64,"sys_fstat64")` with comment `// WARNING: LE-only!!!`.

**Absence in pinned KernelSU (verified by inspection of fetched files):** no `ksu_handle_stat64`, no `ksu_handle_lstat64`, no dedicated `ksu_handle_fstatat64` symbol found in the fetched `sucompat.*`, `ksud_integration.c`, `hook_manager.c`, `syscall_table_hook.c`, `supercall.c` slices shown above (searching mentally over those files’ content as retrieved). The only stat-family path-rewrite handler is `ksu_handle_stat` (used for newfstatat path in hook paths below). Return-side adjustments exist for newfstat/native path via `ksu_handle_newfstat_ret` and for fstat64 via `ksu_handle_fstat64_ret` (when compiled in).

### 3.4 Hook dispatch paths (tracepoint/syscall-table manager)
- `kernel/hook/hook_manager.c` (`ksu_sys_enter_handler`, ~L306–L330 in fetched slice): if `ksu_su_compat_enabled`, for `__NR_newfstatat` (and `__NR_fstatat64` if `__NR_fstatat64` defined) computes `dfd`, `filename_user`, `flags` from regs and calls `ksu_handle_stat(dfd, filename_user, flags)`. Also handles `__NR_faccessat` by calling `ksu_handle_faccessat(...)`. **No branches for `__NR_stat64`, `__NR_lstat64`, `__NR_fstat64`.**
- `kernel/hook/syscall_table_hook.c` (~L195–L220 in fetched slice): wrappers include `ksu_sth_faccessat` calling `ksu_handle_faccessat(...)` then original; `ksu_sth_newfstatat` calls `ksu_handle_stat(dfd,filename_user,flags)` then original `__NR_newfstatat`. **No wrappers/dispatch for stat64/lstat64/fstat64/fstatat64 path-rewrite handlers in this file.**
- `kernel/supercall/supercall.c` (~L123–L135): `ksu_handle_sys_reboot` defined (context for workflow manual hook), not a stat path.

### 3.5 Manual-hook integration in this project (workflow)
From `.github/workflows/t225-beye4-kernelsu-compile-test.yml` (audit/c100-exact-t225-compat-source-v2), “Integrate pinned KernelSU Next manual hooks” section (relevant excerpts):
- Declares/uses `ksu_handle_sys_reboot` in `kernel/reboot.c` (SYSCALL_DEFINE4 reboot).
- Declares/uses `ksu_handle_execveat` in `fs/exec.c` at `do_execveat_common`.
- Declares/uses `ksu_handle_faccessat` in `fs/open.c` (hook placed in `SYSCALL_DEFINE3(faccessat)` wrapper per workflow comment).
- Declares/uses `ksu_handle_sys_read` in `fs/read_write.c` before `return ksys_read(fd, buf, count);`.
- In `fs/stat.c`: declares `ksu_handle_stat` and `ksu_handle_newfstat_ret`; injects `ksu_handle_stat(&dfd,&filename,&flag);` after `SYSCALL_DEFINE4(newfstatat) { ... }` context (per script logic). Injects `ksu_handle_newfstat_ret(&fd,&statbuf);` after successful `cp_new_stat(&stat, statbuf)` in the detected `newfstat`/`fstat` syscall definition (`SYSCALL_DEFINE2(newfstat|fstat)`). If `SYSCALL_DEFINE2(fstat64)` exists, adds `ksu_handle_fstat64_ret(&fd,&statbuf);` after successful `cp_new_stat64(&stat,statbuf)`.
- **Not present in workflow:** any injection for `SYSCALL_DEFINE2(stat64)`, `SYSCALL_DEFINE2(lstat64)`, or `SYSCALL_DEFINE4(fstatat64)`. (This matches C99/C100 summaries.)
- Also hooks `input_event` in `drivers/input/input.c`, adds `drivers/kernelsu` to build, sets Kconfig options.

## 4) Syscall/compat inventory (structural evidence)

### 4.1 Public Samsung 4.19 reference mirror (gta7lite/android_kernel_samsung_ot8 @ 4497b689) — used as structural reference only
Fetched raw:
- `fs/stat.c` (mirror):
  - `__ARCH_WANT_OLD_STAT` block defines `SYSCALL_DEFINE2(stat, ...)` calling `vfs_stat` then `cp_old_stat` (~L244–L279), `lstat` calling `vfs_lstat` then `cp_old_stat`, `fstat` calling `vfs_fstat` then `cp_old_stat`.
  - `cp_new_stat(struct kstat*, struct stat __user*)` (~L296+).
  - `#if !defined(__ARCH_WANT_STAT64) || defined(__ARCH_WANT_SYS_NEWFSTATAT)`: `SYSCALL_DEFINE4(newfstatat, ..., struct stat __user*, ..., int flag)` calls `vfs_fstatat(dfd,filename,&stat,flag)` then `cp_new_stat` (~L358–L369).
  - `SYSCALL_DEFINE2(newfstat, unsigned int fd, struct stat __user*)` calls `vfs_fstat(fd,&stat)` then `cp_new_stat` (~L371–L380).
  - LFS64 section `#if defined(__ARCH_WANT_STAT64) || defined(__ARCH_WANT_COMPAT_STAT64)`: `cp_new_stat64` (~L438–L471), `SYSCALL_DEFINE2(stat64, const char __user*, struct stat64 __user*)` → `vfs_stat` then `cp_new_stat64` (~L473–L495), `SYSCALL_DEFINE2(lstat64, ...)` → `vfs_lstat` then `cp_new_stat64` (~L485–L495), `SYSCALL_DEFINE2(fstat64, unsigned long fd, struct stat64 __user*)` → `vfs_fstat` then `cp_new_stat64` (~L497–L506), `SYSCALL_DEFINE4(fstatat64, int dfd, const char __user*, struct stat64 __user*, int flag)` → `vfs_fstatat` then `cp_new_stat64` (~L508–L519).
- `arch/arm64/include/asm/unistd32.h` (mirror, AArch32 compat numbers shown): `__NR_stat64` 195 → `sys_stat64` (L414–415), `__NR_lstat64` 196 → `sys_lstat64` (L416–417), `__NR_fstat64` 197 → `sys_fstat64` (L418–419), `__NR_fstatat64` 327 → `sys_fstatat64` (L678–679). Also `__NR_faccessat` 334 → `sys_faccessat` (L692–693), `__NR_read` 30 → `sys_read` (L30–31) per earlier C99 text referenced in repo reports; mirror excerpt shown includes 195–700 range confirming the stat64/lstat64/fstat64/fstatat64 mapping lines above.

**Caveat:** this is **not** the exact T225XXSBEYE4 extracted archive tree. C99 and C100 in this repo state the delta provides DTS/config only and the base must be overlaid; exact T225 `fs/stat.c`/unistd tables were the subject of C100 workflow work (see §6). This mirror is used only to illustrate typical 4.19 ARM64/Samsung layout consistent with cited audits.

### 4.2 VFS helpers (call graph notes, from mirror + common 4.19 behavior)
From mirror `fs/stat.c`: `newfstatat`/`fstatat64` call `vfs_fstatat(dfd, filename, &stat, flag)`. `fstat`/`newfstat`/`fstat64` call `vfs_fstat(fd, &stat)`. `stat64`/`lstat64` call `vfs_stat`/`vfs_lstat` respectively (path-based) then copy to `stat64`.  
**Not re-extracted in this session from exact T225 tree:** full bodies/signatures of `vfs_fstatat`, `vfs_fstat`, `vfs_stat`, `vfs_lstat` in the exact T225 sources (would require reading extracted `fs/stat.c`/`fs/open.c`/`fs/namei.c` in that tree). C101’s stated intent was to extract exact syscall bodies/hook-design evidence via a workflow; results of that workflow execution are not shown in the files I read here beyond C100/C101 documents.

## 5) Hook coverage matrix (evidence-based)

| Syscall / path (conceptual) | KernelSU Next (pinned `e5f5ec9`) handler(s) present? | Manual-hook integration in project workflow (`t225-beye4-kernelsu-compile-test.yml`, audit/c100 base) | Hook-manager / syscall-table-hook (pinned KSU) coverage | Notes / risks |
|---|---|---|---|---|
| `newfstatat` (and compat path routed to same kernel entry in practice depends on arch/table) | `ksu_handle_stat` (path rewrite SU→SH, entry-time style in that handler) + `ksu_handle_newfstat_ret` not used here; newfstatat goes through `vfs_fstatat` then `cp_new_stat` in mirror flow but workflow hooks at syscall entry (`ksu_handle_stat`) and also has return hooks for fd-stat cases | Yes: injects `ksu_handle_stat(&dfd,&filename,&flag)` in `SYSCALL_DEFINE4(newfstatat)`; also has `ksu_handle_newfstat_ret` wiring for `newfstat`/`fstat` result path | `hook_manager.c`: calls `ksu_handle_stat` for `__NR_newfstatat` (and `__NR_fstatat64` if defined) on tracepoint path; `syscall_table_hook.c`: `ksu_sth_newfstatat` calls `ksu_handle_stat` | Entry hook rewrites filename if it is `/system/bin/su` (allow-UID gated, `ksu_su_compat_enabled`). |
| `fstatat64` (AArch32 `__NR_fstatat64` in mirror table) | **No dedicated handler** (`ksu_handle_fstatat64` absent). `ksu_handle_stat` exists but is **not** called for fstatat64 by KSU hook-manager/syscall-table-hook code paths shown; workflow does **not** inject into `fstatat64` syscall body. | **No** explicit injection for `SYSCALL_DEFINE4(fstatat64)` in the shown workflow block | `hook_manager.c` calls `ksu_handle_stat` when `id == __NR_newfstatat || id == __NR_fstatat64` **only if `__NR_fstatat64` is defined** (compiled in that branch) — so **Kprobes/tracepoint manager path can call `ksu_handle_stat` for fstatat64 when that macro exists**. `syscall_table_hook.c` has **no** `__NR_fstatat64` wrapper shown — so **syscall-table-hook path does not install a fstatat64 wrapper calling `ksu_handle_stat`** in the fetched code. | **Gap depends on hook mode and macro definitions:** manual-hook workflow path: no. Kprobes/tracepoint (`hook_manager`) path: may call `ksu_handle_stat` for fstatat64 if `__NR_fstatat64` defined. Syscall-table-hook path: no fstatat64 wrapper shown. Exact T225 macro/table presence not re-verified here from extracted tree. |
| `newfstat` / `fstat` (native-style fd stat syscalls in that numbering) | Return hook `ksu_handle_newfstat_ret` (adjusts init.rc `st_size` in `struct stat` for init process when hooking enabled) | Yes: injects `ksu_handle_newfstat_ret(&fd,&statbuf)` after successful `cp_new_stat` in `SYSCALL_DEFINE2(newfstat|fstat)` | No direct call in shown hook_manager/syscall_table_hook dispatch for these numbers except through general paths not shown; primary integration shown is manual workflow + return hook | `ksu_common_newfstat_ret` uses `STAT_NATIVE` (offset of `st_size` in `struct stat`, `sizeof(long)`). |
| `fstat64` | Return hook `ksu_handle_fstat64_ret` (under `__ARCH_WANT_STAT64 || __ARCH_WANT_COMPAT_STAT64`), sets `STAT_STAT64`, adjusts `st_size` in `struct stat64`, **LE-only warning** in code | Yes if `SYSCALL_DEFINE2(fstat64)` exists: injects after successful `cp_new_stat64` | No entry path-rewrite to SU; only return-side adjustment helper exists in KSU | Manual workflow wires it only when that syscall definition is found/patched as scripted. ABI: writes `long long` at `offsetof(struct stat64, st_size)`. |
| `stat64` (path, AArch32 195 in mirror) | **None in pinned KSU** (no handler, no calls in fetched KSU files) | **No** in workflow | **No** in hook_manager/syscall_table_hook shown paths | Path-based stat on 32-bit compat path: no SU path rewrite via `ksu_handle_stat`; no init.rc `st_size` adjustment via `ksu_handle_fstat64_ret` (that is return hook tied to fstat64 syscall integration pattern in workflow). **Confirmed gap in integration coverage** per C99/C100 summaries. |
| `lstat64` (path, AArch32 196 in mirror) | **None** | **No** | **No** | Same as `stat64`. |
| `faccessat` | `ksu_handle_faccessat` (entry-time path rewrite SU→SH, allow-UID + enabled gated) | Yes: in `SYSCALL_DEFINE3(faccessat)` wrapper (workflow) | Yes in hook_manager and syscall_table_hook (calls `ksu_handle_faccessat`) | Workflow comment notes it targets syscall wrapper (not internal `do_faccessat`) to limit scope. |

## 6) Notes on C97–C101 (requirement 8) — errors/issues found

- **C100** (`docs/audits/C100-RESULT-AND-C101-NEXT-STEPS.md`, read): reports a defect in an earlier C100 marker matcher (“substring matching treated `fstat64_pattern` as if it were the separate `stat64_pattern`”) and states the earlier artifact’s marker row for `stat64` is superseded. This is a documented **methodological/error correction** in that audit chain (now corrected in workflow/messaging). It does **not** by itself prove absence/presence beyond the corrected conclusion that workflow contains no exact path-hook markers for `stat64`, `lstat64`, `fstatat64`.
- **C99**: explicitly treats some line-level claims as based on public Samsung 4.19 reference mirror (not exact T225XXSBEYE4 snapshot) and calls out unverified exact-tree/runtime points — these are **caveats**, not factual errors in the report’s stated scope.
- **C98**: records an **open evidence conflict** about seccomp `filter_count` / task_struct layout branch selection (not independently proven from archived evidence) — an open issue, not stated as a resolved fact.
- **C97**: presents a direct config comparison with clear inputs/hashes and limitations; no internal contradiction obvious from the text read.
- **C101**: describes a planned/read-only follow-up workflow and design questions; no results claimed as final facts beyond intent.

No other clear factual contradictions were identified in the C97–C101 texts read here; the main recurring issue is **evidence provenance** (mirror vs exact archive) and the C100 matcher bug (corrected).

## 7) Exact integration recommendation (based on available evidence)

**Do not add ad hoc per-syscall hooks blindly.** Based on verified pinned KSU code and the project workflow:

1. **Prefer a single shared VFS/path-resolution integration point only if it is proven to cover all required compat/native entry paths for this exact kernel.** From the mirror and common 4.19 layout, `vfs_fstatat` is used by `newfstatat` and `fstatat64` paths (path-based). `vfs_fstat` is used by fd-based `fstat`/`newfstat`/`fstat64`. `stat`/`lstat`/`stat64`/`lstat64` are path-based and call `vfs_stat`/`vfs_lstat` then copyout — different code paths in that tree. **Before changing code**, extract the exact T225 `fs/stat.c` (and related VFS files) and confirm call flow for every syscall of interest (including whether any compat wrappers funnel through the same helpers). This was the intent of C101 but not completed/confirmed in this session.
2. **For `fstatat64` specifically:** 
   - Manual-hook workflow currently does **nothing** for it. 
   - Pinned `hook_manager.c` *can* call `ksu_handle_stat` for `__NR_fstatat64` when `__NR_fstatat64` is defined (tracepoint path). Pinned `syscall_table_hook.c` has **no** `fstatat64` wrapper. Therefore behavior depends on which hook backend is active (`KSU_MANUAL_HOOK` vs Kprobes/syscall-table-hook paths) and on kernel macros. For this project’s stated manual-hook mode (`CONFIG_KSU_MANUAL_HOOK=y` per C98/workflow), **there is no evidence of a manual fstatat64 hook** — treat as a gap to be closed only after confirming exact T225 definitions/macros and avoiding double-hooking if another path is later enabled.
3. **For `stat64` / `lstat64` (path-based, 32-bit compat in AArch32 table per mirror):** no KSU handlers and no workflow hooks exist. Options (must be proven against exact T225 source): (a) add entry-time `ksu_handle_stat`-style rewrite in the actual syscall wrappers **only if** they exist as shown in exact `fs/stat.c` (mirror shows `SYSCALL_DEFINE2(stat64/lstat64)` calling `vfs_stat/vfs_lstat` then `cp_new_stat64`) — but `ksu_handle_stat` rewrites the *filename user pointer* for `/system/bin/su`; that is an entry-path concern and would need to run before `vfs_*` resolves the path. (b) alternatively, hook at a shared path entry point (`vfs_stat`/`vfs_lstat`) only if semantics match (and ensure no duplicate effects). **Any patch requires exact call-site proof and handler signature/argument compatibility.**
4. **Return hooks (`ksu_handle_newfstat_ret`, `ksu_handle_fstat64_ret`):** these adjust init.rc size in `struct stat`/`struct stat64` for init context when `ksu_vfs_read_hook` is set. `ksu_common_newfstat_ret` already branches on `type` and, when compiled, handles `stat64` layout/size. However, they are only invoked where the project/workflow wires them (manual path currently wires `fstat64` syscall wrapper success path and `newfstat`/`fstat` success path). Wiring return hooks for `stat64`/`lstat64`/`fstatat64` would require knowing their exact copyout points in T225 `fs/stat.c` and ensuring the `statbuf` pointer/type is handled correctly (and LE-only note for stat64 path in current code). **Do not copy `ksu_handle_fstat64_ret` pattern to other stat64-family wrappers without verifying ABI/layout and the exact `statbuf` type passed.**
5. **Handler semantics (must not conflate):**
   - `ksu_handle_stat` (sucompat.c): entry-time, takes `(*dfd,*filename_user,*flags)`, may rewrite `*filename_user` when path is `/system/bin/su` (allowlist+enabled). Used for newfstatat path in KSU dispatch and manually wired for `newfstatat` in workflow.
   - `ksu_handle_newfstat_ret` / `ksu_handle_fstat64_ret`: return-time, take fd and `statbuf` pointer, adjust init.rc file size in the stat buffer for init process under `ksu_vfs_read_hook`. Different purpose than path rewrite.
6. **If evidence remains insufficient:** state “evidence insufficient” for any proposed patch to `stat64`/`lstat64`/`fstatat64` until exact T225 `fs/stat.c` (and unistd/macros) are extracted and reviewed line-by-line (e.g., via a completed C101-style artifact).

## 8) Risks and unresolved questions

- **Exact T225 source not inspected in this session:** all syscall-body/line claims for the final T225 tree rely on task/C99/C100 statements and on the mirror for structure. A direct diff/audit of extracted T225 `fs/stat.c` is required for a final “exact” claim beyond what C100 already asserted.
- **Hook mode mismatch risk:** manual-hook workflow coverage differs from Kprobes/syscall-table-hook coverage (notably fstatat64). Mixing modes or assumptions can lead to duplicate or missing hooks.
- **ABI/endianness:** `ksu_common_newfstat_ret` has a `// WARNING: LE-only!!!` comment for stat64 handling; T225 is ARM64 (LE in practice) but this must be stated explicitly when reusing logic.
- **User pointer handling:** handlers use `strncpy_from_user_nofault` / `copy_from_user` / `copy_to_user` patterns from pinned code; any new call site must pass correct user pointers and respect error paths (workflow inserts hooks at specific “success” points for return adjustments, e.g. after `cp_new_stat*` succeeded).
- **Duplicate processing:** if both a shared VFS hook and per-syscall hooks are added, ensure the same logical action (e.g., SU path rewrite) is not applied twice.
- **seccomp/layout and other 4.19 concerns:** tracked separately in C98 (open items) — out of direct scope here but relevant to overall KernelSU compatibility posture.
- **Unresolved:** exact presence/behavior of `__NR_fstatat64` in the exact T225 compiled config/tree and whether any userspace on T225 BEYE4 invokes `stat64`/`lstat64`/`fstatat64` in practice (runtime not tested).

## 9) Clear separation: source coverage vs compile validation vs runtime validation vs installation readiness

- **Source coverage (this audit, partial):** Pinned KernelSU `e5f5ec9` handlers and dispatch/wiring reviewed from fetched sources; project manual-hook workflow wiring reviewed from repo file; structural syscall layout reviewed from a public 4.19 mirror and from C99/C100 summaries. **Exact T225 extracted source files were not opened in this session.**
- **Compile validation:** Not performed here. Prior project evidence (e.g., Build #310 context in README, C100 workflow actions described in docs) is outside this session’s execution; this report does not add new compile results.
- **Runtime validation:** **None.** No device tests performed.
- **Installation readiness:** **HOLD / NO-GO** per repository safety policy and prior audits; this audit makes no installation recommendation.

## 10) Commands/tools used (reproducibility notes)

- GitHub MCP: `github_inzaahop_dot_get_file_contents` (repo `inzaahop-dot/gta7lite-kernel-ksunext`, paths including `README.md`, `docs`, `docs/audits/*`, `.github/workflows/t225-beye4-kernelsu-compile-test.yml` at ref `audit/c100-exact-t225-compat-source-v2`), `github_inzaahop_dot_list_branches`, `github_inzaahop_dot_create_branch` (created `audit/c102-opencode-vfs` from `audit/c100-exact-t225-compat-source-v2`), `github_inzaahop_dot_create_or_update_file` (this report).
- `execute` (Code Mode) with `fetch`: retrieved raw files from `https://raw.githubusercontent.com/KernelSU-Next/KernelSU-Next/e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a/...` (sucompat.h/c, ksud_integration.c, hook_manager.c, syscall_table_hook.c, supercall.c) and from `https://raw.githubusercontent.com/gta7lite/android_kernel_samsung_ot8/4497b6897b9d97053bcd99c2551ef2356cb69278/...` (`fs/stat.c`, `arch/arm64/include/asm/unistd32.h`), and fetched workflow raw URL for line inspection.
- Shell (`shell` tool): attempted once early in conversation context but **rejected** (non-interactive permission); **no shell commands executed successfully** in this task run.
- No local archive downloads/unpacks performed.

## 11) Deliverable note (filename conflict)

Task file stated deliverable: `docs/audits/C102-EXACT-T225-VFS-COMPAT-HOOK-COVERAGE.md` (this file). A user message in this chat referenced a different name (`C102-EXACT-T225-VFS-COMPAT-AUDIT.md`); **this report uses the task-file name** as required.

Reload