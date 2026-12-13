# C103 — Exact T225 BEYE4 source and VFS callgraph audit

Date: 2026-12-13 (UTC)
Repository: `inzaahop-dot/gta7lite-kernel-ksunext`
Report branch: `audit/c103-exact-t225-source`
Evidence workflow: `.github/workflows/c103-exact-t225-source-audit.yml`
Workflow run: [49108859380](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49108859380)
Job: `extract-and-audit` (success)
Artifact: `c103-exact-t225-source-audit` (ID `16673893343`)
Artifact digest: `sha256:ddb24498cce178c5c9b2cd50480175bd4306bcbe96b2852793326e2f27e56458`

## 1. Scope and provenance

This was a read-only source evidence run. It did not patch the kernel, change defconfig, compile, flash, or run tests on the tablet.

Important provenance detail: GitHub Actions was dispatched from branch `main`, commit `1d2eeabcfffd052f8da9c0dbf2cf0565412a21c6`, not from `audit/c103-exact-t225-source`. The workflow file on main performed the extraction. The downloaded Samsung archives are content-addressed by the pinned SHA256 values below, so the extracted source evidence is tied to those exact archive bytes; however, the workflow execution provenance remains `main`. This is recorded rather than silently describing it as a run from the audit branch.

Workflow steps all completed successfully:
1. Checkout project
2. Prepare directories
3. Download Samsung OSRC archives
4. Verify SHA256 before extraction
5. Extract T220 base then overlay T225 delta
6. Collect source files, SHA256 and grep evidence
7. Upload audit artifact

## 2. Exact Samsung source inputs

The workflow downloaded and successfully verified:

| Input | SHA256 |
|---|---|
| `SM-T220_14_Opensource.zip` (T220 base) | `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806` |
| `SM-T225_T225N_T227_14_Opensource_dts.zip` (T225 delta) | `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634` |

Extraction procedure succeeded:
- Extract T220 outer archive.
- Extract T220 `Kernel.tar.gz` into the source tree.
- Overlay `T225XXSBEYE4_kernel.tar.gz` from the T225 delta using `--strip-components=1`.

The artifact contains exact extracted files:
- `extracted/fs/stat.c`
- `extracted/fs/open.c`
- `extracted/fs/namei.c`
- `extracted/arch/arm64/include/asm/unistd32.h`

Key file SHA256 values:

| Exact extracted file | SHA256 |
|---|---|
| `fs/stat.c` | `21bca9f3565e5d910948664b411781436c2d4b44dda8f0cb497d491806718e8b` |
| `fs/open.c` | `5bb72091c467c89df5e38cdbe82eaf73ce63b89b6de3c4e7fa8a0f3199296276` |
| `fs/namei.c` | `3f73017874c02ad508dd16873b2c1862d1e73f3e6e2f486ec040bc8ec86f7012` |
| `arch/arm64/include/asm/unistd32.h` | `e19d04cd5e3b09337a53bb393381452375154667da42bd50c59b2ea004f40678` |

## 3. Exact syscall inventory from T225 BEYE4 `fs/stat.c`

The artifact's grep output confirms these definitions in the extracted T225 file:

- Legacy/native wrappers: `stat` (line 244), `lstat` (257), `fstat` (270).
- New native wrappers: `newstat` (333), `newlstat` (344), `newfstatat` (358), `newfstat` (371).
- 64-bit-layout wrappers: `stat64` (473), `lstat64` (485), `fstat64` (497), `fstatat64` (508).
- Compat wrappers: `newstat` (620), `newlstat` (632), `newfstatat` (645), `newfstat` (659).

This resolves the earlier extractor gap: `stat64` and `lstat64` are present in the exact extracted T225 source. They must not be described as absent.

## 4. Exact wrapper → VFS helper → copyout callgraph

Inspection of the extracted `fs/stat.c` bodies yields:

| Syscall wrapper | VFS operation | Copyout/conversion |
|---|---|---|
| `stat` | `vfs_stat(filename, &stat)` | `cp_old_stat` |
| `lstat` | `vfs_lstat(filename, &stat)` | `cp_old_stat` |
| `fstat` | `vfs_fstat(fd, &stat)` | `cp_old_stat` |
| `newstat` | `vfs_stat(filename, &stat)` | `cp_new_stat` |
| `newlstat` | `vfs_lstat(filename, &stat)` | `cp_new_stat` |
| `newfstatat` | `vfs_fstatat(dfd, filename, &stat, flag)` | `cp_new_stat` |
| `newfstat` | `vfs_fstat(fd, &stat)` | `cp_new_stat` |
| `stat64` | `vfs_stat(filename, &stat)` | `cp_new_stat64` |
| `lstat64` | `vfs_lstat(filename, &stat)` | `cp_new_stat64` |
| `fstat64` | `vfs_fstat(fd, &stat)` | `cp_new_stat64` |
| `fstatat64` | `vfs_fstatat(dfd, filename, &stat, flag)` | `cp_new_stat64` |
| compat `newstat` | `vfs_stat(filename, &stat)` | `cp_compat_stat` |
| compat `newlstat` | `vfs_lstat(filename, &stat)` | `cp_compat_stat` |
| compat `newfstatat` | `vfs_fstatat(dfd, filename, &stat, flag)` | `cp_compat_stat` |
| compat `newfstat` | `vfs_fstat(fd, &stat)` | `cp_compat_stat` |

The exact source therefore has four distinct path/fd VFS helper routes relevant here:
- path-following: `vfs_stat`
- path-no-follow: `vfs_lstat`
- dirfd/path: `vfs_fstatat`
- file-descriptor: `vfs_fstat`

The collected grep output shows these call sites in `fs/stat.c`. C103 copied `fs/open.c` and `fs/namei.c` and collected broad VFS grep evidence, but it did not emit full helper definitions or a complete cross-file internal callgraph for those helpers. Do not overstate this artifact as proving every internal namei/open implementation detail.

## 5. AArch32 compat syscall-number evidence

The exact extracted `arch/arm64/include/asm/unistd32.h` confirms:

| Compat syscall | Number | Table target |
|---|---:|---|
| `lstat` | 107 | `compat_sys_newlstat` |
| `fstat` | 108 | `compat_sys_newfstat` |
| `stat64` | 195 | `sys_stat64` |
| `lstat64` | 196 | `sys_lstat64` |
| `fstat64` | 197 | `sys_fstat64` |
| `fstatat64` | 327 | `sys_fstatat64` |

This establishes the AArch32 syscall table mappings in the exact extracted header. It does not by itself prove which calls a given userspace process makes at runtime.

## 6. KernelSU Next integration implications

Pinned KernelSU Next source previously audited in C101/C102: commit `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.

Relevant handler distinctions from that pinned source review:
- `ksu_handle_stat` is an entry-time sucompat path rewrite handler. It can rewrite the user filename pointer for the `/system/bin/su` path, subject to KSU enablement and UID allowlist checks. The KSU tracepoint/hook-manager dispatch was found to call it for `__NR_newfstatat`, and conditionally for `__NR_fstatat64` when that macro is defined.
- `ksu_handle_newfstat_ret` is a return-side handler for native `struct stat` output and init.rc size adjustment.
- `ksu_handle_fstat64_ret` is a return-side handler for `struct stat64` output and init.rc size adjustment; the pinned source contains an LE-only warning.
- These return-side handlers are not substitutes for entry-time path rewriting.

Earlier project workflow review found manual integration for `newfstatat`, native `newfstat/fstat` return adjustment, and conditional `fstat64` return adjustment. It did not show explicit manual-hook insertion for `stat64`, `lstat64`, or `fstatat64`.

### Coverage assessment (source-level only)

| Exact T225 syscall family | Exact wrapper exists? | Current project manual-hook evidence | Assessment |
|---|---|---|---|
| `newfstatat` | Yes | `ksu_handle_stat` entry hook | Covered by intended manual integration; compile/runtime still unverified |
| `newfstat` | Yes | `ksu_handle_newfstat_ret` return hook | Return adjustment only; not path rewrite |
| `fstat` | Yes | workflow matcher may wire native return helper depending on selected wrapper | Confirm exact patch result before relying on it |
| `fstat64` | Yes | conditional `ksu_handle_fstat64_ret` | Return adjustment only; not path rewrite |
| `stat64` | Yes | No explicit manual entry hook shown | Path-rewrite coverage gap |
| `lstat64` | Yes | No explicit manual entry hook shown | Path-rewrite coverage gap |
| `fstatat64` | Yes | No explicit manual insertion shown | Manual-hook coverage gap; KSU tracepoint path may conditionally dispatch `ksu_handle_stat` if enabled and macro exists |
| compat `newstat/newlstat/newfstatat/newfstat` | Yes | Not fully proven by this artifact's workflow patch inspection | Requires exact build-mode and dispatch audit |

Do not conflate `stat64/lstat64/fstatat64` path-based entry handling with `fstat64` return-side init.rc size adjustment. They are separate concerns.

## 7. Required next engineering checks

C103 is an exact-source inventory, not a patch authorization. Before changing the integration:
1. Re-run/inspect the actual compile workflow patch output against this exact source and confirm precisely which wrappers receive inserted calls.
2. Inspect pinned KernelSU Next dispatch source and selected config/backend together: `CONFIG_KSU_MANUAL_HOOK`, tracepoint/kprobe availability, syscall-table-hook selection, and AArch32 syscall macro definitions.
3. Build a deterministic coverage matrix for native and compat entry points, avoiding duplicate calls if multiple backends are active.
4. Only then design the smallest integration change for missing path wrappers; validate argument types, user-pointer semantics, and return/copyout placement against exact T225 source.
5. Compile and inspect the resulting image before any tablet operation.

## 8. Validation status and decision

- Exact archive SHA256 verification: **PASS**
- Exact T220 base + T225 BEYE4 delta extraction: **PASS**
- Exact T225 syscall wrapper inventory: **PASS**
- Exact AArch32 syscall table mapping inventory: **PASS**
- Wrapper → VFS helper → copyout mapping: **PASS** for the listed `fs/stat.c` bodies
- Full internal VFS/namei callgraph: **PARTIAL** (helper definitions/cross-file flow not fully emitted)
- KernelSU hook integration comparison: **PARTIAL**, based on pinned-source C101/C102 review and project workflow review; revalidate against actual compile-patched tree
- Kernel compile: **NOT RUN by C103**
- Tablet runtime test: **NOT RUN**
- Flash/install readiness: **HOLD / NO-GO**

C103 provides the exact source evidence needed to move to the next integration audit. It does not establish that the current kernel patch is correct or safe to flash.
