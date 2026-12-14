# C20 — AArch32 stat-family sucompat hook extension

Date: 2026-12-14
Target: Samsung SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / Linux 4.19.191.
Base: C19 exact-hook coverage review.
Experimental implementation branch: `work/t225-beye4-arm32-stat-compat-hooks`.
Audit branch: `audit/c20-arm32-stat-compat-validation`.

## 1. Scope

C20 addresses the C19 finding that manual-hook mode did not path-rewrite the AArch32 stat-family syscalls. This is a legacy KernelSU sucompat feature-coverage issue, not a root-grant or boot blocker.

The implementation is isolated on a separate experimental branch. No source was merged into the project's main line; no boot image or flash package is created.

## 2. Source-level changes

The production compile workflow now inserts `ksu_handle_stat` into the exact T225 BEYE4 wrappers:
- `COMPAT_SYSCALL_DEFINE2(newstat)` — AArch32 syscall 106.
- `COMPAT_SYSCALL_DEFINE2(newlstat)` — AArch32 syscall 107.
- `SYSCALL_DEFINE2(stat64)` — AArch32 syscall 195.
- `SYSCALL_DEFINE2(lstat64)` — AArch32 syscall 196.
- `SYSCALL_DEFINE4(fstatat64)` — AArch32 syscall 327.
- Existing native `SYSCALL_DEFINE4(newfstatat)` remains hooked.

The existing `fstat64` return-side hook remains separate; it is not treated as a path rewrite. `fstat` is descriptor-only and does not need path rewriting. AArch32 `faccessat` is already covered by the existing manual hook.

For wrappers with no dirfd/flags parameters, the integration passes NULL for those unused arguments. The pinned `ksu_handle_stat` implementation only dereferences `filename_user`; it does not dereference dirfd or flags. The actual `fstatat64` wrapper passes its real `dfd` and `flag`.

## 3. Duplicate-insertion defect and correction

The first integration attempt exposed an idempotency bug in the workflow helper: it checked whether a hook string existed anywhere in `fs/stat.c`, so a second wrapper needing the same call was skipped.

The helper now checks for an existing call only inside the matched function body. The compile workflow also fails closed unless each required wrapper contains exactly one expected hook call and exactly one global declaration exists.

A local deterministic test against the C103 exact T225 `fs/stat.c` artifact passed:
- six required wrappers found exactly once;
- exactly one hook call in each wrapper;
- exactly one `extern int ksu_handle_stat(...)` declaration.

## 4. Toolchain archive validation correction

The previous Clang archive SHA check failed on a newly generated Gitiles gzip archive even though the URL was pinned to the same immutable Gitiles commit. The experimental workflow now:
- pins Gitiles commit `0e9e7035bf8ad42437c6156e5950eab13655b26c`;
- validates gzip and tar structure;
- records the compressed archive SHA for provenance, without treating gzip-container bytes as the source identity;
- checks Clang 11.0.1 and embedded LLVM revision `b397f81060ce6d701042b782172ed13bee898b79`.

The current experimental run passed the Clang download/version step. This change does not alter kernel source or ABI; it changes only the reproducibility check for a generated archive wrapper.

## 5. CI state at report creation

Compile-only workflow:
- Run: [49323500503](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49323500503)
- Branch head at dispatch: `3e770ef`
- Status at report creation: **IN PROGRESS**, kernel compile step active.
- The production integration step and all preceding source/configuration checks completed successfully.

Independent C104 transformation audit:
- Run: [49323570166](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49323570166)
- Branch: `audit/c104-exact-t225-hook-integration`
- Run conclusion: **SUCCESS**.
- Artifact ID: `16774742797`, size 234,416 bytes.
- Artifact SHA-256: `fa781e867f6ed9f5ef7cfb4fd1a1b5b89bcb5920554a2b47fb2807615f64cf42`.
- Validation report: **RESULT: PASS** — nine source-file diffs plus the KernelSU Kbuild diff, all matched to their BEFORE/AFTER snapshots.
- The generated `fs/stat.c` diff contains the five new AArch32 path hooks plus the existing native `newfstatat` hook.

These runs are not declared PASS until their final conclusions and artifacts are inspected.

## 6. Expected validation after CI

If compile-only succeeds:
1. inspect build log for `fs/stat.o` and compat syscall compilation;
2. verify the output is still compile-only and contains no boot/flash package;
3. compare `Module.symvers`, `modules.order`, module vermagic, and config delta;
4. record kernel and artifact hashes;
5. compare the C104 ten-diff audit to the production workflow.

A successful compile establishes source/build compatibility only. It does not prove that the manager handshake, sucompat behavior, module loading, bootloader acceptance, AVB trust, or restore path works on the tablet.

## 7. Gate

At report creation:
- AArch32 path-stat hook insertion assertions: **PASS locally and in the compile workflow integration step**.
- Compile-only kernel build: **IN PROGRESS**.
- Independent C104 exact-diff audit: **IN PROGRESS**.
- Tablet runtime: **NOT TESTED**.
- AVB OEM trust / DTBO SignerVer02 / region selection / restore route: **UNKNOWN or BLOCKED**.

**C20: PARTIAL PASS — exact C104 transformation audit passed and all six required stat-path hook assertions passed; compile-only kernel build remains IN PROGRESS. Overall project: HOLD. No READY TO FLASH.**
