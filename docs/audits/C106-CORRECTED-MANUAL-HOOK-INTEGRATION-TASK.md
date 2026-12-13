# C106 — Corrected Manual Hook Integration on Exact T225 Source

## Objective

Apply a corrected KernelSU Next manual-hook integration to a disposable copy of the exact Samsung SM-T225 T225XXSBEYE4 source. This stage is source transformation and validation only. It must not compile a kernel, build a boot image, alter the repository's kernel source, or flash the tablet.

## Pinned inputs

- T220 base archive SHA-256: 5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806
- T225 delta archive SHA-256: a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634
- KernelSU Next commit: e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a

## Required corrections over C104

1. Add ksu_handle_stat to both native newfstatat and compat fstatat64 syscall bodies. Exact T225 unistd32.h maps __NR_fstatat64 to sys_fstatat64, and pinned KernelSU hook_manager handles both syscall numbers.
2. Place the exec hook at __do_execve_file as documented by pinned kernel/core/init.c, not at do_execveat_common. Call only when filename is non-NULL and not an error pointer; pinned sucompat/runtime handlers dereference filename->name and must not receive NULL.
3. Guard KSU-only declarations and call sites with CONFIG_KSU, including the newfstatat path hook and input_event hook.
4. Place the reboot hook after local declarations in SYSCALL_DEFINE4(reboot).
5. Preserve the verified native newfstat return hook and compat fstat64 return hook.
6. Keep read, faccessat, input, and reboot hooks on the shared syscall/function paths confirmed by the exact T225 compat table.

## Validation

The workflow must:
- Verify the pinned archive hashes and exact KernelSU commit.
- Apply edits only to a disposable source copy.
- Produce before/after snapshots and unified diffs.
- Assert exactly one intended call in each target function.
- Assert both newfstatat and fstatat64 call ksu_handle_stat.
- Assert __do_execve_file contains the guarded exec hook and do_execveat_common does not.
- Assert CONFIG_KSU guards around KSU-only call sites.
- Record all checks in a machine-readable report.

## Explicit non-goals

- No kernel compilation.
- No boot.img construction or repacking.
- No AVB/vbmeta modification.
- No Odin/Download Mode flashing.
- No tablet modification.

## Gate

C106 can pass only if every source transformation and assertion succeeds. A C106 pass is still not compile-readiness or flash approval. Flash remains HOLD / NO-GO until separate build, image validation, and recovery-readiness gates pass.
