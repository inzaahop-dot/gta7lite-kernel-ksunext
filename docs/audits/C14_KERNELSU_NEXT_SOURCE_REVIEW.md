# C14 — KernelSU Next source review (preliminary, static)

Date: 2026-12-14
Target: Samsung SM-T225 / gta7lite / T225XXSBEYE4 / MT6765 / Linux 4.19.191 / ARM64.
Base: C13.1 commit `07f0c590c9849894f8c7120ea8ceb2217bfe492f`.
Branch: `audit/c14-kernelsu-next-source-review`.

## 1. Scope and evidence standard

This is a documentation-only review. It does not modify kernel sources, configuration, CI workflows, images, partitions, or device state. No kernel build, flash, boot test, module load, or recovery test is performed.

This report distinguishes:
- **Recorded** — stated in earlier committed audit reports; not independently re-executed in C14.
- **Observed in C14** — directly fetched from the repository during this review.
- **Unknown / not verified** — source or raw evidence was not available for independent inspection.

## 2. Existing recorded integration

The C10 kernel build report records:
- KernelSU Next source pin: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.
- Manager target: Stable 3.4.2, build 33355, UAPI 5.
- Pinned source reportedly declares UAPI 6.
- Existing compatibility adaptation reportedly sets UAPI 5, adds `EVENT_SERVICES` dispatch, disables UAPI-6 preinit by default, and retains the Linux 4.19 legacy `put_seccomp_filter()` path without injecting a `filter_count` member into `struct seccomp`.
- Toolchain recorded as AOSP Clang r383902, Gitiles commit `0e9e7035bf8ad42437c6156c5950eab13655b26c`.
- Config comparison reportedly found exactly six KSU-related differences and zero unexpected non-KSU differences.
- Recorded build quality issues: three duplicate-export warnings and one RWE LOAD segment.

These are inherited C10 claims, not C14 source-level re-verification. The exact patch files, complete pinned source checkout, and raw compiler/linker logs were not established by the C14 inspection.

## 3. Compatibility assessment

| Area | C14 status | Reason |
|---|---|---|
| KernelSU Next pinned revision | RECORDED / NOT RE-VERIFIED | Commit is named in C10 report; source checkout was not independently inspected here. |
| UAPI 6 to UAPI 5 adaptation | PARTIAL / NOT RE-VERIFIED | Adaptation is described in C10; patch and all call sites not independently inspected. |
| `EVENT_SERVICES` dispatch | PARTIAL / NOT RE-VERIFIED | Recorded as added; dispatch completeness and ABI semantics not verified. |
| UAPI-6 preinit disabled | PARTIAL / NOT RE-VERIFIED | Recorded behavior; exact config and runtime path not rechecked. |
| Linux 4.19 seccomp compatibility | PARTIAL / NOT RE-VERIFIED | Legacy path is recorded; exact source diff and target struct layout not independently checked. |
| Kernel config parity | PASS (RECORDED ONLY) | C10 reports six KSU-only differences; no fresh diff in C14. |
| Duplicate exports | WARNING (RECORDED) | Three warnings were recorded; provider resolution and runtime effects remain untested. |
| RWE LOAD segment | WARNING (RECORDED) | One RWE LOAD segment was recorded; origin, necessity, and hardening impact not resolved. |
| Build reproducibility | PASS (RECORDED ONLY) | Prior reports cite identical CI outputs; C14 did not rerun CI. |
| Runtime compatibility | NOT TESTED | No target boot, KernelSU manager operation, or module-load test. |

## 4. Required source-level checks before closing C14

1. Retrieve the exact KernelSU Next commit and verify its repository identity, commit metadata, and relevant UAPI declarations.
2. Locate every project patch touching UAPI version, ioctl/dispatch definitions, preinit, and seccomp; record patch hashes and exact source paths.
3. Compare the patched tree against the pinned upstream tree, not merely the report prose.
4. Verify the manager UAPI 5 expectation against the exact manager release source or documented release metadata.
5. Inspect the Linux 4.19 target definitions and the patched seccomp call path for field/API compatibility; do not infer safety from successful compilation alone.
6. Reconcile all duplicate symbol exports against their providers and module dependency graph.
7. Inspect the RWE LOAD segment's program-header provenance and linker inputs; record whether it is inherited from the vendor baseline or introduced by the build.
8. Preserve raw command output, tool versions, source commit IDs, and hashes for every new result.

## 5. Gate decision

**C14 status: PARTIAL — source-level verification remains open.**

No new kernel incompatibility has been established by this preliminary pass. Equally, no new proof of runtime compatibility has been produced.

Project overall status remains **HOLD**. Do not assign READY TO FLASH. No installation, image modification, bootloader operation, or partition write is authorized by this report.

## 6. Next action

Continue C14 by obtaining and inspecting the exact source/patch artifacts and raw build logs already associated with the recorded build. If those artifacts are unavailable, explicitly retain the relevant items as NOT RE-VERIFIED rather than reconstructing or guessing their contents.
