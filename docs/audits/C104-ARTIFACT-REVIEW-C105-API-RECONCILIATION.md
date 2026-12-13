# C104 Artifact Review — C105 Pinned API Reconciliation

Date: 2026-12-13

## Scope

Read-only review of the C104 Actions artifact generated from the exact T225XXSBEYE4 source overlay and KernelSU Next commit `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.

C104 run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49118527063

Artifact: `c104-exact-t225-hook-integration-audit`  
Artifact ID: `16677752662`  
SHA-256: `802aea0910a89e9a97d72204dbfa9b1cafe6a21ebadb9739ec22aa09f63b5f96`

The ZIP passed integrity testing and contained 9 before snapshots, 9 after snapshots, and 9 diff files.

## Findings

### Blocker 1 — undeclared `fd` in the newfstatat integration

The C104 diff inserts:

```c
if (!error)
    ksu_handle_newfstat_ret(&fd, &statbuf);
```

inside `SYSCALL_DEFINE4(newfstatat, ...)`. That function has `dfd`, `filename`, `statbuf`, and `flag`; it does not declare `fd`. This is a compile-time error. The return hook is also conceptually attached to the wrong syscall family and must be reconciled with the actual KSU design before changing it.

### Blocker 2 — manual-hook symbols are not implemented by the pinned KSU source checked

C104 declares and calls the following symbols, but they are absent from the pinned `kernel/feature/sucompat.c`, `kernel/feature/sucompat.h`, `kernel/include/ksu.h`, and `kernel/extras.c` snapshots fetched at the exact pinned commit:

- `ksu_handle_sys_reboot`
- `ksu_handle_sys_read`
- `ksu_handle_newfstat_ret`
- `ksu_handle_fstat64_ret`
- `ksu_input_hook`
- `ksu_handle_input_handle_event`

C104 does not add definitions for these symbols. Unless another exact pinned source file supplies them, the resulting kernel link will fail. C105 must perform a repository-wide symbol-definition/reference audit and either provide justified implementations or remove unsupported calls.

### Confirmed existing APIs

The exact pinned `kernel/feature/sucompat.c` defines:

- `ksu_handle_faccessat(int *, const char __user **, int *, int *)`
- `ksu_handle_stat(int *, const char __user **, int *)`
- `ksu_handle_execveat(int *, struct filename **, void *, void *, int *)`

The corresponding first two declarations are present in `sucompat.h`; the execveat helper definition exists in `sucompat.c`. C104's call sites for these three helpers are broadly aligned with the pinned implementation signatures, subject to normal include/prototype and call-context validation.

### Coverage still unresolved

The C104 stat diff adds the path-rewrite hook only at `newfstatat`. The pinned `hook_manager.c` fast path explicitly handles both `__NR_newfstatat` and `__NR_fstatat64`. C105 must prove how the T225 32-bit compat syscall reaches the manual hook and separately assess `stat64`, `lstat64`, and compat wrappers. Do not infer coverage merely because similarly named syscall definitions exist.

### Kbuild gate weakness

The pinned KernelSU `kernel/Kbuild` manual-hook check only greps `kernel/reboot.c` for the text `ksu_handle_sys_reboot`. This proves only that the string exists, not that the function is declared, defined, linked, or that the remaining required hook families are integrated.

## C105 required work

1. Build an exact pinned-source symbol inventory: declarations, definitions, references, and object inclusion for every C104 hook symbol.
2. Resolve the `fd` compile error and verify each hook is inserted into the correct syscall/function body.
3. Map native arm64 and compat arm32 syscall routes for exec, access, stat, reboot, read, and input.
4. Confirm whether each hook is actually required by this pinned KSU version; do not carry hooks forward from a different KernelSU revision.
5. Produce a corrected disposable integration and machine-checkable source validation. Only after that should a separate compile-readiness stage be considered.

## Status

C104 Actions execution: PASS.  
C104 integration correctness: FAIL / BLOCKED by source-level findings above.  
Kernel compile: NOT RUN.  
Tablet flash: HOLD / NO-GO.

No firmware, defconfig, tablet, or boot image was modified by this review.
