# OpenCode task — C102 exact T225 VFS and compat syscall audit

## Objective
Perform a read-only, evidence-backed audit of the exact Samsung SM-T225 BEYE4 kernel source and the pinned KernelSU Next revision. Determine whether KernelSU Next's stat/path hooks cover the relevant native and 32-bit compat syscall paths, and identify the correct shared integration point if one exists.

## Repository context
- Repository: inzaahop-dot/gta7lite-kernel-ksunext
- Working branch: audit/c100-exact-t225-compat-source-v2
- Exact source inputs:
  - T220 base archive URL: https://archive.org/download/samsung-opensource-13155/SM-T220_14_Opensource.zip
  - SHA256: 5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806
  - T225 BEYE4 delta URL: https://archive.org/download/samsung-opensource-13155/SM-T225_T225N_T227_14_Opensource_dts.zip
  - SHA256: a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634
  - Extract T220 Kernel.tar.gz, then overlay T225XXSBEYE4_kernel.tar.gz exactly as documented in the existing workflows.
- Pinned KernelSU Next commit: e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a
- C101 artifact SHA256 for extracted source/fs/stat.c: 21bca9f3565e5d910948664b411781436c2d4b44dda8f0cb497d491806718e8b

## Existing C101 evidence
Exact T225 fs/stat.c wrappers extracted:
- newfstatat -> vfs_fstatat()
- fstat -> vfs_fstat()
- newfstat -> vfs_fstat()
- fstat64 -> vfs_fstat()
- fstatat64 -> vfs_fstatat()

C101 did not extract separate stat64/lstat64 definitions. Do not interpret that as proof they are absent. They may be in compat syscall source, generated wrappers, macros, or another file.

Pinned KernelSU handler evidence:
- ksu_handle_fstat64_ret() is a return hook and calls ksu_common_newfstat_ret(... STAT_STAT64 ...).
- ksu_handle_newfstat_ret() is a return hook and calls ksu_common_newfstat_ret(... STAT_NATIVE ...).
- C101 did not extract ksu_handle_stat(), so locate its actual definition and all declarations/call sites.

## Required audit work
1. Verify both archive SHA256 hashes before using source.
2. Locate every definition and registration of:
   - stat64
   - lstat64
   - fstat64
   - fstatat64
   - newfstatat
   - newfstat
   - fstat
   Search the complete exact source tree, including arch/arm64, arch/arm, fs, include, and generated/compat syscall tables. Distinguish syscall table entries, wrapper definitions, aliases, macros, and actual implementations.
3. Locate the exact definitions and call graph for vfs_fstatat() and vfs_fstat(). Trace relevant compat wrappers into shared VFS helpers. Record exact file paths, line numbers, function signatures, and return flow.
4. Locate all pinned KernelSU Next stat/path handler declarations, definitions, call sites, and manual integration instructions. Inspect the exact pinned commit, not current upstream HEAD.
5. Determine whether one shared helper hook covers the needed compat and native paths. Explicitly identify any path that bypasses it.
6. Check whether the proposed handler expects entry-time arguments, return-time data, or both. Do not conflate ksu_handle_stat(), ksu_handle_fstat64_ret(), and ksu_handle_newfstat_ret().
7. Check for duplicate processing, ABI mismatches, LE-only assumptions, user-pointer handling, and error-path differences.
8. Inspect the pinned KernelSU Next UAPI and Manager compatibility check only if source paths can be located and verified; report kernel UAPI value and Manager comparison logic with exact source evidence.
9. Produce a concise C102 report with:
   - verified source hashes and pinned commit
   - syscall inventory table
   - call graph
   - hook coverage matrix
   - exact integration recommendation, or state that evidence is insufficient
   - risks and unresolved questions
   - clear distinction between source coverage, compile validation, runtime validation, and installation readiness.

## Strict safety and scope
- READ-ONLY. Do not edit kernel source, defconfig, build scripts, workflows, or release assets.
- Do not add hooks or propose a patch without proving the exact shared call path and handler semantics.
- Do not build, package, sign, flash, or instruct anyone to flash the tablet.
- Do not merge PR #55.
- If any source or command fails, diagnose and continue with alternate read-only methods. Do not stop at the first error.
- Do not fabricate line numbers, hashes, symbols, or test results.

## Deliverable
Create only:
- docs/audits/C102-EXACT-T225-VFS-COMPAT-HOOK-COVERAGE.md

Include exact line-numbered evidence and commands used so another reviewer can reproduce the findings. Commit the report on the working branch with message:
"docs: add C102 exact T225 VFS compat hook audit"

Do not change any other file.
