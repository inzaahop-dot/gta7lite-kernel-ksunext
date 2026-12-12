# C100 result and C101 next step

## C100 exact-source audit

The C100 GitHub Actions run completed successfully. Both pinned Samsung OSRC archives passed SHA-256 verification, and the exact assembled T225XXSBEYE4 source defined `stat64`, `lstat64`, and `fstatat64`.

A defect was found in the first report's marker matcher: substring matching treated `fstat64_pattern` as if it were the separate `stat64_pattern`. The C100 workflow matcher is now corrected to require exact identifier boundaries. The earlier C100 artifact's marker row for `stat64` is superseded and must not be used as evidence.

The committed compile workflow contains no exact path-hook marker for any of:
- `stat64`
- `lstat64`
- `fstatat64`

This confirms a source-integration gap in the current workflow. It does not prove that Android userspace invokes all three syscalls or that the gap causes a runtime failure.

## C101 follow-up

A read-only workflow was added at `.github/workflows/c101-exact-t225-stat-hook-design.yml` to extract exact T225 syscall bodies and the pinned KernelSU Next handler definitions. It is not yet executed; its output must be reviewed before proposing any hook changes.

Important design question: KernelSU's documented manual integration calls `ksu_handle_stat` in the shared VFS stat path on applicable kernel versions. Before patching individual syscall wrappers, inspect the exact T225 `vfs_fstatat` implementation and confirm whether all relevant compat wrappers flow through it. Avoid duplicate hooks and avoid blindly inserting calls into wrappers.

## Safety boundary

No kernel source patch, defconfig change, package, signing, or device operation is performed by these audits. Installation remains HOLD / NO-GO pending exact-source integration review, compile validation, and separate device/runtime gates.
