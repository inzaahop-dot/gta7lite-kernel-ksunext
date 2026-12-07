# C98 — KernelSU Next 4.19 hook-path and compatibility audit

Date: 2026-12-07  
Target: Samsung SM-T225 LTE / gta7lite / T225XXSBEYE4 / Linux 4.19.191  
Project branch: `audit/c96-config-parity-reconciliation`  
Pinned KernelSU Next source: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`  
Scope: static review of the pinned upstream KernelSU source, the project's manual-hook integration script, preserved build evidence, and a public Samsung 4.19 source mirror used only as a reference. No kernel source/config/workflow changes, rebuild, device write, boot attempt, or installation activity.

## Executive result

**C98: PARTIAL PASS — manual-hook design and principal call paths reviewed; seccomp compatibility evidence remains unresolved.**

The source pin is real and the upstream commit is GitHub-verified. The build evidence records `CONFIG_KSU=y` and `CONFIG_KSU_MANUAL_HOOK=y`. This is a manual-hook build, not a KernelSU Kprobes-hook build, even though the base kernel configuration also has `CONFIG_KPROBES=y` and `CONFIG_KRETPROBES=y`.

The most important finding is an evidence conflict around `struct seccomp` / `filter_count`. C16's statement that the 4.19 build keeps the legacy `put_seccomp_filter()` path and avoids the `filter_count` layout change is not independently demonstrated by the archived run evidence. The pinned upstream Kbuild contains a parse-time compatibility edit that adds `atomic_t filter_count` when the field is absent. The project workflow has a later conditional assertion that distinguishes the legacy and newer seccomp-release paths, but the archived report does not record which branch was selected. This must be resolved before claiming exact 4.19 seccomp/layout compatibility.

## Evidence identity

- KernelSU Next source commit: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`, subject `Merge pull request #1701 from omrxm18/port-dev-fixes`; GitHub reports the commit signature as verified.
- Build #346 run: `47662096402`.
- Build #346 KSU config record: `CONFIG_KPROBES=y`, `CONFIG_KRETPROBES=y`, `CONFIG_KSU=y`, `CONFIG_KSU_MANUAL_HOOK=y`.
- Manager target: KernelSU Next Stable 3.4.2, build 33355, UAPI 5.
- Existing ELF audit: 260 defined `ksu_*` symbols, zero undefined, seven selected manual-hook symbols present. Static ELF presence is not proof that all call sites are correct or that runtime initialization succeeds.

## Hook-mode selection

The pinned upstream `kernel/Kconfig` defines `KSU_MANUAL_HOOK` separately from the dynamic hook choice. The dynamic choice depends on `KSU && !KSU_MANUAL_HOOK`. Therefore:

- `CONFIG_KSU_MANUAL_HOOK=y` selects the manual integration path.
- `CONFIG_KSU_KPROBES_HOOK` is not selected by that configuration.
- The presence of `CONFIG_KPROBES=y` and `CONFIG_KRETPROBES=y` in the base config does not mean KernelSU uses its Kprobes/tracepoint hook manager.
- In the pinned `hook_manager.c`, the Kprobes/tracepoint implementation is under `#ifdef KSU_KPROBES_HOOK`; the alternate branch initializes the syscall hook manager without that implementation, then initializes setuid, sucompat, and AVC-spoof support.

This corrects any shorthand that described the Build #346 configuration as “KernelSU using Kprobes”.

## Manual call-site integration reviewed

The project's workflow integration step adds declarations and guarded calls at these locations:

| Kernel source location | KernelSU handler | Intended role |
|---|---|---|
| `kernel/reboot.c` — `SYSCALL_DEFINE4(reboot)` | `ksu_handle_sys_reboot` | KernelSU supercall dispatch |
| `fs/exec.c` — `do_execveat_common` | `ksu_handle_execveat` | Common native/compat exec path |
| `fs/open.c` — `SYSCALL_DEFINE3(faccessat)` | `ksu_handle_faccessat` | su-compat path rewriting |
| `fs/read_write.c` — `SYSCALL_DEFINE3(read)` | `ksu_handle_sys_read` | init.rc read proxy setup |
| `fs/stat.c` — `SYSCALL_DEFINE4(newfstatat)` | `ksu_handle_stat` | su-compat stat path |
| `fs/stat.c` — successful `newfstat` return | `ksu_handle_newfstat_ret` | init.rc size adjustment |
| `drivers/input/input.c` — `input_event` | `ksu_handle_input_handle_event` | volume-down safe-mode detection |

The workflow's insertion script requires unique function/statement matches and wraps calls in `#ifdef CONFIG_KSU`. Its Kbuild manual-hook gate checks for the expected handler names in the corresponding source files. The compile result and linked-symbol report show that the handler objects linked, but the archived evidence does not preserve a complete post-patch diff or hashes of all seven patched kernel source files. The source-insertion procedure is reviewable; exact post-injection source identity for the run is not independently reproducible from the current text report alone.

A public Samsung 4.19 source mirror (`gta7lite/android_kernel_samsung_ot8`, commit `4497b6897b9d97053bcd99c2551ef2356cb69278`) was inspected as a structural reference. It shows the expected syscall/function forms for reboot, execveat common path, faccessat, read, newfstatat/newfstat, and input_event. It is a T220XXS9EYA4 mirror, not the exact T225XXSBEYE4 source archive; it is not used as proof of exact target-source identity.

## LSM compatibility

The pinned KernelSU LSM implementation registers `inode_permission`, `inode_rename`, and `task_fix_setuid` hooks. For kernels from 4.11 up to 6.7 it calls the three-argument `security_add_hooks(..., "ksu")` form. The inspected Samsung 4.19 reference header exposes that signature and includes the `task_fix_setuid` hook head.

This supports API-shape compatibility at source level. It does not establish hook ordering, SELinux runtime behavior, policy mutation success, or correct boot-time initialization on the exact tablet.

## Critical unresolved item — seccomp field / task_struct layout

### Pinned upstream behavior

The pinned `kernel/Kbuild` contains a parse-time block that checks whether `include/linux/seccomp.h` contains `atomic_t filter_count;`. If absent, it inserts that field after `int mode;` and adds the atomic header include.

The pinned `kernel/policy/app_profile.c` uses `current->seccomp.filter_count` only in the newer seccomp-filter-release path selected for Linux >= 5.9 or when `KSU_OPTIONAL_SECCOMP_FILTER_RELEASE` is defined. The normal pre-5.9 branch calls `put_seccomp_filter(current)` and does not need `filter_count`.

### Project workflow evidence

The workflow's compatibility-backport step checks:
- if `put_seccomp_filter` exists, `filter_count` must be absent;
- otherwise, if `seccomp_filter_release` exists, `filter_count` must be present.

However, the committed `ksu-compatibility-backports.txt` records only the resulting SHA-256 of `include/linux/seccomp.h`; it does not record which conditional branch was selected or whether the field was present after Kbuild parsing. The UAPI compatibility note says to retain the legacy `put_seccomp_filter` path, but it does not include direct source evidence for that branch.

The Kbuild insertion block and workflow assertion therefore need a reconciled, run-specific result. The current report set is insufficient to state whether the actual Build #346 tree retained the legacy structure or used the optional filter-release path.

### Why this matters

In the inspected Linux 4.19 reference source:
- `struct task_struct` embeds `struct seccomp`.
- `struct seccomp` contains `mode` and `filter`, but no `filter_count`.

If `filter_count` is inserted into `struct seccomp`, the embedded `task_struct` layout changes. This does not automatically prove a runtime defect, but it is an ABI/layout consideration that the current `module_layout` and exported-symbol CRC checks do not settle. The reference mirror is not the exact target archive, so the final decision must use the exact source snapshot used by the build.

**C98 disposition: OPEN — do not repeat C16's “field not added” claim until the exact Build #346 source branch is recorded.**

## Required next static evidence (C99)

Before changing any source or rebuilding the kernel, add a read-only audit record to the compile workflow that captures, from the exact extracted T225 source after KernelSU Kbuild parsing:

1. Whether `put_seccomp_filter` exists in `kernel/seccomp.c` / `include/linux/seccomp.h`.
2. Whether `seccomp_filter_release` exists.
3. Whether `atomic_t filter_count;` exists in `include/linux/seccomp.h`.
4. Whether `KSU_OPTIONAL_SECCOMP_FILTER_RELEASE` is defined in the effective Kbuild flags.
5. The exact post-backport `include/linux/seccomp.h` content or a stable patch/diff against the pristine extracted source.
6. A comparison of `struct seccomp` and its embedding within `struct task_struct` between the stock-control and KernelSU build outputs, using debug type information where available.

The report must explicitly distinguish source-level field presence, effective compile-time macro selection, and resulting type layout. A passing compile is not a substitute for these checks.

## Final matrix

| Area | Result | Scope |
|---|---|---|
| KernelSU source pin | PASS | Exact commit recorded; GitHub signature verified |
| Manual hook mode selected | PASS | `CONFIG_KSU_MANUAL_HOOK=y` |
| KernelSU Kprobes hook mode selected | NO | Dynamic hook choice is disabled by manual mode |
| Seven manual handler symbols | PASS | Linked ELF presence only |
| Manual call-site integration procedure | PARTIAL PASS | Workflow source reviewed; post-patch source snapshot/diff not archived |
| LSM API shape for 4.19 | PARTIAL PASS | Reference-source signature and compile evidence; runtime not tested |
| Seccomp compatibility branch | OPEN | Exact selected branch not recorded |
| `struct seccomp` / `task_struct` layout parity | OPEN | Requires exact run-specific type-layout evidence |
| KernelSU runtime / manager communication | NOT TESTED | No device test |
| AVB / recovery / boot acceptance | BLOCKED / NOT ESTABLISHED | C93 and C11 remain open |

**Overall: HOLD — static hook integration is substantially documented, but seccomp branch and type-layout evidence must be reconciled before calling the 4.19 compatibility audit complete. No device testing or installation approval.**
