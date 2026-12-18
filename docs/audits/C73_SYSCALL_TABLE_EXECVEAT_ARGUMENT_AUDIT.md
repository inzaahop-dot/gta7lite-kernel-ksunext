# C73 — KernelSU Next syscall-table execveat argument audit

**Date:** 2026-12-18
**Pinned upstream revision:** e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a
**Target integration:** T225 BEYE4, Linux 4.19.191, ARM64
**Build evidence:** successful compile-only runs #380 and #381
**Disposition:** STATIC LOGIC REVIEW FAIL — execveat wrapper argument-index defect identified. Runtime behavior remains untested.

## 1. Sources inspected

- syscall_table_hook.c — blob 6aa55e711d6a9cb2ab01b482a0478251f9daf237
- arch.h — blob de518bbfbab38d04c344704f51b25279ec64aee8
- sucompat.c — blob f6bd4da9207ecc89354fbec426752ca9f536557c
- adb_root.c — blob 57ae7977c2d0a9947c7e5343b202c55fce626781

All files were inspected at the pinned upstream revision, not inferred from symbol names alone.

## 2. Finding: execveat wrapper checks the wrong argument slot

In syscall_table_hook.c, ksu_sth_execveat() gates the execveat handling using PT_REGS_SYSCALL_PARM4(regs) == 0. In the ARM64 mapping in arch.h, PT_REGS_SYSCALL_PARM4 expands to regs[3].

For the Linux execveat syscall, the argument order is:

1. dirfd — regs[0]
2. pathname — regs[1]
3. argv — regs[2]
4. envp — regs[3]
5. flags — regs[4]

The flags slot is PT_REGS_PARM5(regs), not PT_REGS_SYSCALL_PARM4(regs). The same pinned sucompat.c implementation checks PT_REGS_PARM5(regs) when validating execveat flags, corroborating the argument mapping.

Consequently, the wrapper's current condition tests whether envp is null rather than whether flags are zero. For the common execveat form with a non-null environment vector, the condition is false and the wrapper skips both the execveat sucompat handler and the init/ADB execveat handling block. The ordinary syscall still proceeds through the saved original handler, so this is a feature-path correctness defect rather than proof of a kernel crash.

**Severity:** High for execveat-based compatibility paths; compile success does not detect this semantic error.

## 3. Additional coverage limitation: compat syscall table

The inspected implementation resolves and patches the native sys_call_table. This source file does not show a separate compat_sys_call_table hook or compat-specific wrapper registration. The successful ARM64 build therefore does not establish interception of 32-bit compat syscalls. This remains an explicit unverified coverage gap, not a claim that every 32-bit path necessarily fails.

## 4. What the build results do and do not prove

Runs #380 and #381 prove that the pinned source compiles and that the expected hook symbols are present in the linked ELF. They do not prove argument correctness or runtime behavior. The execveat argument-index defect is an example of a logic error that compile and symbol audits cannot catch.

## 5. Required disposition

- Mark syscall-table hook runtime-readiness as NOT ESTABLISHED.
- Keep the project HOLD / NO-GO.
- Do not produce or use a device-installable artifact from this result.
- Any future source change must be reviewed statically and recompiled in compile-only CI; runtime behavior remains outside this audit.

**Final result: compile-only PASS, syscall-table execveat logic audit FAIL, overall project HOLD / NO-GO.**
