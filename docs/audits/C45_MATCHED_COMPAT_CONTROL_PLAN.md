# C45 — Matched compatibility-only control build

**Target:** Samsung SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / ARM64 / Linux 4.19.191  
**Purpose:** Correct the source-scope mismatch in the older stock-config control comparison.  
**Status:** First run failed before compilation because the pinned Clang archive failed SHA-256 validation; a retry on the existing cache-owning work branch has passed toolchain validation and is currently compiling.

## 1. Problem corrected

The older stock-config control was built before KernelSU's parse-time compatibility backports were materialized. The KernelSU build therefore included both:
- the KernelSU built-in driver and manual hooks; and
- compatibility edits to shared kernel files.

The old size delta could not isolate the incremental KernelSU driver/hook contribution.

## 2. New matched control

Added `scripts/build-ksu-compat-control.sh` and a dedicated workflow step. It runs after the KernelSU build, using the same workflow-prepared source tree after compatibility backports have been materialized.

The new control:
- starts from the saved KernelSU configuration;
- disables the six KSU-specific config options only;
- runs `olddefconfig` and verifies there is no non-KSU config drift;
- builds a separate `out-compat-control` tree with the same pinned Clang/LLD toolchain and kernel release;
- keeps all compatibility backports in source while leaving KernelSU disabled;
- records ELF section headers and program headers;
- records paired sizes for `fs/namespace.o`, `kernel/seccomp.o`, `security/selinux/hooks.o`, `security/selinux/selinuxfs.o`, and `security/selinux/xfrm.o`;
- records both control and KernelSU Image sizes and hashes.

This is compile-only evidence. It does not install or boot any image.

## 3. Workflow integration

Workflow: `.github/workflows/t225-beye4-kernelsu-compile-test.yml`  
Initial run #372: [failed before compilation](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49339761349). The Clang archive download completed but did not match the pinned SHA-256, so all compile and matched-control steps were skipped.

Retry run #373: [GitHub Actions run](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49344134777), branch `work/t225-beye4-lld-validation`, commit `764988d7cfcc7a2c25ae36d0c192908346ce384b`. The Clang validation step passed. The run is currently in the stock-config ABI control build stage; no matched-control PASS result is claimed yet.

## 4. Expected evidence

- `compat-control-config-diff.txt`
- `compat-control-manifest.txt`
- `compat-control-build.log`
- `matched-core-object-size-comparison.txt`
- `matched-image-size-comparison.txt`
- `vmlinux-compat-control-program-headers.txt`
- `vmlinux-compat-control-section-headers.txt`

The text evidence is uploaded as a workflow artifact and permanently archived under `docs/build-reports/run-<id>/`.

## 5. Acceptance criteria

C45 may pass only if:
1. the compatibility-only control compiles successfully;
2. its config differs from the KSU build only in the six KSU options;
3. all paired core objects exist in both output trees;
4. the program-header comparison is complete and accurately records any `PT_LOAD` permission differences.

A successful compile does not prove runtime memory permissions, Manager handshake, boot stability, peripheral operation, or firmware acceptance.

**Overall project status remains HOLD / NO-GO for installation.** No flashing, boot-image installation, partition modification, or verification bypass is part of this work.
