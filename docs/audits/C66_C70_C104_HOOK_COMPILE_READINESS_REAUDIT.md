# C66–C70 C104 Manual-Hook Compile-Readiness Re-audit

**Audit date:** 2026-12-18  
**Target:** Samsung Galaxy Tab A7 Lite LTE, SM-T225 / gta7lite / gta7litexx  
**Firmware target:** T225XXSBEYE4, Android 14, MT6765, ARM64, Linux 4.19.191  
**Branch:** `audit/c66-c70-c104-hook-compile-blocker`  
**Base:** `audit/c61-c65-docs-evidence-consistency`  
**Scope:** inspection of the existing C104 workflow, its exact uploaded artifact, and the pinned KernelSU Next source revision. No device access, privileged operations, partition access, boot attempts, signing, or flashing.

## Executive disposition

**C104 patch-generation reproducibility: PASS WITH SCOPE LIMIT.**  
**C104 compile readiness: FAIL / NOT ESTABLISHED.**  
**Project release status: HOLD / NO-GO — DO NOT FLASH.**

This audit found that C104's successful workflow run proves that the nine source snapshots and ten generated diffs were captured consistently. It does not prove that the changed source compiles or links. The C104 workflow contains no kernel build, object compilation, MODPOST, or final link step.

A concrete source-level blocker is present in the generated `fs/stat.c` diff: the inserted call `ksu_handle_newfstat_ret(&fd, &statbuf)` is inside `SYSCALL_DEFINE4(newfstatat, ...)`, whose parameter list has `dfd`, `filename`, `statbuf`, and `flag`, but no local or parameter named `fd`. With `CONFIG_KSU=y`, this is an undeclared identifier unless some unshown macro changes the scope; no such mechanism is evidenced. C104 must not be treated as a compile-ready integration.

## Evidence identity

C104 workflow run:
- Run: [49325595345](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49325595345)
- Run number: 12
- Workflow: `.github/workflows/c104-exact-t225-hook-integration-audit.yml`
- Head commit: `9c079552add5e9815309ef8842f53c15fca4059d`
- Conclusion: success
- Artifact ID: `16775350281`
- Artifact name: `c104-exact-t225-hook-integration-audit`
- Artifact size: `234,415` bytes
- Artifact SHA-256: `1fe305b66b434aff28c6f49a9b499917785a08372ea851cd3410fad385c29b77`

Pinned KernelSU Next source revision recorded by C104:
- Commit: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`
- Commit title: `Merge pull request #1701 from omrxm18/port-dev-fixes`

## C66 — Artifact and workflow scope

**PASS — the artifact is a reproducible patch/snapshot audit, not a build.**

The uploaded artifact contains before/after snapshots, nine device-source diffs, the KernelSU Kbuild diff, archive hash records and a validation report. Its validation report checks:
- expected files and SHA-256 record counts;
- existence of before/after snapshots;
- nonempty diffs;
- diff-to-snapshot consistency;
- presence of marker files;
- exactly ten diff files.

Those checks all pass. They do not invoke a compiler or linker.

The workflow itself ends after generating diffs and uploading `c104_out/`. It does not run `make`, compile the changed translation units, run MODPOST, or link the KernelSU object. Therefore the successful GitHub Actions conclusion is not a successful kernel build.

## C67 — `newfstatat` undeclared identifier

**FAIL — concrete compile blocker in the generated patch.**

The C104 diff inserts:

```c
SYSCALL_DEFINE4(newfstatat, int, dfd, const char __user *, filename,
                struct stat __user *, statbuf, int, flag)
{
        struct kstat stat;
        int error;
#ifdef CONFIG_KSU
        ksu_handle_stat(&dfd, &filename, &flag);
#endif
        ...
        if (!error)
                error = cp_new_stat(&stat, statbuf);
#ifdef CONFIG_KSU
        if (!error)
                ksu_handle_newfstat_ret(&fd, &statbuf);
#endif
```

The function has `dfd`, not `fd`. No `fd` local is declared in the shown function. The hook call therefore references an identifier that is not in scope when `CONFIG_KSU=y`.

The C104 workflow's regex/snapshot validation cannot detect C identifier scope errors. This finding alone is sufficient to reject C104 as compile-ready.

## C68 — KernelSU API declaration/definition cross-check

**PARTIAL — some called APIs are confirmed; additional names remain unverified.**

At the exact pinned KernelSU Next revision, the inspected `kernel/feature/sucompat.c` and `kernel/feature/sucompat.h` contain declarations/definitions for:
- `ksu_handle_faccessat`
- `ksu_handle_stat`
- `ksu_handle_execveat` (the kernel-argument handler)

The same inspected files do not declare or define:
- `ksu_handle_newfstat_ret`
- `ksu_handle_fstat64_ret`
- `ksu_handle_sys_reboot` (also absent from the pinned `sucompat.c/h` pair; repository code search returned no indexed definition)

C104 inserts calls to all three names. Their implementation/linkage is therefore **not established by the evidence inspected**. The C104 Kbuild grep gate checks that the reboot call text appears in `kernel/reboot.c`, but it does not locate or verify a matching definition in the KernelSU object. The gate also does not check the `ksu_handle_fstat64_ret` token at all. This report does not claim an exhaustive search of every possible external or untracked file; a full source-tree symbol-definition audit and linker check are still required.

The C104 patch also inserts `ksu_handle_sys_read` and `ksu_handle_input_handle_event`. Their definitions are in the pinned revision's `kernel/runtime/ksud_integration.c`; the C104 `ksu_handle_sys_read(unsigned int fd)` declaration matches the pinned definition, and the input-hook signature also matches. These two calls are therefore not flagged as missing APIs.

A separate argument-layout problem exists in the `do_execveat_common` hook. The exact T225 source defines `struct user_arg_ptr` as a wrapper containing a compat flag (when `CONFIG_COMPAT` is enabled) and a union holding the native/compat argv pointer. C104 passes `&argv` to KernelSU's `ksu_handle_execveat`. In the pinned KernelSU `sucompat.c`, that handler casts its third argument directly to `const char *const *` and passes it to root-exec argument capture. A pointer to the wrapper structure is not the same as a pointer to the argument vector; with ARM64 compat enabled, the wrapper begins with the compat flag. This is a semantic argument-layout mismatch, especially for compat tasks, and requires a separately designed native/compat-safe adaptation. It is not resolved by the current void-pointer prototype.

## C69 — Kbuild hook gate adequacy

**FAIL — textual grep is not a compile/link validation.**

The modified KernelSU `Kbuild` gate uses `grep -q` against the kernel source to check that hook-name strings occur in selected files. This can establish that a token was inserted, but it does not establish:
- that the identifier is declared at the call site;
- that its argument types match the function prototype;
- that a definition exists in a linked object;
- that the symbol is exported/visible to the final link;
- that the hook is semantically placed on the intended syscall path.

The gate can pass while the C compiler rejects the `fd` reference or the linker reports missing hook definitions. A successful Kbuild gate must not be presented as proof of integration correctness.

## C70 — Required static closure before any new build claim

**OPEN — no new build is claimed by this audit.**

Before the C104 integration can be reconsidered as compile-ready, a separate read-only CI validation must:
1. correct the `newfstatat` scope mismatch using the exact KernelSU API contract (do not guess a replacement identifier or hook signature);
2. resolve the two unverified stat return-hook symbols against the pinned source; remove or implement them only with a reviewed API/behavior contract;
3. adapt the `execveat` argument bridge so native and compat `user_arg_ptr` values are handled correctly without reinterpreting the wrapper structure as a raw argv pointer;
4. inventory every inserted `ksu_handle_*` call against the pinned KernelSU source and prove one compatible declaration and definition for each;
5. verify the relevant argument types and return-path placement against the exact Linux 4.19.191 T225 source;
6. compile all changed translation units with `CONFIG_KSU=y`;
7. link the built-in KernelSU object and run MODPOST/final link checks;
8. preserve logs, source/archive hashes, config hash, toolchain identity and artifact digest.

No device-side test is proposed here. This audit does not authorize bootloader changes, AVB bypass, partition operations, installation or flashing.

## Final disposition

| Gate | Result |
|---|---|
| C104 artifact snapshot/diff consistency | PASS |
| C104 workflow compile coverage | NOT PRESENT |
| `newfstatat` identifier scope | FAIL |
| All inserted hook API definitions | PARTIAL / OPEN |
| Kbuild text-only hook gate | INSUFFICIENT |
| C104 compile readiness | FAIL / NOT ESTABLISHED |
| Device runtime and recovery | NOT TESTED / NOT VALIDATED |
| Project release | **HOLD / NO-GO — DO NOT FLASH** |

This re-audit supersedes any interpretation of C104's artifact-validation PASS as proof that the manual-hook integration compiles. The earlier #378 compile-only build remains a separate artifact and does not retroactively validate the C104 patch set.
