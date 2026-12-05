# SM-T225 KernelSU Next — release gates (2026-12-05)

## Current disposition

**HOLD — DO NOT FLASH.**

Compile-only build #310 succeeded and its artifact passed the static checks listed below. The project still has no boot-tested, Samsung-authenticated, or approved installable kernel package.

## Gate matrix

| Gate | Status | Evidence / remaining work |
|---|---|---|
| Exact target identity | PASS | SM-T225 / gta7lite LTE, Android 14, firmware T225XXSBEYE4, MT6765, Linux 4.19.191. |
| Samsung source inputs | PASS | Pinned Samsung OSRC base and T225 BEYE4 delta are downloaded and hash-checked by the build workflow. |
| CSC archive integrity | PASS | Original Download.7z SHA-256 and extracted CSC SHA-256 verified; actual appended CSC TAR.MD5 digest matches the 212,060,160-byte TAR payload. |
| PIT extraction and structure | PASS | Exactly one regular GTA7LITE_EUR_OPEN.pit found in CSC; 7,932 bytes, 56 entries, SHA-256 recorded in the [PIT geometry audit](T225_REAL_PIT_GEOMETRY_2026-12-03.md). |
| Partition geometry | PASS WITH SCOPE LIMIT | Device-specific 512-byte sector interpretation cross-checked against stock image lengths and contiguous ordinary partition boundaries. Does not prove AVB or bootloader policy. |
| Kernel compilation | PASS — BUILD #310 | [Run #310](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47496650669) completed successfully. ARM64 Image.gz gzip/header checks passed; kernel release exactly matches stock BEYE4. |
| Kernel module ABI | PASS — BUILD #310 | 12,601 exported symbols; zero missing symbols, zero CRC mismatches, zero conflicting duplicate names. Stock and KSU Module.symvers are byte-identical; module_layout symbol types are byte-identical. |
| Kernel config parity | PASS — BUILD #310 | Exactly six KSU-related config differences; zero unexpected non-KSU changes. |
| Module static preflight | PASS — BUILD #310 | Nine ARM64 modules; all ELF machine types and vermagic strings match the exact target kernel release. Runtime module loading is not claimed. |
| Module packaging boundary | NOT APPROVED | Only `trace_mmstat.ko` overlaps the audited ten-module stock vendor set; the other eight Build #310 outputs are not stock vendor modules. Do not treat the nine build outputs as an installable module bundle; see the [module-set audit](T225_BUILD310_MODULE_SET_AUDIT_2026-12-05.md). |
| DTB / DTBO static checks | PASS — BUILD #310 | Compiled target DTB archived; DTBO overlay decompiles, has 61 root fragments, 9 nested local-fixup fragment records, expected Samsung/MT8768T compatibles, fixups and symbols. No device-side application tested. |
| Embedded kernel headers | PASS — BUILD #310 | CONFIG_IKHEADERS archive exists; 8,798 entries; normalized timestamps and ownership; deterministic archive audit passed. |
| Modified boot AVB digest | BLOCKED | Candidate modified boot payload does not match the stock signed AVB boot descriptor. No Samsung signing key or verified custom-key enrollment path is established. |
| Samsung bootloader acceptance | UNKNOWN / BLOCKED | An unlocked bootloader is not proof that this modified image will be accepted by this exact Samsung firmware and boot chain. |
| Runtime boot and stability | NOT TESTED | No KernelSU candidate has been booted on the tablet. No runtime, suspend/resume, LTE, Wi-Fi, camera, audio, or recovery validation exists. |
| Recovery path | NOT VALIDATED | No tested recovery procedure for this exact modified image is established. |
| Installable package | NOT APPROVED | Build #310 is compile-only: it contains Image.gz, DTB, modules and evidence, but no rebuilt boot.img or flashable installer. No signed, flashable release is authorized by the current evidence. |

## Build #310 artifact

The nine generated `.ko` files are compile outputs, not an approved replacement for the stock vendor module set. Their inventory and packaging boundary are documented in [the Build #310 module-set audit](T225_BUILD310_MODULE_SET_AUDIT_2026-12-05.md).

- Artifact: `t225-beye4-kernelsu-compile-only`
- Artifact ZIP SHA-256: `e0b23821e27ba1d1bf4ab84953372a2a6a112b8622e8f8afc198d81cfa258998`
- `Image.gz` SHA-256: `1a27b015ac34206832076ecb85529af8825e605c108ae51d1dafb60373adde62`
- `Image.gz` size: 15,867,451 bytes; decompressed ARM64 Image: 32,649,232 bytes
- DTB SHA-256: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`
- `Module.symvers` SHA-256: `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`
- Three duplicate-export warnings remain: `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`; the same warnings were present in the stock-control build. They did not fail compilation, but are retained as audit notes.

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
