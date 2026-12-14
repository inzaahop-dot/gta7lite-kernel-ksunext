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

## 5. Final CI and artifact evidence

### Compile-only build

- Run: [49323500503](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49323500503), build #371.
- Source commit at dispatch: `3e770efab51a6bae37cddd6c8f5e64f971daf0cd`.
- Conclusion: **SUCCESS**.
- Artifact ID: `16775307115`, size 7,945,983 bytes.
- Artifact SHA-256: `878bd5119eff4680713241046854be2ae6fad69e25371e517037bd05cb895585`.
- Exact source archive hashes in the build evidence match the C103/C104 evidence: T220 base `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`; T225 BEYE4 delta `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`.
- Build log contains `CC fs/stat.o`, `LD vmlinux`, `OBJCOPY arch/arm64/boot/Image`, `GZIP arch/arm64/boot/Image.gz`, and `MODPOST 9 modules`; no compiler error or unresolved KernelSU symbol is recorded.
- The integration step prints `AArch32/native path-stat hook coverage assertions: PASS`.
- Final kernel release: `4.19.191-28847731-abT225XXSBEYE4`.
- Image audit: gzip integrity PASS, ARM64 Image magic PASS, release match PASS; decompressed Image size 32,649,232 bytes, text offset `0x80000`, Image size field `0x264c000`.
- Final vmlinux audit: 260 defined `ksu_*` symbols, zero undefined `ksu_*` symbols; all seven required manual-hook symbols are present.
- Nine generated modules are ELF64 AArch64 and carry the expected T225 BEYE4 vermagic. Three duplicate-export warnings remain (`tpd_get_boot_mode`, `accdet_read_audio_res`, `accdet_late_init)); these were already observed in the earlier stock/control baseline and remain a separate runtime-triage item.

The artifact is evidence-only: it contains the build log, reports, DTB/DTBO audit files and nine module binaries. It does **not** contain `Image.gz`, `boot.img`, `recovery.img`, Odin TAR, or a flash package. The workflow did produce and inspect `Image.gz` during CI, but did not publish the kernel image.

### Module ABI comparison

Against the preserved previous compile-control artifact:
- `Module.symvers` SHA-256 is identical: `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`.
- `modules.order` SHA-256 is identical: `93b81d68c41122d488fcf3df8a00a76400a0a79f8ac80e26cd50095af85adfe5`.
- All nine `.ko` files are byte-for-byte identical to the previous control modules.
- Each module's ELF machine and vermagic match the target architecture/release.

This is strong static evidence that the AArch32 hook extension did not alter the external module symbol-version table, module ordering, or any of the nine built module binaries. It is not a module-load test on the tablet.

### Independent C104 transformation audit

- Latest run: [49325595345](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49325595345), audit run #12.
- Commit: `9c079552add5e9815309ef8842f53c15fca4059d`.
- Conclusion: **SUCCESS**.
- Artifact ID: `16775350281`, size 234,415 bytes.
- Artifact SHA-256: `1fe305b66b434aff28c6f49a9b499917785a08372ea851cd3410fad385c29b77`.
- Validation report: **RESULT: PASS** — nine kernel-source diffs plus KernelSU Kbuild diff, all checked against BEFORE/AFTER snapshots.
- The expanded `fs/stat.c` diff contains the AArch32 hooks and the existing native hooks.

The Python integration block in the compile workflow at commit `3e770ef` and the C104 audit workflow at commit `9c079552` was independently compared after the one intentional source-directory path substitution; the blocks are identical (17,876 characters).

## 6. Validation interpretation

The C20 source change is now compile-validated against the exact T225 BEYE4 source inputs and pinned KernelSU Next source revision. The independent C104 artifact confirms the same integration transformation.

The compile proves:
- the patched `fs/stat.c` compiles in the target ARM64 kernel build;
- the full KernelSU-enabled vmlinux links;
- the AArch32/native path-stat hook insertion assertions pass;
- the expected nine modules are generated with unchanged module ABI metadata versus the previous compile-control build.

It does **not** prove:
- that 32-bit apps on the tablet exercise every syscall wrapper as expected;
- runtime path rewriting, sucompat behavior, or root grants;
- KernelSU Manager handshake or service initialization;
- module loading, peripheral behavior, or boot stability;
- Samsung OEM AVB acceptance, DTBO regional selection, or a verified restore route.

The build artifact intentionally does not publish a kernel image or boot/flash package. No device action is justified by this compile-only result.

## 7. Gate

- Exact T225 source and archive provenance: **PASS**.
- AArch32 path-stat hook insertion assertions: **PASS**.
- Independent C104 exact-diff audit: **PASS**.
- Compile-only kernel build: **PASS**.
- Final KernelSU symbol audit: **PASS** (260 defined, zero undefined).
- Module ABI metadata and all nine module binaries vs previous compile-control: **PASS**.
- Tablet runtime / manager handshake / root grant: **NOT TESTED**.
- Module load / peripheral / boot stability: **NOT TESTED**.
- Samsung OEM AVB trust / DTBO SignerVer02 / region selection / restore route: **UNKNOWN or BLOCKED**.

**C20: PASS for source integration, independent transformation audit, compile, and static module-ABI checks.** Runtime behavior and device compatibility remain unestablished. Overall project: **HOLD. No READY TO FLASH.**
