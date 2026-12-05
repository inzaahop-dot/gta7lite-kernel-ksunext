# T225 BEYE4 KernelSU Next — build 181

- Workflow run: [#181](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46491215252)
- Branch: `work/t225-beye4-ksu-compile-test`
- Commit: `9f05321881b816ab86ed6e70233108b46cd3d6d4`
- Result: **success**
- Completed: 2026-11-30 19:19 UTC
- Job: `compile-ksu-kernel`

## Completed checks

All 21 primary steps completed successfully, including:
- Samsung OSRC source archive download and verification
- Himax Kconfig repair and ARM64 runtime read-only protection checks
- MediaTek clock-table lifetime audit/fix
- PMIC variant and linker-layout input recording
- KernelSU Next source pinning and Stable Manager UAPI 5 alignment
- Stock vs KernelSU module ABI configuration comparison
- Stock vs KernelSU `module_layout` symbol-type comparison
- Full LTE BEYE4 KernelSU Next kernel compilation
- Compile-only evidence and kernel output artifact upload

## Artifact

- Name: `t225-beye4-kernelsu-compile-only`
- Artifact ID: `15411379494`
- Size: 16,892,100 bytes
- SHA-256: `ba76cf7bc6d3ecca9476ede36c492512c3ead26bd2fa0eeb975d689828bb9297`
- Created: 2026-11-30 19:19 UTC
- GitHub Actions expiry: 2026-12-14 19:19 UTC

## Scope and limitations

This is a successful **compile-only** build and CI audit. It is not evidence of runtime operation or stability on physical hardware. No device installation or flashing was performed. The Actions artifact is temporary; this report is durable source-control documentation, not a permanent copy of the binary.
