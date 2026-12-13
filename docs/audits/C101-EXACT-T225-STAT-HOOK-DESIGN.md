# C101 — Exact T225 stat syscall evidence

Status: workflow completed successfully; this report records the artifact output and its limitations.

## Run and provenance

- Repository: `inzaahop-dot/gta7lite-kernel-ksunext`
- Branch: `audit/c100-exact-t225-compat-source-v2`
- Workflow commit: `8dc2259fae4077a4ed7f930886754eebfc829e9e`
- Workflow run: `49012240653`
- Run conclusion: `success`
- Job: `exact-hook-design`, conclusion `success`
- Artifact: `c101-exact-t225-stat-hook-design`
- Artifact ID: `16633103293`
- Artifact SHA256: `818bf96de192df05b3b03707ec43df6b0522ae47d2c80eb11fc1aa2a433b3585`
- Pinned KernelSU Next commit checked out by workflow: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`

The workflow's download-and-verify step, exact-source extraction step, and artifact-upload step all completed successfully. The workflow downloaded the T220 base and T225 delta archives and ran `sha256sum -c` against these pinned digests:

- T220 base `SM-T220_14_Opensource.zip`: `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`
- T225 delta `SM-T225_T225N_T227_14_Opensource_dts.zip`: `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`

## Extracted exact-source syscall bodies

Artifact file: `C101-EXACT-T225-STAT-HOOK-DESIGN.md`

The artifact contains these five function bodies from the extracted `source/fs/stat.c`:

| Syscall wrapper | VFS helper observed in body | Result conversion |
|---|---|---|
| `newfstatat` | `vfs_fstatat(dfd, filename, &stat, flag)` | `cp_new_stat` |
| `fstat` | `vfs_fstat(fd, &stat)` | `cp_old_stat` |
| `newfstat` | `vfs_fstat(fd, &stat)` | `cp_new_stat` |
| `fstat64` | `vfs_fstat(fd, &stat)` | `cp_new_stat64` |
| `fstatat64` | `vfs_fstatat(dfd, filename, &stat, flag)` | `cp_new_stat64` |

SHA256 values emitted by the workflow:

- `source/fs/stat.c`: `21bca9f3565e5d910948664b411781436c2d4b44dda8f0cb497d491806718e8b`
- `source/arch/arm64/include/asm/unistd32.h`: `e19d04cd5e3b09337a53bb393381452375154667da42bd50c59b2ea004f40678`
- `ksu/kernel/runtime/ksud_integration.c`: `a87fafd8904cd7ac27ea999a06a750c01bff9bdcfaafcfb1072b52179a9b600d`

## Pinned KernelSU Next handlers extracted

The artifact successfully extracted two handler definitions:

- `ksu_handle_fstat64_ret`: checks `ksu_vfs_read_hook` and delegates to `ksu_common_newfstat_ret(..., STAT_STAT64, "sys_fstat64")`. The source comment warns: `LE-only`.
- `ksu_handle_newfstat_ret`: checks `ksu_vfs_read_hook` and delegates to `ksu_common_newfstat_ret(..., STAT_NATIVE, "sys_newfstat")`.

The artifact extractor reported two handler definitions. Its pattern did not return a definition for `ksu_handle_stat`; this is **not proof that the handler is absent**. Its declaration/call sites and the other hook backends still require direct inspection.

## Important limitations

- The artifact contains extracted function bodies and file hashes, but not source line numbers.
- The extraction script searched for specific `SYSCALL_DEFINE*` patterns. It found five definitions; it did not extract `stat64` or `lstat64`. This alone does not establish that these syscalls are absent; aliases, compat macros, alternate declarations, or pattern mismatch must be checked.
- The artifact includes a hash for `unistd32.h`, but does not include its syscall-number lines or a full syscall-number mapping.
- This run did not compile the kernel, change source files, modify defconfig, flash, or test runtime behavior.
- The workflow's successful archive verification and extraction establish provenance for the extracted files used by this run, but this report does not claim complete VFS call-graph coverage.

## Conclusion

C101 is confirmed as a successful read-only evidence workflow run. It provides exact-source evidence for the five extracted wrappers and two pinned KernelSU Next handler definitions. It is not a complete compat syscall audit and does not authorize hook changes, compilation claims, installation, or flashing.

Next required work: C103 must independently produce a fuller exact T225 source artifact with line-numbered call sites, compat syscall mappings, relevant VFS helpers, and pinned KernelSU handler/backend paths. Keep install readiness at HOLD / NO-GO until those checks and separate build/runtime gates are satisfied.
