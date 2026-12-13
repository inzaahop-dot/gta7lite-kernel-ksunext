# C105 — Exact Pinned API and Compat Coverage Review

Date: 2026-12-13

## Provenance

- Target: Samsung SM-T225, exact T225XXSBEYE4 source overlay.
- KernelSU Next commit: e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a.
- C104 run: 49118527063.
- C103 source audit run: 49108859380.
- C105 audit run: 49120327242.
- C105 artifact: c105-pinned-api-symbol-audit, ID 16678832259.
- C105 artifact SHA-256: 172e774351ce79d164b67435e68a15d23e1906bcb03b0c0d26513d2619242ace.

The C105 workflow downloaded the exact C104 and C103 artifacts, checked out the pinned KernelSU Next commit, and completed its source-level audit successfully.

## Correction to the preliminary C104 review

Two earlier claims were incorrect:

1. C104 does not insert ksu_handle_newfstat_ret into newfstatat. It inserts it into SYSCALL_DEFINE2(newfstat), whose parameter list contains unsigned int fd. The undeclared-fd claim is withdrawn.
2. The six questioned symbols are not missing. All six are present in the pinned KernelSU Next source tree.

## Pinned API symbol inventory

| Symbol | Exact pinned implementation |
|---|---|
| ksu_handle_sys_reboot | kernel/supercall/supercall.c:123 |
| ksu_handle_sys_read | kernel/runtime/ksud_integration.c:620 |
| ksu_handle_newfstat_ret | kernel/runtime/ksud_integration.c:1016 |
| ksu_handle_fstat64_ret | kernel/runtime/ksud_integration.c:1025 |
| ksu_input_hook | kernel/runtime/ksud_integration.c:180 |
| ksu_handle_input_handle_event | kernel/runtime/ksud_integration.c:651 |
| ksu_handle_execveat | kernel/core/init.c:39 |
| ksu_handle_stat | kernel/feature/sucompat.c:107 |
| ksu_handle_faccessat | kernel/feature/sucompat.c:81 |

The C104 declarations and argument types for these hooks match the corresponding pinned definitions at source level. In particular, ksu_handle_execveat is the wrapper in kernel/core/init.c, not the lower-level sucompat helper.

## Finding 1 — compat fstatat64 path rewrite is missing

The exact T225 32-bit syscall table maps:

- __NR_fstatat64 (327) to sys_fstatat64.

The pinned KernelSU hook_manager explicitly handles both __NR_newfstatat and __NR_fstatat64 and sends both through ksu_handle_stat.

C104 adds ksu_handle_stat to the native SYSCALL_DEFINE4(newfstatat) function, but the exact C104 after-snapshot shows no ksu_handle_stat call in SYSCALL_DEFINE4(fstatat64).

Therefore 32-bit compat fstatat64 path lookups bypass the manual path-rewrite hook. This is a confirmed coverage gap and must be fixed in a disposable source copy before compile-readiness review.

The C104 fstat64 return hook is present in SYSCALL_DEFINE2(fstat64), matching the pinned ksu_handle_fstat64_ret API. The native newfstat return hook is present in SYSCALL_DEFINE2(newfstat), matching ksu_handle_newfstat_ret.

The older stat64 and lstat64 path syscalls are not separately hooked by the pinned hook_manager fast path; this report does not classify their absence as a C104 deviation.

## Finding 2 — exec hook placement differs from the pinned KSU comment

C104 inserts ksu_handle_execveat at the start of do_execveat_common.

The pinned kernel/core/init.c comment explicitly identifies __do_execve_file as the manual call site. The exact T225 fs/exec.c shows that native and compat execve/execveat syscall wrappers route through do_execveat_common, while do_execve_file calls __do_execve_file directly and bypasses do_execveat_common.

This is a real call-site discrepancy. It is not yet classified as a proven runtime failure. C106 must reconcile the pinned comment and the filename-null behavior before changing the hook location. The pinned ksu_handle_execveat wrapper and its lower-level handlers dereference the filename object, so blindly moving the call to __do_execve_file could be unsafe when filename is NULL (the do_execve_file path).

## Finding 3 — KSU-disabled build guards are incomplete

The C104 after-snapshot has an unguarded ksu_handle_stat call in newfstatat and unguarded KSU extern declarations. The input_event integration also adds unguarded KSU references.

The target defconfig enables CONFIG_KSU=y, so this is not necessarily a blocker for the intended target configuration. However, the source integration should guard KSU-only declarations and calls consistently so that a non-KSU configuration remains buildable.

## Finding 4 — reboot hook placement

C104 calls ksu_handle_sys_reboot before the local variable declarations in SYSCALL_DEFINE4(reboot). The pinned helper returns zero for its handled cases, so ignoring the return value is consistent with the helper's current behavior. Move the call after local declarations in the next disposable integration to avoid declaration-after-statement warnings and keep the function style compatible with this 4.19 tree.

## Other compat paths

The exact T225 unistd32.h confirms:

- read maps to sys_read — C104 hooks the shared read syscall.
- reboot maps to sys_reboot — C104 hooks the shared reboot syscall.
- faccessat maps to sys_faccessat — C104 hooks the shared faccessat syscall.
- execve maps to compat_sys_execve and execveat to compat_sys_execveat — both compat wrappers route through do_execveat_common in the T225 fs/exec.c.
- fstat64 maps to sys_fstat64 — C104 adds the matching return hook.
- fstatat64 maps to sys_fstatat64 — C104 is missing the path-rewrite hook here.

## C106 required work

1. On a disposable copy of the exact T225 source, add ksu_handle_stat to the compat fstatat64 syscall body using the same dfd, filename, and flag argument pattern as newfstatat.
2. Reconcile exec hook placement against the pinned KSU comment and explicitly guard NULL filename before calling helpers that dereference filename->name. Do not insert duplicate calls.
3. Guard KSU-only declarations and calls consistently in fs/stat.c and drivers/input/input.c.
4. Move the reboot helper call after local declarations.
5. Produce before/after diffs and source-level assertions for all call sites and both native/compat stat paths.
6. Only after C106 passes should a separate compile-readiness stage be considered.

## Status

- C104 Actions script execution: PASS.
- C105 pinned API inventory: PASS.
- C104 manual-hook coverage completeness: BLOCKED pending C106.
- Kernel compile: NOT RUN.
- Boot image validation: NOT RUN.
- Tablet firmware modification or flash: NONE.
- Flash decision: HOLD / NO-GO.
