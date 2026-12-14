# C14 — KernelSU Next source and build-evidence review

Date: 2026-12-14
Target: Samsung SM-T225 / gta7lite / T225XXSBEYE4 / MT6765 / Linux 4.19.191 / ARM64.
Base: C13.1 commit `07f0c590c9849894f8c7120ea8ceb2217bfe492f`.
Branch: `audit/c14-kernelsu-next-source-review`.

## 1. Scope and evidence standard

C14 is a read-only review of the exact pinned KernelSU Next source, the tracked project workflow, and archived compile evidence. It does not modify kernel sources, configuration, CI workflows, images, partitions, or device state. No new build, flash, boot test, module load, or recovery test is performed.

Evidence labels:
- **Directly inspected** — content fetched from the exact GitHub commit/branch or tracked project file during C14.
- **Run-recorded** — archived output from the identified GitHub Actions run; the original runner was not re-executed in C14.
- **Inference** — conclusion derived from the tracked workflow plus successful run status.
- **Not tested** — requires runtime/device evidence.

## 2. Exact KernelSU Next pin

The project pins KernelSU Next commit:

`e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`

GitHub's commit API identifies it as:
- Subject: `Merge pull request #1701 from omrxm18/port-dev-fixes`
- Author/committer date: 2026-11-09
- GitHub signature status: **verified / valid**.

Direct source inspection confirms:
- `uapi/supercall.h` declares upstream `KERNEL_SU_UAPI_VERSION 6`.
- `EVENT_SERVICES` is part of the UAPI-5 history and remains implemented in `kernel/supercall/dispatch.c`. The one-shot branch returns 1 when services are first started and 0 when already started.
- `kernel/preinit/preinit.c` defaults `ksu_preinit_enabled` to `true` upstream.
- `kernel/policy/app_profile.c` uses the legacy `put_seccomp_filter(current)` path for kernels below 5.9 unless `KSU_OPTIONAL_SECCOMP_FILTER_RELEASE` is defined; the newer branch uses `current->seccomp.filter_count`.
- Upstream `kernel/Kbuild` contains a parse-time block that inserts `atomic_t filter_count;` into `struct seccomp` when absent.

## 3. Project workflow adaptation — directly inspected

The tracked workflow `.github/workflows/t225-beye4-kernelsu-compile-test.yml`:
1. Checks out exactly the pinned KernelSU commit and verifies `git rev-parse HEAD`.
2. Changes the one upstream UAPI-6 declaration to UAPI 5, requiring exactly one old declaration.
3. Verifies the pinned dispatch implementation contains the UAPI-5 `EVENT_SERVICES` start/skip semantics, including `services_started`, `return 1`, and `return 0`.
4. Changes the preinit default from `true` to `false`, requiring exactly one original setting.
5. Removes only the upstream Kbuild `filter_count` insertion block after confirming that the extracted kernel source contains `put_seccomp_filter`.
6. Later checks the resulting tree: if `put_seccomp_filter` exists, `filter_count` must be absent; otherwise, if `seccomp_filter_release` exists, `filter_count` must be present.
7. Integrates manual hooks and compiles with `CONFIG_KSU=y` and `CONFIG_KSU_MANUAL_HOOK=y`.

The workflow is conditional on the historical build branches. The archived run below records one of those branches, and its successful conclusion means the workflow's shell assertions did not fail. The exact patched source tree itself is not archived as a complete source snapshot; the workflow and resulting evidence are.

## 4. Archived run inspected

Run: [47676527213](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47676527213)

Archived `run-info.txt`:
- Commit: `733a3a6008bb43b3297a422a54f5b2abf3a02de9`
- Branch: `work/t225-beye4-lld-validation`
- Conclusion: `success`
- Build type: compile-only; no boot image or flashable package.

The repository archives:
- `ksu-uapi-compatibility.txt`
- `ksu-compatibility-backports.txt`
- `ksu-config.txt`
- `ksu-kbuild-dry-run.txt`
- `ksu-vmlinux-symbol-audit.txt`
- `duplicate-export-warnings.txt`
- `duplicate-export-provider-audit.txt`
- `vmlinux-program-headers.txt`
- stock-vs-KernelSU section comparison and other build metadata/logs.

The source archive integrity pins recorded for this run are:
- Samsung OSRC T220 base archive: SHA-256 `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`.
- T225 BEYE4 delta: SHA-256 `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`.

These are archive integrity pins, not proof of Samsung authenticity.

## 5. C14 findings

| Area | Result | Evidence / limitation |
|---|---|---|
| Upstream source identity | PASS | Exact commit fetched; GitHub reports verified signature. |
| UAPI 6 → 5 | PASS (workflow + run-recorded) | Workflow checks exact replacement and UAPI-5 event semantics; archived record says driver GET_INFO UAPI 5. |
| EVENT_SERVICES | PASS (source + workflow) | Upstream dispatch semantics directly inspected; workflow asserts the expected one-shot behavior. |
| Preinit default | PASS (workflow + run-recorded) | Workflow requires exact true→false replacement; UAPI record says disabled by default. Runtime preinit behavior is not tested. |
| Manual hook mode | PASS (run-recorded) | `CONFIG_KSU_MANUAL_HOOK=y`; not Kprobes hook mode. |
| Seccomp field injection | PASS for source-level guard; layout remains PARTIAL | Workflow confirms `put_seccomp_filter` before Kbuild, removes the upstream injection block, and later asserts `filter_count` absent. Successful run implies assertions passed. No DWARF comparison of complete `task_struct` layout is archived. |
| Linked KSU symbols | PASS (static ELF only) | 260 defined `ksu_*`, zero undefined; seven selected manual-hook symbols visible. Does not prove runtime initialization. |
| Duplicate exports | WARNING | Three warnings; provider audit shows duplicate exports with matching CRCs in vmlinux and corresponding modules. Runtime behavior is not established. |
| RWE LOAD segment | WARNING / OPEN | One LOAD segment is RWE and maps `.text`; the archived program-header report does not establish why it is emitted or whether it is an actual runtime protection failure. |
| Config parity | PASS (run-recorded) | Existing reports record KSU-only config differences; C14 did not recompute the full config diff. |
| Manager version code | OPEN | Manager target is build 33355; dry-run records kernel KSU_VERSION 33327 / legacy tag. UAPI 5 matches, but no exact manager acceptance predicate or runtime handshake is available. |
| 32-bit compat path-stat coverage | OPEN / NO-GO for full coverage claim | C99 identifies missing manual path hooks for `stat64`, `lstat64`, and `fstatat64`; exact target syscall execution and runtime impact remain untested. |
| Device runtime | NOT TESTED | No tablet KernelSU startup, manager handshake, root grant, SELinux, or module-load test. |

### Seccomp reconciliation

C98 correctly raised the question because upstream Kbuild contains an automatic field-injection block. The later C99 workflow review and the exact workflow fetched in C14 clarify the run path:
- The UAPI adaptation step first requires `put_seccomp_filter` in the exact extracted kernel source.
- It removes the upstream `filter_count` insertion block before Kbuild parsing.
- The later assertion requires `filter_count` to be absent whenever `put_seccomp_filter` is present.
- Run 47676527213 completed successfully on the branch to which that workflow condition applies.

Therefore the source-level field-injection guard is supported by workflow logic and successful-run evidence. This supersedes the older C98 wording that the selected branch was wholly unknown. It does **not** substitute for a direct DWARF/type-layout comparison of `struct seccomp` and `task_struct`.

### Manual-hook coverage caveat

The linked ELF contains the selected manual-hook symbols, including `ksu_handle_fstat64_ret`. That is not equivalent to complete 32-bit path-stat coverage. C99's review of the workflow identifies path-based `stat64`, `lstat64`, and `fstatat64` as not receiving the `ksu_handle_stat` path-rewrite hook. This is a source-coverage limitation; it is not proof of a specific runtime failure.

### Duplicate exports and RWE segment

The archived duplicate-export report lists:
- `tpd_get_boot_mode`
- `accdet_read_audio_res`
- `accdet_late_init`

The provider audit shows matching CRC values between vmlinux and the corresponding modules. This is useful ABI evidence, but it does not establish whether duplicate exports are harmless in every loader/runtime scenario.

The program-header report records an RWE LOAD segment at offset `0x010800`, virtual address `0xffffff8008080800`, file/memory size `0x111cd98`, mapped to `.text`. Do not silently classify this as safe or as a confirmed exploitability issue; it remains an unresolved build-hardening question.

## 6. Required follow-up

1. Preserve a run-specific assertion record explicitly stating that `put_seccomp_filter` was found and `filter_count` was absent after Kbuild parsing; the current success status plus workflow proves the gate passed, but not the literal stdout values.
2. If debug type data is available, compare `struct seccomp` and `task_struct` between stock-control and KernelSU outputs. Do not infer full layout parity from exported symbol CRCs alone.
3. Resolve the 32-bit path-stat hook gap by source review and a separate compatibility design review before making any claim of complete compat coverage. No source changes are made in C14.
4. Explain the RWE LOAD segment using the exact linker script, linker flags, and stock-control comparison; do not remove or alter linker flags without a separate review.
5. Resolve the 33327 kernel version-code vs 33355 manager build distinction from the exact manager source/API contract or a permitted runtime handshake.
6. Keep runtime/device testing, boot acceptance, AVB trust, and restore readiness as independent gates.

## 7. Gate decision

**C14: PARTIAL PASS — source pin, UAPI adaptation, manual-hook selection, and seccomp field-injection guard have static evidence.**

Open issues remain: 32-bit path-stat hook coverage, manager version-code contract, complete structure-layout comparison, duplicate-export runtime implications, RWE LOAD explanation, and all device runtime/boot/AVB/restore gates.

**Project overall status remains HOLD. No READY TO FLASH.** This report authorizes no installation, bootloader operation, image modification, or partition write.
