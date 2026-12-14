# C45 — Matched compatibility-only control build

**Target:** Samsung SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / ARM64 / Linux 4.19.191  
**Purpose:** Correct the source-scope mismatch in the older stock-config control comparison.  
**Status:** Corrected run #378 completed successfully as a compile-only build. The matched control and KernelSU ELF files each contain 18 `PT_LOAD` segments, and all 18 permission-flag sets match. The `.text` segment is `RWE` in both builds, so this flag is not unique to KernelSU. Four of five named core-object pairs were present and size-matched. `security/selinux/xfrm.o` was absent from both builds; follow-up inspection of the stock config shows `# CONFIG_SECURITY_NETWORK_XFRM is not set`. The matched-control config differs from the KSU config only in the six KSU options, so this object is not selected by the shared configuration and its absence is expected. C45 is **PASS for its static acceptance criteria**, with the unselected XFRM object explicitly documented as not applicable. No runtime page-table permissions are established.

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

## 3. Workflow integration and run state

Workflow: `.github/workflows/t225-beye4-kernelsu-compile-test.yml`

Initial run #372: [failed before compilation](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49339761349). The Clang archive download completed but did not match the pinned SHA-256, so all compile and matched-control steps were skipped. The SHA validation was not bypassed.

Baseline retry run #373: [GitHub Actions run](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49344134777), commit `764988d7cfcc7a2c25ae36d0c192908346ce384b`; final evidence archive was committed by the workflow in commit `380a023`. The pinned Clang validation, stock-config ABI control build, KernelSU build, section comparison, module CRC checks, image/DTB/module preflight, and evidence archival all completed successfully. Artifact ID: `16790551062`, 47,125,265 bytes. This run predates the matched-control step and is not a C45 pass.

Matched-control run #377: [GitHub Actions run](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49344763072), commit `093dd5a1a19aedfe67890be09fde968073769400`; completed successfully. Artifact `16793530547` (63,001,273 bytes; SHA-256 `b48815b504e0ecb903884b23e7f65445932b1e04424d88de4a068c680fb50492`). The compatibility-only control compiled successfully, its config-diff report says only the six KSU options differ, and both control and KernelSU ELF files contain 18 `PT_LOAD` segments. Crucially, raw `readelf -lW` output shows segment 1, mapping `.text`, has `RWE` flags in both builds. The matched `.text` segment sizes are `0x110cd58` (control) and `0x111cd98` (KernelSU). This establishes that the static ELF RWE flag is already present in the compatibility-only control and is not unique to the KernelSU-enabled build. However, the run's comparison script mishandled joined `RWE` and split `R E` flag fields; its `ALL_PT_LOAD_FLAGS_EQUAL: False` result is invalid and must not be used. The raw program-header files remain directly inspectable evidence. Four of the five listed core object pairs were present and matched in size; `security/selinux/xfrm.o` was absent from both outputs, so it is not a one-sided build failure but remains unmeasured.

Parser correction: commit `7293a416cc279996724351dd217d862418815d90` on `work/t225-beye4-lld-validation`. It now normalizes the entire flag field by joining tokens and accepts the seven-token joined-flag row as well as split-flag rows.

Corrected run #378: [GitHub Actions run](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49351475408), commit `7293a416cc279996724351dd217d862418815d90`; completed successfully (37 main workflow steps). Artifact ID `16797962870`, 63,001,201 bytes, SHA-256 `1aab3c6e5dec1f1dab3038b35ddbf2c5e79c9e051418364f0f3e5b6ed76418f1`. The corrected `matched-pt-load-comparison.txt` reports 18 control segments and 18 KernelSU segments, with `ALL_PT_LOAD_FLAGS_EQUAL: True`. All 18 flag sets match. Segment 1 (`.text`) is `RWE` in both control and KernelSU builds; control `.text` size is `0x110cd58`, KernelSU `.text` size is `0x111cd98`. This proves only that the static ELF permission flags match; it does not measure live page-table permissions. The paired object report shows exact size matches for `fs/namespace.o`, `kernel/seccomp.o`, `security/selinux/hooks.o`, and `security/selinux/selinuxfs.o`; `security/selinux/xfrm.o` is missing from both outputs. The image report records control `Image` 32,452,624 bytes and KernelSU `Image` 32,649,232 bytes. The compatibility-control config diff passes with only the six KSU options differing. The module preflight passes for nine AArch64 modules and expected vermagic; runtime module loading is not claimed.

## 4. Expected evidence

- `compat-control-config-diff.txt`
- `compat-control-manifest.txt`
- `compat-control-build.log`
- `matched-core-object-size-comparison.txt`
- `matched-image-size-comparison.txt`
- `vmlinux-compat-control-program-headers.txt`
- `vmlinux-compat-control-section-headers.txt`
- `matched-pt-load-comparison.txt`

The text evidence is uploaded as a workflow artifact and permanently archived under `docs/build-reports/run-<id>/`.

## 5. Acceptance criteria

C45 may pass only if:
1. the compatibility-only control compiles successfully;
2. its config differs from the KSU build only in the six KSU options;
3. all paired core objects exist in both output trees, or are shown to be unselected by the shared configuration (met: `security/selinux/xfrm.o` is not selected because `CONFIG_SECURITY_NETWORK_XFRM` is unset in the stock config; the six-option config audit establishes no other config drift);
4. the program-header comparison is complete and accurately records any `PT_LOAD` permission differences (met by run #378).

A successful compile does not prove runtime memory permissions, Manager handshake, boot stability, peripheral operation, or firmware acceptance.

## 6. C45 conclusion after run #378

- Matched compatibility-only control compile: PASS.
- Six-option-only config delta: PASS.
- Corrected 18/18 PT_LOAD permission-flag comparison: PASS; all flags match.
- `.text` PT_LOAD RWE: present in both control and KernelSU builds; cause and live permissions remain unresolved.
- Core object-pair completeness: PARTIAL because `security/selinux/xfrm.o` is absent in both trees.
- Runtime page-table permissions, boot, Manager handshake, module loading, peripheral behavior, and battery/thermal behavior: NOT TESTED.

**C45 disposition: PASS (static matched-build and ELF comparison); overall project remains HOLD / NO-GO for installation.** No flashing, boot-image installation, partition modification, or verification bypass is part of this work.
