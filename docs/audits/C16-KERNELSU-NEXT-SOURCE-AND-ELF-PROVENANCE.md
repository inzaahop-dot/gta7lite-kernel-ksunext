# C16 — KernelSU Next source pin and linked-ELF provenance audit

Date: 2026-12-06  
Target: Samsung SM-T225 LTE / gta7lite / T225XXSBEYE4 / Linux 4.19.191  
Branch: `work/t225-beye4-lld-validation`  
Scope: read-only review of committed KernelSU provenance, configuration, Kbuild compatibility evidence, and final linked ELF symbol audit. No source mutation, device write, boot attempt, or installation procedure.

## Executive result

**KERNELSU NEXT STATIC LINK EVIDENCE: PASS IN RUN 47666649017. BUILD #346 ARTIFACT ATTRIBUTION: NOT ESTABLISHED BY THIS REPORT. DEVICE/RUNTIME: NOT TESTED.**

The repository contains a complete static evidence set under `docs/build-reports/run-47666649017/`. It records the exact KernelSU Next source commit, manager/UAPI target, effective KSU config, Kbuild compatibility check, and final linked `vmlinux` symbol audit.

Important provenance boundary: C15 identifies Build #346 as workflow run `47662096402`, commit `48650d173d359d6db8087c12e189bde95e51bd90`, artifact `15993974464`. The KernelSU ELF evidence inspected for this C16 report is stored under run `47666649017`, whose run-info records commit `101275830e9f3302f5cc07734a2703e01adf0c36`. These are distinct runs and commits. This report does not claim that the Build #346 ZIP itself contains or is identical to the separately audited `vmlinux`.

## KernelSU source and manager provenance

The committed `kernelsu-source-commit.txt` records:

- KernelSU Next source commit: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`
- Commit subject: `Merge pull request #1701 from omrxm18/port-dev-fixes`

The run manifest records:

- KernelSU Next legacy source commit: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`
- Compatibility target: UAPI 5
- Manager target: KernelSU Next Stable 3.4.2, build 33355, UAPI 5
- Build type: compile-only
- Target release: `4.19.191-28847731-abT225XXSBEYE4`

The UAPI compatibility record says the driver reports UAPI 5; EVENT_SERVICES is present and the one-shot path returns 1 to start services. UAPI-6 preinit is compiled for compatibility but disabled by default; the UAPI-6 symbol-lookup extension is not used by the UAPI-5 manager. It also records retaining the legacy Linux 4.19 seccomp path rather than adding an unused `filter_count` field to `task_struct`, avoiding an unnecessary structure-layout and MODVERSIONS CRC change.

## Effective Kconfig and Kbuild evidence

The run's `ksu-config.txt` records:

- `CONFIG_KPROBES=y`
- `CONFIG_KRETPROBES=y`
- `CONFIG_KSU=y`
- `CONFIG_KSU_MANUAL_HOOK=y`

The compatibility-backports record states that KernelSU Kbuild parsed with `CONFIG_KSU=y` and that parse-time compatibility edits were verified. It lists hash-pinned compatibility changes affecting namespace, seccomp, and SELinux source/header files. This is build-pipeline evidence; it is not an independent review of every upstream source line or proof of runtime hook behavior.

## Final linked ELF audit

The committed `ksu-vmlinux-symbol-audit.txt` records:

- ELF: `source/out/vmlinux`
- ELF class/data/type/machine: ELF64, little-endian, EXEC, AArch64
- Defined `ksu_*` symbols: **260**
- Undefined `ksu_*` symbols: **0**
- SHA-256 of audited `source/out/vmlinux`: `7b177f60a06b86b10a144b90ce8b21febd5af8f6958796c006c9baa7897d18ae`
- SHA-256 of defined-symbol listing: `ec83b0f30265b432b81504ea442a5b6e55911122265e788863e9ab956f722cd9`

Seven selected manual-hook symbols are explicitly reported present:

- `ksu_handle_sys_reboot`
- `ksu_handle_execveat`
- `ksu_handle_faccessat`
- `ksu_handle_sys_read`
- `ksu_handle_stat`
- `ksu_handle_newfstat_ret`
- `ksu_handle_input_handle_event`

The linked ELF contains source-path strings for KernelSU components under `drivers/kernelsu/`, including core initialization, compatibility, hook manager, LSM hooks, setuid hook, runtime/ksud integration, SELinux, allowlist/policy, supercall, and preinit components. This corroborates that KernelSU objects contributed to the linked image; it does not prove that all runtime paths execute successfully.

## Cross-run comparison and limitations

| Evidence | Run / commit | Result |
|---|---|---|
| C15 Build #346 artifact | 47662096402 / `48650d173d359d6db8087c12e189bde95e51bd90` | ZIP/module inventory verified; compile-only |
| C16 KernelSU ELF evidence | 47666649017 / `101275830e9f3302f5cc07734a2703e01adf0c36` | 260 defined and 0 undefined `ksu_*` symbols |
| KernelSU source pin in C16 evidence | `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a` | Explicitly recorded |
| Device runtime / manager communication | Not tested | No conclusion |

No evidence reviewed here proves that the two runs used byte-identical kernel source trees, generated configurations, toolchains, or final `vmlinux` files. The C16 ELF hash belongs only to the run-47666649017 evidence record. Do not copy that hash onto Build #346.

The repository tree does not expose the complete imported KernelSU source tree as ordinary tracked source files at the audited paths. Therefore this pass verifies the pinned source identity recorded by the build evidence and the linked-ELF result, but does not independently reconstruct or line-review the complete upstream source checkout.

## What this audit establishes

- A specific KernelSU Next source commit and UAPI/manager target are recorded.
- The effective KSU config enables KSU and manual hooks in the audited run.
- Kbuild compatibility parsing is recorded as passing.
- The separately audited AArch64 linked ELF contains 260 defined `ksu_*` symbols and no undefined `ksu_*` symbols.
- Seven selected manual-hook symbols are visible in that ELF.
- Provenance is kept separate from C15 Build #346 rather than merging distinct runs.

## What this audit does not establish

- That the C16 audited ELF is the exact `vmlinux` inside Build #346's artifact.
- KernelSU initialization or manager communication on the tablet.
- Runtime root grants, SELinux behavior, hook correctness, or module loading.
- Kernel bootability, Samsung bootloader acceptance, AVB acceptance, or recovery safety.
- Resolution of the C11/C12 AVB blockers, C13 config caveats, or C15 stock vendor-module mismatch.

## Updated decision

| Gate | Result |
|---|---|
| KernelSU source pin / manager UAPI provenance | PASS in run 47666649017 |
| KSU effective config recorded | PASS in run 47666649017 |
| Kbuild compatibility parse | PASS in run 47666649017 |
| Linked ELF architecture and KSU symbol presence | PASS in run 47666649017 |
| Undefined `ksu_*` symbols | 0 in run 47666649017 |
| Exact linkage provenance to Build #346 artifact | NOT ESTABLISHED |
| Device KernelSU runtime | NOT TESTED |
| AVB / boot acceptance | BLOCKED / UNKNOWN |
| Overall project release readiness | HOLD |

**Final status: KERNELSU NEXT STATIC INTEGRATION IS WELL-SUPPORTED BY A SEPARATE LINKED-ELF EVIDENCE RUN; ITS IDENTITY WITH BUILD #346 IS NOT PROVEN. NO DEVICE-RUNTIME OR BOOT-ACCEPTANCE CLAIM. KEEP THE PROJECT HOLD AND THE ARTIFACTS COMPILE-ONLY.**
