# SM-T225 KernelSU Next — release gates (2026-12-05)

## Current disposition

**HOLD — DO NOT FLASH.**

This repository has a successful compile-only candidate and verified firmware-layout evidence. It does not yet have a boot-tested, Samsung-authenticated, or approved installable kernel package.

## Gate matrix

| Gate | Status | Evidence / remaining work |
|---|---|---|
| Exact target identity | PASS | SM-T225 / gta7lite LTE, Android 14, firmware T225XXSBEYE4, MT6765, Linux 4.19.191. |
| Samsung source inputs | PASS | Pinned Samsung OSRC base and T225 BEYE4 delta are downloaded and hash-checked by the build workflow. |
| CSC archive integrity | PASS | Original Download.7z SHA-256 and extracted CSC SHA-256 verified; actual appended CSC TAR.MD5 digest matches the 212,060,160-byte TAR payload. |
| PIT extraction and structure | PASS | Exactly one regular GTA7LITE_EUR_OPEN.pit found in CSC; 7,932 bytes, 56 entries, SHA-256 recorded in the [PIT geometry audit](T225_REAL_PIT_GEOMETRY_2026-12-03.md). |
| Partition geometry | PASS WITH SCOPE LIMIT | Device-specific 512-byte sector interpretation cross-checked against stock image lengths and contiguous ordinary partition boundaries. Does not prove AVB or bootloader policy. |
| Kernel compilation | PASS — BUILD #309 | Compile-only run #309 succeeded; static post-build evidence is recorded in the build audit. Follow-up run #310 is revalidating the post-parser-integration work-branch head. |
| Kernel module ABI | PASS — BUILD #309 | Stock-control and KSU Module.symvers parity and module_layout type checks passed in the #309 audit. Must be rechecked on the result of run #310. |
| DTBO static structure | PASS — BUILD #309 | Overlay structure and fixup checks passed; no device-side overlay application was tested. |
| Modified boot AVB digest | BLOCKED | Candidate modified boot payload does not match the stock signed AVB boot descriptor. No Samsung signing key or verified custom-key enrollment path is established. |
| Samsung bootloader acceptance | UNKNOWN / BLOCKED | An unlocked bootloader is not proof that this modified image will be accepted by this exact Samsung firmware and boot chain. |
| Runtime boot and stability | NOT TESTED | No KernelSU candidate has been booted on the tablet. No runtime, suspend/resume, LTE, Wi-Fi, camera, audio, or recovery validation exists. |
| Recovery path | NOT VALIDATED | No tested recovery procedure for this exact modified image is established. |
| Installable package | NOT APPROVED | No signed, flashable release is authorized by the current evidence. |

## Verified archive values

- `Download.7z` SHA-256: `e7faa0898e3c7612a2fc4c9323d5cd56d81f39b80927cd3d2440a93c29f87399`
- CSC TAR.MD5 member SHA-256: `e3e34a64f0865c4b6227bdb216b64a09a49b4f652591f04a00b5b8f23e40fb93`
- CSC footer MD5 (expected = computed): `293c4d9fb6e2c0bd7679bef4e92038a8`
- CSC TAR payload length used for MD5: `212060160` bytes
- PIT SHA-256: `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`

## Exit criteria

Do not change the disposition until all of the following are supported by reproducible evidence:

1. The exact candidate boot chain is understood, including the relationship among boot, DTBO, vbmeta, vbmeta_system, and vbmeta_vendor.
2. A legitimate, device-compatible verification/signing path is established; stock AVB digest mismatch is not treated as harmless.
3. The exact candidate image is validated against the actual SM-T225 bootloader policy without disabling or bypassing verification.
4. A recovery route is independently validated before any device-side test.
5. Runtime tests pass on the exact SM-T225 / T225XXSBEYE4 target.
6. A release artifact is reproducible, integrity-checked, and clearly separated from compile-only CI artifacts.

## Scope

All checks recorded here are repository, archive, or CI analysis. No device partition was read or written during these checks. No flashing operation was performed.
