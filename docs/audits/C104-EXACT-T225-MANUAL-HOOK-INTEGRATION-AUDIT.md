# C104 — Exact T225 BEYE4 production manual-hook integration audit

Date: 2026-12-14
Target: Samsung SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / Linux 4.19.191.
Pinned KernelSU Next: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.
Branch: `audit/c104-exact-t225-hook-integration`.

## 1. Final status

**PASS — the C104 audit workflow applies the exact production compile-workflow Python integration block to a disposable copy, snapshots the nine kernel-source files plus KernelSU Kbuild, and validates all ten diffs. It now includes the AArch32 stat-family path hooks from the experimental candidate.**

This is a source transformation audit only. It does not compile, boot, flash, write partitions, test KernelSU on the tablet, or establish AVB acceptance.

## 2. Workflow provenance

Corrected workflow commit:
- Commit: `ee097eef99c1de5e9c9c652eb03d054ad4a31fc2`
- Run: [49319259797](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49319259797)
- Run conclusion: **success**
- Artifact ID: `16773425154`
- Artifact size: 234,188 bytes
- Artifact SHA-256: `6dee0e7e97409b40fa64434876198a9511b36a7b25f1a55af0f4fb2b28db6fa2`

The run completed these steps successfully: download/verify Samsung archives, exact source extraction, KernelSU pin checkout, BEFORE snapshots, production integration on disposable copy, AFTER snapshots/diffs, validation, and artifact upload.

The validation report records **RESULT: PASS**. It verifies all nine source-file snapshots and diffs, both Kbuild snapshots and hashes, the Kbuild diff, and exactly ten nonempty diff files.

Latest expanded-hook audit:
- Run: [49323570166](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49323570166)
- Workflow commit: `670e978705ffd0f81c472e49164d31fb71268d0c`
- Artifact ID: `16774742797`, size 234,416 bytes
- Artifact SHA-256: `fa781e867f6ed9f5ef7cfb4fd1a1b5b89bcb5920554a2b47fb2807615f64cf42`
- Run conclusion: **success**; validation report ends `RESULT: PASS`.


## 3. Source provenance

The workflow downloads and verifies:
- T220 base archive SHA-256: `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`.
- T225 BEYE4 delta archive SHA-256: `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`.

Extraction order: T220 `Kernel.tar.gz`, then overlay `T225XXSBEYE4_kernel.tar.gz` with `--strip-components=1`.

The C104 BEFORE `fs/stat.c` SHA-256 is `21bca9f3565e5d910948664b411781436c2d4b44dda8f0cb497d491806718e8b`, matching the independently collected C103 exact-source artifact.

## 4. Exact production integration reproduction

C104 now extracts the Python integration block from the production compile workflow and applies it to `work/source_copy`. The only intentional path substitution is `source` → `work/source_copy`. The block was compared after this path normalization and matches.

The audit snapshots:
- Nine source files: `fs/stat.c`, `fs/open.c`, `fs/exec.c`, `fs/read_write.c`, `kernel/reboot.c`, `drivers/input/input.c`, `drivers/Makefile`, `drivers/Kconfig`, `arch/arm64/configs/gta7lite_defconfig`.
- KernelSU `kernel/Kbuild` separately before and after the integration.

The Kbuild diff confirms the production workflow changes the manual-hook gate from checking only `ksu_handle_sys_reboot` to checking seven required hook names:
`ksu_handle_sys_reboot`, `ksu_handle_execveat`, `ksu_handle_faccessat`, `ksu_handle_sys_read`, `ksu_handle_stat`, `ksu_handle_newfstat_ret`, and `ksu_handle_input_handle_event`.

## 5. Production hook placements confirmed by the generated diffs

| File / function | Hook | Type |
|---|---|---|
| `kernel/reboot.c:SYSCALL_DEFINE4(reboot)` | `ksu_handle_sys_reboot` | Manual reboot hook |
| `fs/exec.c:do_execveat_common` | `ksu_handle_execveat` | Common exec path |
| `fs/open.c:SYSCALL_DEFINE3(faccessat)` | `ksu_handle_faccessat` | Entry path rewrite |
| `fs/read_write.c:SYSCALL_DEFINE3(read)` | `ksu_handle_sys_read` | Manual read hook |
| `fs/stat.c:SYSCALL_DEFINE4(newfstatat)` | `ksu_handle_stat` | Native entry path rewrite |
| `fs/stat.c:COMPAT_SYSCALL_DEFINE2(newstat)` | `ksu_handle_stat` | AArch32 syscall 106 path rewrite |
| `fs/stat.c:COMPAT_SYSCALL_DEFINE2(newlstat)` | `ksu_handle_stat` | AArch32 syscall 107 path rewrite |
| `fs/stat.c:SYSCALL_DEFINE2(stat64)` | `ksu_handle_stat` | AArch32 syscall 195 path rewrite |
| `fs/stat.c:SYSCALL_DEFINE2(lstat64)` | `ksu_handle_stat` | AArch32 syscall 196 path rewrite |
| `fs/stat.c:SYSCALL_DEFINE4(fstatat64)` | `ksu_handle_stat` | AArch32 syscall 327 path rewrite |
| `fs/stat.c:SYSCALL_DEFINE2(newfstat)` | `ksu_handle_newfstat_ret` after successful `cp_new_stat` | Return-side init.rc size adjustment |
| `fs/stat.c:SYSCALL_DEFINE2(fstat64)` | `ksu_handle_fstat64_ret` after successful `cp_new_stat64` | Return-side init.rc size adjustment |
| `drivers/input/input.c:input_event` | `ksu_handle_input_handle_event` | Input hook |

Declarations and hook calls are guarded with `#ifdef CONFIG_KSU` in the production integration. The defconfig selects `CONFIG_KSU=y` and `CONFIG_KSU_MANUAL_HOOK=y`.

## 6. ARM32 stat-family coverage

C103 exact source inventory establishes the AArch32 syscall table:
- `stat` 106 → `compat_sys_newstat`
- `lstat` 107 → `compat_sys_newlstat`
- `fstat` 108 → `compat_sys_newfstat`
- `stat64` 195 → `sys_stat64`
- `lstat64` 196 → `sys_lstat64`
- `fstat64` 197 → `sys_fstat64`
- `fstatat64` 327 → `sys_fstatat64`
- `faccessat` 334 → `sys_faccessat`

The expanded C104 diff confirms manual path hooks in `newstat`, `newlstat`, `stat64`, `lstat64`, and `fstatat64`, plus the existing native `newfstatat` and `faccessat` hooks. `fstat64` has the separate return-side size-adjustment hook. `fstat` is descriptor-only and does not require path rewriting.

For wrappers without dirfd/flags parameters, the integration passes NULL for those unused arguments. The pinned `ksu_handle_stat` implementation only dereferences `filename_user`; it does not dereference dirfd or flags. `fstatat64` receives its real dirfd and flags.

Kconfig selects `CONFIG_KSU_MANUAL_HOOK=y`, which excludes the dynamic tracepoint/syscall-table hook choice. The manual path hooks are therefore the active backend; the report does not assume duplicate dispatch from the inactive dynamic backend.

**Disposition:** the AArch32 stat-family path-rewrite gap identified in C19 is closed statically in the expanded candidate integration. This is not a runtime proof that 32-bit apps exercise every wrapper correctly, and it does not establish root grant, boot, or device compatibility.
## 7. Historical C104 artifact correction

Earlier C104 runs 49114115086 and 49118527063 produced nine-file artifacts from the pre-correction audit script. Those artifacts did not snapshot/modify KernelSU Kbuild and did not match production declaration guards. They remain historical records and are superseded for exact-reproduction purposes by run 49319259797 and its ten-diff artifact.

## 8. Gate table

| Check | Result |
|---|---|
| Samsung archive SHA verification | PASS |
| Exact T225 source extraction | PASS |
| Pinned KernelSU Next commit | PASS |
| Nine source BEFORE/AFTER snapshots | PASS |
| Nine source diffs match snapshots | PASS |
| KernelSU Kbuild BEFORE/AFTER snapshots | PASS |
| KernelSU Kbuild diff matches snapshots | PASS |
| Exactly ten nonempty diffs | PASS |
| Exact production integration script reproduction | PASS |
| AArch32 path-stat sucompat source coverage | PASS — exact wrapper hooks present; runtime not tested |
| Compile after this audit transformation | NOT RUN by C104 |
| Tablet runtime / manager handshake | NOT TESTED |
| Bootloader/AVB acceptance / restore | BLOCKED / UNKNOWN |

## 9. Final decision

**C104: PASS for exact source-transformation provenance and audit validation.**

**C104 closes the static AArch32 path-stat hook coverage gap in the expanded candidate.** The separate compile-only run must still pass before the candidate is considered build-validated; no runtime behavior or device boot acceptance is implied.

Overall project status remains **HOLD. No READY TO FLASH.**
