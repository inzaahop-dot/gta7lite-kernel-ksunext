# C19 — Exact C104 hook-diff review and ARM32 compatibility disposition

Date: 2026-12-14
Target: SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / Linux 4.19.191.
Base: C17 commit `3845c572185e5434fb33fe9bc64fca386603d9f2`.
Branch: `audit/c19-exact-hook-coverage`.

## 1. Scope and evidence

C19 independently inspects:
- C103 exact T225 source artifact, run 49108859380, artifact 16673893343, SHA-256 `ddb24498cce178c5c9b2cd50480175bd4306bcbe96b2852793326e2f27e56458`.
- C104 transformation artifact from run 49118527063, artifact 16677752662, SHA-256 `802aea0910a89e9a97d72204dbfa9b1cafe6a21ebadb9739ec22aa09f63b5f96`.
- C104 workflow branch and the production compile workflow on `work/t225-beye4-lld-validation`.
- Corrected exact-reproduction run 49319259797, artifact 16773425154, SHA-256 `6dee0e7e97409b40fa64434876198a9511b36a7b25f1a55af0f4fb2b28db6fa2`.
- Pinned KernelSU Next source commit `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.

C103 and C104 archive SHA256 records agree exactly:
- T220 base: `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`.
- T225 BEYE4 delta: `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`.

The C104 BEFORE `fs/stat.c` hash equals the C103 extracted `fs/stat.c` hash:
`21bca9f3565e5d910948664b411781436c2d4b44dda8f0cb497d491806718e8b`.

The C104 artifact was produced by a successful read-only transformation job on main (run 49118527063). A later branch run 49317771919 completed successfully with the newer validation step. Its artifact is 16768678193 (218,679 bytes), SHA-256 `6ed382721528913053a368c4500270d2bd01c1c4c1c0486835388c05f11c7a1c`; the validation report records PASS for all nine source snapshots, hashes, diffs, and evidence markers. That run still used the pre-correction integration script and is not the final exact-reproduction result.

## 2. C104 artifact: what it actually proves

The artifact contains BEFORE and AFTER snapshots and nine non-empty diffs for:
- `fs/stat.c`
- `fs/open.c`
- `fs/exec.c`
- `fs/read_write.c`
- `kernel/reboot.c`
- `drivers/input/input.c`
- `drivers/Makefile`
- `drivers/Kconfig`
- `arch/arm64/configs/gta7lite_defconfig`

The exact T225 `fs/stat.c` BEFORE snapshot matches C103's extracted file hash. The archive hash records also match between C103 and C104. This ties the C104 diff to the same pinned T220 base + T225 BEYE4 delta source inputs.

The artifact proves the listed nine-file transformation was applied to a disposable source copy and the diffs were generated. It does not prove a kernel build or device runtime.

## 3. Critical correction: C104 was not a byte-for-byte reproduction of the production compile integration

The historical C104 artifacts from runs 49114115086, 49118527063, and 49317771919 did not fully reproduce the production workflow integration. Direct comparison showed the following differences.

Differences found:

1. **KernelSU Kbuild gate omitted from C104.** The production compile workflow modifies `work/KernelSU-Next/kernel/Kbuild` so its manual-hook gate checks for the seven expected hook names. C104 only copied the pinned Kbuild file into evidence; it did not modify it or snapshot a before/after Kbuild diff. The pinned Kbuild gate originally checks only `ksu_handle_sys_reboot`.
2. **Declaration guards differ.** Production compile integration wraps inserted extern declarations in `#ifdef CONFIG_KSU`; C104 leaves most declarations unguarded.
3. **Entry-hook guards differ.** Production compile integration wraps the `newfstatat` entry call and the input-event insertion in `#ifdef CONFIG_KSU`; C104's saved diff shows those insertions unguarded.
4. **Insertion validation differs.** Production compile integration validates exact function/declaration match counts and wraps the inserted declaration/call sites; C104 uses a less strict variant of the insertion helper.
5. The production integration step also documents the common exec path and MT6359 config preservation; C104's audit is narrower.

The actual nine C104 source-file call sites are useful evidence of where its script inserted hooks. They must not be presented as a complete byte-for-byte snapshot of the production build's patched source tree.

### Follow-up correction now applied to the C104 workflow branch

After identifying the discrepancy, the C104 workflow on `audit/c104-exact-t225-hook-integration` was updated in commit `ee097eef99c1de5e9c9c652eb03d054ad4a31fc2`:
- Its Python integration block now matches the production compile-workflow block after the one intentional path mapping (`source` → `work/source_copy`).
- It now snapshots the pinned KernelSU `kernel/Kbuild` before and after the integration and generates a tenth diff.
- Its validation step now requires all nine source diffs plus the Kbuild diff to match their snapshots.
- The corrected workflow's run is `49319259797`; at report update time it is queued/in progress. Its result is not claimed until the job and artifact are checked.

Thus the old C104 artifact remains a historical, incomplete reproduction, while the corrected workflow is the candidate exact-reproduction audit.

### Corrected evidence labels

- Historical C104 nine-file transformation: **PASS — as generated by its original script**.
- Historical C104 exact reproduction of all production integration edits: **FAIL**.
- Corrected C104 workflow: **PASS** — run 49319259797 completed successfully.
- Corrected C104 artifact: **10 diffs** (nine kernel-source files plus KernelSU Kbuild); all snapshot/diff validation checks passed.
- Corrected C104 Python integration block: **matches the production compile workflow after the single intentional source-root path mapping**.
- Production build success and repeatability: use separate Build #346 / Run #349 evidence, not C104.

## 4. Exact hook placement from C104 diff

| File / wrapper | Inserted call | Meaning |
|---|---|---|
| `fs/stat.c:newfstatat` | `ksu_handle_stat(&dfd, &filename, &flag)` | Entry-time path rewrite |
| `fs/stat.c:newfstat` | `ksu_handle_newfstat_ret(&fd, &statbuf)` after successful `cp_new_stat` | Return-side init.rc size adjustment |
| `fs/stat.c:fstat64` | `ksu_handle_fstat64_ret(&fd, &statbuf)` after successful `cp_new_stat64` | Return-side 64-bit stat-buffer adjustment |
| `fs/open.c:faccessat` | `ksu_handle_faccessat(...)` | Entry-time path rewrite |
| `fs/exec.c:do_execveat_common` | `ksu_handle_execveat(...)` | Common exec path |
| `fs/read_write.c:read` | `ksu_handle_sys_read(fd)` | Manual read hook |
| `kernel/reboot.c:reboot` | `ksu_handle_sys_reboot(...)` | Manual reboot hook |
| `drivers/input/input.c:input_event` | `ksu_handle_input_handle_event(...)` | Input hook |
| Kconfig/Makefile/defconfig | KSU integration entries/options | Build integration |

The C104 diff shows the newfstat return hook inside the `newfstat` wrapper, not inside `newfstatat`. The C104 diff also shows the fstat64 return hook after `cp_new_stat64`. These are return-side adjustments, not path-based sucompat hooks.

## 5. Exact T225 AArch32 stat-family coverage

C103 exact source inventory establishes:
- `stat64`, `lstat64`, `fstat64`, `fstatat64` wrappers exist in exact T225 BEYE4 `fs/stat.c`.
- AArch32 `unistd32.h` maps syscall numbers 195/196/197/327 to `sys_stat64`, `sys_lstat64`, `sys_fstat64`, and `sys_fstatat64`.
- Exact compat wrappers `newstat`, `newlstat`, `newfstatat`, and `newfstat` also exist in the source.

Pinned KernelSU Next source:
- `ksu_handle_stat` is the path rewrite helper used for `newfstatat`.
- `ksu_handle_newfstat_ret` and `ksu_handle_fstat64_ret` are return-side init.rc size adjustment helpers.
- No separate `ksu_handle_stat64` or `ksu_handle_lstat64` path handler was found in the pinned source.
- The tracepoint hook manager can dispatch `ksu_handle_stat` for `__NR_fstatat64` only when that macro is defined.
- The syscall-table-hook implementation shown contains a wrapper for `__NR_newfstatat`, not `__NR_fstatat64`.

The Kconfig makes the dynamic hook choice depend on `KSU && !KSU_MANUAL_HOOK`. The audited build selects `CONFIG_KSU_MANUAL_HOOK=y`, so the dynamic tracepoint/syscall-table hook backends are not the active path in this build. The direct manual integration is the relevant backend.

### Resulting feature coverage

C103's exact AArch32 table maps:
- `stat` 106 → `compat_sys_newstat`
- `lstat` 107 → `compat_sys_newlstat`
- `fstat` 108 → `compat_sys_newfstat`
- `stat64` 195 → `sys_stat64`
- `lstat64` 196 → `sys_lstat64`
- `fstat64` 197 → `sys_fstat64`
- `fstatat64` 327 → `sys_fstatat64`
- `faccessat` 334 → `sys_faccessat`

| AArch32 syscall | Exact target wrapper | Manual production hook | Result |
|---|---|---|---|
| `stat` (106) | `compat_sys_newstat` | None | Path rewrite GAP |
| `lstat` (107) | `compat_sys_newlstat` | None | Path rewrite GAP |
| `fstat` (108) | `compat_sys_newfstat` | None | FD-only; no path rewrite needed; no compat return adjustment shown |
| `stat64` (195) | `sys_stat64` | None | Path rewrite GAP |
| `lstat64` (196) | `sys_lstat64` | None | Path rewrite GAP |
| `fstat64` (197) | `sys_fstat64` | `ksu_handle_fstat64_ret` after successful copyout | Return-side adjustment only; not path rewrite |
| `fstatat64` (327) | `sys_fstatat64` | None in manual mode | Path rewrite GAP |
| `faccessat` (334) | `sys_faccessat` | `ksu_handle_faccessat` | Covered for this path |

The exact source also contains compat `newstat/newlstat/newfstat/newfstatat` wrappers; the AArch32 table entries above identify which wrappers the current target dispatches. In particular, the active `fstatat64` mapping is to `sys_fstatat64`, not the conditional compat `newfstatat` wrapper.

**Disposition:** the manual-mode AArch32 sucompat path-rewrite coverage is incomplete for `stat`, `lstat`, `stat64`, `lstat64`, and `fstatat64`. This is a confirmed feature-coverage gap in the current manual integration, not proof of a boot failure or KernelSU core root-grant failure. No runtime application failure has been demonstrated.

## 6. Duplicate hook dispatch

Because `CONFIG_KSU_MANUAL_HOOK=y` disables the dynamic hook choice in the audited Kconfig, the build should not simultaneously use the tracepoint or syscall-table backend for these same manual call sites. This avoids assuming duplicate dispatch merely because the upstream source contains those backends.

Runtime hook initialization is not tested, so the static Kconfig conclusion must not be upgraded into a runtime observation.

## 7. Required engineering decision

Before any source change:
1. Decide whether 32-bit `stat64/lstat64/fstatat64` sucompat path rewriting is a required project feature.
2. If yes, design explicit entry hooks against the exact T225 wrappers, with correct `dfd` and flag semantics and without double-dispatch.
3. Reconcile the production Kbuild gate and guarded declarations/calls in a fresh read-only C104 artifact.
4. Compile-only validate the resulting source; do not infer runtime behavior from compilation.

If the feature is not required, document it as an intentional limitation rather than silently claiming complete compat coverage.

## 8. Superseding C20 candidate

C19's AArch32 path-stat gap remains accurate for the previously audited Build #346 integration. A separate experimental branch subsequently adds manual hooks for the AArch32 path wrappers.

- Experimental branch: `work/t225-beye4-arm32-stat-compat-hooks`.
- C104 exact transformation run: `49323570166`, conclusion SUCCESS; artifact `16774742797`, SHA-256 `fa781e867f6ed9f5ef7cfb4fd1a1b5b89bcb5920554a2b47fb2807615f64cf42`.
- C104 validation confirms ten diffs and the expanded `fs/stat.c` hooks.
- Compile-only run `49323500503` has passed the integration step and is currently compiling; no compile PASS is claimed until it finishes.

The candidate is documented in C20. This does not retroactively change the historical C19 finding or establish runtime behavior.

## 9. Overall gate

- Exact T225 source and syscall inventory: **PASS** (C103).
- C104 disposable transformation artifact: **PASS** for its own nine-file diff.
- C104 as exact reproduction of production integration: **NOT PASS**; report wording corrected here.
- Native newfstatat path rewrite: **STATICALLY PRESENT**.
- AArch32 legacy stat-family path rewrite: **INCOMPLETE**.
- Kernel build/runtime/manager handshake on tablet: **NOT TESTED**.
- AVB OEM trust, DTBO SignerVer02/region choice, and restore path: **BLOCKED / UNKNOWN**.

**C19: PARTIAL PASS.** C19 corrects the C104 provenance claim and establishes the exact scope of the AArch32 manual-hook coverage gap.

**Overall project: HOLD. No READY TO FLASH.** No source patch, boot image, flash package, bootloader operation, or partition write is authorized by this report.
