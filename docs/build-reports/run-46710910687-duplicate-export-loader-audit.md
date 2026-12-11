# Samsung SM-T225 BEYE4: exact duplicate-export loader audit

Date: 2026-12-01  
CI run: [#7 — T225 BEYE4 source tree audit](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46710910687)  
Audit commit: `dcb5991dbd4420c85a851928381e0c6f56b13c0a`

## Source provenance

The audited source tree was assembled from the Samsung OSRC release 13155 mirror archives:

- Base: `SM-T220_14_Opensource.zip`
  - SHA-256: `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`
- T225 delta: `SM-T225_T225N_T227_14_Opensource_dts.zip`, containing `T225XXSBEYE4_kernel.tar.gz`
  - SHA-256: `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`

These hashes are integrity pins for the mirror downloads, not Samsung-authenticated signatures.

The assembled source Makefile reports Linux `4.19.191`.

- Audited file: `source/kernel/module.c`
- SHA-256: `5c69ba10b576f0ce314a916877605f62b3ba2f0b1d3c74319800e1fcb338ccbd`

## Exact Samsung implementation

`verify_export_symbols()` starts at line 2279. It iterates over the candidate module's normal, GPL, GPL-future and (when configured) unused export tables. For every export, it calls `find_symbol(..., true, false)` against the existing symbol namespace. When a duplicate is found, the code logs the duplicate symbol and returns `-ENOEXEC`.

The rejection is not merely inferred from upstream: it is present in the exact Samsung source file and its function body.

`complete_formation()` starts at line 3680. At line 3687 it calls `verify_export_symbols(mod)` while holding `module_mutex`. If the result is negative, it jumps to the error path, unlocks the mutex and returns the error. The call occurs before `mod->state = MODULE_STATE_COMING`.

## Automated checks

All five checks passed in CI:

- `verify_export_symbols` definition found.
- Duplicate-export diagnostic found.
- `return -ENOEXEC` found.
- `complete_formation` definition found.
- `complete_formation` calls `verify_export_symbols`.

## Implication for the run #226 module audit

The run #226 build audit identified these duplicate providers:

- `tpd_get_boot_mode`: built-in kernel and `mt6359_battery.ko`.
- `accdet_read_audio_res`: built-in kernel and `mt6359-accdet.ko`.
- `accdet_late_init`: built-in kernel and `mt6359-accdet.ko`.

Given the Samsung loader implementation above, a candidate module re-exporting one of these names will be rejected with `-ENOEXEC` when the existing built-in provider is present in the running kernel's export namespace. Matching symbol CRCs do not bypass the duplicate-name rejection.

This establishes the loader's behavior and the incompatibility risk. It does **not** establish that the stock vendor image actually requests or loads either MT6359 module. The archived run #226 `modules-list.txt` was generated from build output, not from Samsung's vendor `modules.load`. Therefore no PMIC config or driver selection was changed.

## Scope

This was a source-only CI audit. It did not build a kernel, change source or configuration, create a firmware or flashable package, sign anything, or perform a device operation.
