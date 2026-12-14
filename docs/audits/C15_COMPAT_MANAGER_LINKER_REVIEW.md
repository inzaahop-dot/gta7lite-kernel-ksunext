# C15 — compat syscall, manager version and linker review

Date: 2026-12-14
Target: Samsung SM-T225 / gta7lite / T225XXSBEYE4 / MT6765 / Linux 4.19.191 / ARM64.
Base: C14 commit `85cf1270cfd5432c7300bec632e0be24bc738ac6`.
Branch: `audit/c15-compat-manager-linker-review`.

## 1. Scope

Read-only review of the tracked workflow, archived run evidence, C99 compatibility audit, manager target record, and C14 report. No kernel source/config/workflow/image changes; no new build; no device or bootloader action.

Evidence categories:
- **Directly inspected**: tracked GitHub source/report content read for C15.
- **Run-recorded**: archived output from Actions run 47676527213; not re-executed.
- **Reference-only**: Samsung 4.19 mirror used in C99, not the exact T225 BEYE4 source snapshot.
- **Unknown**: unavailable exact source/runtime evidence.

## 2. ARM32 compat path-stat coverage

### What the workflow actually wires

The workflow's manual-hook integration:
- Adds `ksu_handle_stat(&dfd, &filename, &flag)` to the `newfstatat` syscall wrapper.
- Adds `ksu_handle_newfstat_ret(&fd, &statbuf)` to the selected `newfstat` or `fstat` descriptor-stat wrapper after successful `cp_new_stat()`.
- Conditionally adds `ksu_handle_fstat64_ret(&fd, &statbuf)` only if a `SYSCALL_DEFINE2(fstat64)` wrapper exists and its `cp_new_stat64()` success path matches.
- Does not add path-rewrite hooks to `stat64`, `lstat64`, or `fstatat64` wrappers.

The C99 report maps ARM32 syscall numbers to `sys_stat64`, `sys_lstat64`, `sys_fstat64`, and `sys_fstatat64` using a public Samsung 4.19 reference mirror. This is not an exact T225XXSBEYE4 source snapshot. The workflow's T225 source is assembled from a pinned T220 OSRC base archive plus a T225 BEYE4 delta; the complete extracted source tree and post-injection `fs/stat.c` were not retained as a standalone source artifact in the inspected repository evidence.

### C15 conclusion

**Confirmed limitation in the workflow logic:** the manual path-rewrite hook is attached to `newfstatat`, not to the three legacy path-stat wrappers above. Descriptor-result hooks are a different operation and do not replace path rewriting.

**Not confirmed:** whether every listed legacy wrapper exists in the exact assembled T225 source, how its compat syscall table resolves on this exact build, and whether a real app or manager flow depends on those paths. No runtime failure is demonstrated.

Therefore:
- Do not claim complete ARM32 path-stat hook coverage.
- Do not claim a proven runtime breakage.
- Keep compat path-stat coverage **OPEN / NO-GO for a full-coverage claim** until exact source excerpts and a bounded test plan exist.
- C15 makes no hook changes. A potential fix needs a separate design review against exact source, native/compat wrappers, pointer types, and duplicate-call prevention before any code is changed.

## 3. Manager build 33355 vs kernel KSU_VERSION 33327

Tracked manager record:
- Manager: KernelSU Next Stable 3.4.2, build 33355, UAPI 5.
- Driver GET_INFO UAPI: 5.
- Kernel build metadata: `KSU_VERSION=33327`, tag `v3.4.0-legacy`.
- Kernel source pin: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.

Archived `ksu-uapi-compatibility.txt` states that the driver reports UAPI 5 and the manager target expects UAPI 5. The version/build numbers 33327 and 33355 are distinct metadata values; the project record explicitly says no manager version spoofing is performed.

### C15 conclusion

**No UAPI mismatch is shown.** UAPI 5 matches on both sides in the archived evidence.

**No manager rejection is demonstrated.** The different build numbers alone do not prove incompatibility. The exact manager-side acceptance predicate and a successful runtime GET_INFO/handshake are not present in the inspected records.

Status: **UAPI STATIC MATCH / MANAGER RUNTIME HANDSHAKE UNKNOWN**. Keep the manager version question open as a runtime/API-contract check, not as a confirmed defect. Do not change KSU_VERSION merely to make the numbers look equal.

## 4. RWE LOAD segment

Archived `vmlinux-program-headers.txt` for run 47676527213 records:
- ELF type: EXEC, AArch64 kernel ELF.
- 20 program headers.
- LOAD segment at file offset `0x010800`, virtual address `0xffffff8008080800`, file/memory size `0x111cd98`, flags `RWE`, alignment `0x10000`.
- Section mapping associates this segment with `.text`.
- Other LOAD segments are split among RX and RW permissions.

The evidence proves that the archived ELF program header marks the segment RWE. It does **not** by itself prove that the running kernel maps executable text writable after boot: the ELF is a link-time artifact, and runtime mapping/protection behavior is not captured by this report.

C15 did not find a matching stock-control program-header dump for the same run in the inspected paths. The existing stock-vs-KernelSU section comparison compares `__modver` and `.rodata` content only; it is not a PHDR comparison. The exact linker script, full linker command line for the final link, and stock-control PHDR baseline therefore remain unverified in this stage.

### C15 conclusion

**RWE ELF flag: CONFIRMED. Runtime RWX mapping: UNKNOWN. Regression attribution: UNKNOWN.**

Do not label it harmless, but do not describe it as a proven runtime memory-protection failure. Resolve by preserving and comparing:
1. exact `vmlinux.lds`/included linker script inputs for the target source;
2. final link command and linker version/options;
3. stock-control and KernelSU `readelf -lW` outputs from the same source/toolchain run;
4. relevant runtime page-table/protection evidence, if it can be obtained through an authorized, non-invasive test.

No linker flags or scripts are changed in C15.

## 5. Duplicate exports

Archived warnings list:
- `tpd_get_boot_mode`
- `accdet_read_audio_res`
- `accdet_late_init`

The provider audit shows each symbol in both vmlinux and a corresponding module, with matching CRC values in the recorded output. This supports ABI CRC agreement; it does not prove that duplicate export registration is harmless or that the module loader's behavior is identical across all conditions.

Status: **WARNING / RUNTIME EFFECT UNKNOWN**. No source/config change is proposed in C15.

## 6. C15 gate table

| Question | C15 result |
|---|---|
| UAPI 5 manager/driver agreement | PASS — static evidence only |
| Manager build 33355 vs KSU_VERSION 33327 | OPEN — no rejection shown; runtime handshake absent |
| ARM32 legacy path-stat hook coverage | OPEN — workflow limitation confirmed; exact target runtime impact unknown |
| RWE ELF program header | CONFIRMED — RWE flag in archived ELF |
| Runtime RWX memory mapping | UNKNOWN |
| RWE introduced by KernelSU vs stock baseline | UNKNOWN — no comparable stock PHDR dump inspected |
| Duplicate exports | WARNING — matching CRCs; runtime effects unknown |
| KernelSU runtime on tablet | NOT TESTED |
| Boot/AVB/restore acceptance | HOLD — outside this stage |

## 7. Next evidence-only actions

1. Preserve exact T225 assembled source excerpts and hashes for `fs/stat.c` and `arch/arm64/include/asm/unistd32.h`; include the actual post-injection hook call list.
2. Determine from exact target source whether `stat64`, `lstat64`, and `fstatat64` wrappers exist and which compat table entries reach them.
3. Inspect the exact Manager 3.4.2 source/API contract for the driver's UAPI/version acceptance; if unavailable, keep runtime handshake unknown.
4. Archive stock and KernelSU PHDR output from a matched source/toolchain control, plus final linker command and linker script hash.
5. Keep all runtime, boot acceptance, AVB trust, and restore gates separate.

## 8. Final decision

**C15: PARTIAL.** It clarifies that 33327 vs 33355 is not a demonstrated UAPI incompatibility, confirms the exact workflow's limited path-stat hook coverage, and confirms an RWE ELF program header without overclaiming runtime RWX.

**Overall project: HOLD. No READY TO FLASH.** This report authorizes no installation, bootloader operation, image modification, or partition write.
