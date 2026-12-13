# C104 Artifact Review — superseded by C105

Date: 2026-12-13

This file contained preliminary findings that were corrected by the full C105 repository-wide audit. Do not use the two incorrect conclusions below.

## Corrections

1. The claim that C104 inserts ksu_handle_newfstat_ret into newfstatat with an undeclared fd was wrong. The C104 diff inserts that return hook into SYSCALL_DEFINE2(newfstat), whose parameter list includes unsigned int fd.
2. The claim that six C104 symbols were absent from the pinned KernelSU Next source was wrong. The full pinned-source audit found all six:
   - ksu_handle_sys_reboot — kernel/supercall/supercall.c
   - ksu_handle_sys_read — kernel/runtime/ksud_integration.c
   - ksu_handle_newfstat_ret — kernel/runtime/ksud_integration.c
   - ksu_handle_fstat64_ret — kernel/runtime/ksud_integration.c
   - ksu_input_hook — kernel/runtime/ksud_integration.c
   - ksu_handle_input_handle_event — kernel/runtime/ksud_integration.c

## Current verified status

The accurate findings are recorded in:
docs/audits/C105-EXACT-PINNED-API-AND-COMPAT-COVERAGE.md

C105 confirms the pinned API symbols and signatures are present. It identifies a missing compat fstatat64 path-rewrite call and an exec hook placement discrepancy that require resolution before compile-readiness review.

C104 Actions passed, but no kernel compilation or boot-image validation has been performed. Tablet flash remains HOLD / NO-GO.
