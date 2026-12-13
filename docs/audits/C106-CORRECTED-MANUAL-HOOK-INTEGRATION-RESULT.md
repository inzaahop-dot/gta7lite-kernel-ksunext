# C106 — Corrected Manual Hook Integration Result

Date: 2026-12-13

## Provenance

- Target: Samsung SM-T225, exact T225XXSBEYE4 source snapshot.
- Base source evidence: C104 artifact before-snapshots from run 49118527063.
- KernelSU Next API reference: commit e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a.
- C106 run: 49121089665.
- C106 artifact: c106-corrected-manual-hook-integration, ID 16678647991.
- Artifact SHA-256: 02dbc90588dab2bd88a77710267870457f10194b648b2276e91cfce7d35b6124.
- Branch head used by the run: 3bcc75fcb06735cf2b8c47ad85c6070d34ed8aa4.

## Result

<badge>All source assertions passed</badge>

The workflow applied changes only to a disposable copy of the exact source snapshots and generated before/after snapshots plus nine unified diff files.

Validated checks:

1. Native newfstatat path rewrite calls ksu_handle_stat.
2. Compat fstatat64 path rewrite calls ksu_handle_stat.
3. Native newfstat return hook calls ksu_handle_newfstat_ret.
4. Compat fstat64 return hook calls ksu_handle_fstat64_ret.
5. Exec hook is placed at __do_execve_file, matching the pinned KSU comment.
6. Exec helper call is guarded against NULL filename.
7. No duplicate exec hook remains in do_execveat_common.
8. faccessat, read, reboot, and input hooks are present.
9. Reboot hook follows local declarations; its prototype is on a separate preprocessor line.
10. KSU Kconfig and Makefile wiring is present.
11. Target defconfig enables CONFIG_KSU=y and CONFIG_KSU_MANUAL_HOOK=y.

## Important scope limits

- No kernel compilation was performed.
- No Kconfig olddefconfig run was performed by C106.
- No boot.img was built or repacked.
- No firmware, boot image, or tablet partition was modified.
- No tablet flash was attempted.

## Next gate: C107 compile-workflow integration review

The existing compile-only workflow lives on work/t225-beye4-ksu-compile-test and currently contains the earlier C104 hook integration. Before running it against the C106 changes, update its disposable build path to use the C106 call sites and strengthen the Kbuild manual-hook gate to check compat fstatat64 coverage as well. Preserve its existing UAPI-5 Manager compatibility adjustments and source/toolchain pins. Then review the complete workflow YAML and build inputs before starting a compile-only run.

## Status

- C105 pinned API inventory: PASS.
- C106 corrected source transformation: PASS.
- Kernel compile: NOT RUN.
- Boot image validation: NOT RUN.
- Tablet flash: HOLD / NO-GO.
