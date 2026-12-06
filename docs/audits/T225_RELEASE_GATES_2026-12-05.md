# SM-T225 KernelSU Next — release gates (updated 2026-12-06)

## Current disposition

**HOLD — DO NOT FLASH.**

Build #350 is the latest independently audited successful compile-only run within the reviewed #310/#350 evidence set; the complete historical Actions run list was not enumerated. It supersedes Build #310 within that reviewed set, but does not clear AVB, Samsung bootloader acceptance, recovery, runtime, or installable-release gates. The detailed artifact verification and its evidence boundary are recorded in [C73](C73-BUILD350-LATEST-COMPILE-BASELINE.md); the module inventory/config provenance are in [C75](C75-BUILD350-MODULE-SET-BOUNDARY.md) and [C76](C76-BUILD350-MODULE-CONFIG-PROVENANCE.md). Module hardware relevance and exact DTB/OF-alias cross-checks are recorded in [C77](C77-BUILD350-MODULE-HARDWARE-RELEVANCE.md), [C78](C78-TARGET-DTB-MODULE-BINDING-EVIDENCE-GAP.md), and [C79](C79-BUILD350-DTB-MODULE-ALIAS-CROSSCHECK.md); duplicate-export provenance is in [C80](C80-BUILD350-DUPLICATE-EXPORT-PROVENANCE.md). AVB/recovery evidence is synthesized in [C72](C72-AVB-RECOVERY-RELEASE-GATE-SYNTHESIS.md), and PR/documentation integrity checks are in [C74](C74-PR-DOCUMENTATION-INTEGRITY.md). Configuration parity and module provenance are further qualified in [C81](C81-BUILD350-CONFIG-EVIDENCE-RECONCILIATION.md), [C82](C82-RELR-CONFIG-NORMALIZATION-RESOLUTION.md), [C83](C83-BUILD350-STOCK-CONFIG-MODULE-PROVENANCE.md), [C85](C85-RELR-KBUILD-TOOL-RESOLUTION.md), [C87](C87-RELR-KCONFIG-EVALUATION-CONTROLLED-COMPARISON.md), and [C88](C88-ISOLATED-RELR-CONFIG-COMPARISON-SCRIPT.md). C87 confirms that `TOOLS_SUPPORT_RELR` is computed by Kconfig from the resolved CC/LD/NM/OBJCOPY tuple during `olddefconfig`. The controlled test must hold CC and LD fixed and change only NM/OBJCOPY, matching the existing diagnostic. C90 records a successful Bash syntax check, and C91 records a successful mock-only functional test that found and fixed an Arm A evidence-filename mismatch. The mock harness does not run Samsung Kbuild; the real controlled two-arm execution has not yet run.

## Gate matrix

| Gate | Status | Evidence / remaining work |
|---|---|---|
| Exact target identity | PASS | SM-T225 / gta7lite LTE, Android 14, firmware T225XXSBEYE4, MT6765, Linux 4.19.191. |
| Samsung source inputs | PASS | Pinned Samsung OSRC base and T225 BEYE4 delta are downloaded and hash-checked by the build workflow. |
| CSC archive integrity | PASS | Original Download.7z SHA-256 and extracted CSC SHA-256 verified; actual appended CSC TAR.MD5 digest matches the 212,060,160-byte TAR payload. |
| PIT extraction and structure | PASS | Exactly one regular GTA7LITE_EUR_OPEN.pit found in CSC; 7,932 bytes, 56 entries, SHA-256 recorded in the [PIT geometry audit](T225_REAL_PIT_GEOMETRY_2026-12-03.md). |
| Partition geometry | PASS WITH SCOPE LIMIT | Device-specific 512-byte sector interpretation cross-checked against stock image lengths and contiguous ordinary partition boundaries. Does not prove AVB or bootloader policy. |
| Kernel compilation | PASS — BUILD #350 | [Run #350](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47676527213) completed successfully on 2026-12-06; ARM64 Image.gz gzip/header checks passed and final kernel release exactly matches stock BEYE4. |
| Kernel module ABI | PASS — BUILD #350 | 12,601 exported symbols; zero missing symbols, zero CRC mismatches, zero conflicting duplicate names in the stock-vs-KSU comparison. Stock and KSU module_layout symbol types are byte-identical. |
| Kernel config parity | PARTIAL — BUILD #350 | The generated stock-control and KernelSU configs differ by six KSU-related options, but C82 proves both were normalized after the default GNU nm/objcopy RELR capability probe failed. The checked-in stock config has `CONFIG_TOOLS_SUPPORT_RELR=y`; the generated configs omit it. C90 confirms Bash syntax validation; C91 confirms mock-only helper control flow and fixes the Arm A evidence-filename mismatch. The real two-arm `olddefconfig` test is still pending. Full stock-to-build config parity is not established. See C81-C83 and C85-C91. |
| Module static preflight | PASS — BUILD #350 | Nine ARM64 modules; all ELF machine types and vermagic strings match the exact target kernel release. Runtime module loading is not claimed. |
| Stock module config provenance | PASS — BUILD #350 | C83 confirms all nine module outputs map to options already set to `m` in the checked-in stock config. This explains compile-time presence, but does not establish vendor package membership, active DT binding, or runtime load safety. |
| Duplicate module exports | WARNING — REVIEW REQUIRED | C80 confirms three symbols are exported by both `vmlinux` and MT6359-named modules, with matching CRC values. Matching CRCs do not prove identical implementation or safe module loading. |
| Module packaging boundary | NOT APPROVED | C75 finds only one overlap (`trace_mmstat.ko`) between the nine Build #350 outputs and the audited ten-module stock vendor set. C79 identifies the target MMC path as MediaTek MSDC with a built-in `msdc` driver; the generic SDHCI outputs are not shown as target bindings. The generated `8250_of` aliases do not match the target UART compatibles; MT6359 modules do not match the target MT6357 gauge/ACCDET compatibles. No compile output is approved as a replacement module bundle. See C77-C79. |
| DTB / DTBO static checks | PASS — BUILD #350 | Target DTB archived; DTBO decompiles with expected Samsung/MT8768T compatibles, 61 root fragments and 9 nested local-fixup records. Source-built MT6765 base DTB plus LTE overlay structurally applies with 45/45 external fixups resolved. C79 additionally parses the combined DTB compatible properties for static MMC/UART/PMIC alias comparison. This is not a live-device tree or runtime probe test. |
| Embedded kernel headers | PASS — BUILD #350 | CONFIG_IKHEADERS archive exists; 8,798 entries; normalized timestamps and ownership; deterministic archive audit passed. |
| Modified boot AVB digest | BLOCKED | No candidate boot.img was assembled in Build #350. Existing evidence states the modified boot payload does not match the stock signed AVB boot descriptor. No Samsung signing key or verified device-compatible custom-key acceptance path is established. |
| Samsung bootloader acceptance | UNKNOWN / BLOCKED | An unlocked bootloader is not proof that this modified image will be accepted by this exact Samsung firmware and boot chain. |
| Runtime boot and stability | NOT TESTED | No KernelSU candidate has been booted on the tablet. No runtime, suspend/resume, LTE, Wi-Fi, camera, audio, charging, touch, thermal or stability validation exists. |
| Recovery path | NOT VALIDATED | No tested recovery/rollback procedure for this exact modified candidate is established. Stock recovery image size and PIT geometry do not prove a candidate-specific recovery path. |
| Installable package | NOT APPROVED | Build #350 is compile-only: it contains Image.gz, DTB, modules and evidence, but no rebuilt boot.img, Samsung-authenticated image or flashable installer. No signed, flashable release is authorized by the current evidence. |

## Latest compile-only artifact — Build #350

- Workflow run: [#350](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47676527213)
- Head commit: `733a3a6008bb43b3297a422a54f5b2abf3a02de9`
- Artifact ID: `16000666249`
- Artifact: `t225-beye4-kernelsu-compile-only`
- Artifact size: 47,125,065 bytes
- Artifact ZIP SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`
- `Image.gz` SHA-256: `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9`
- `Image.gz` size: 15,869,532 bytes; decompressed ARM64 Image: 32,649,232 bytes
- DTB SHA-256: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`
- `Module.symvers` SHA-256: `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`
- Three duplicate-export warnings remain: `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`; they are recorded for review and are not claimed to be runtime-safe merely because compilation succeeded.

See [C73 — Build #350 latest compile baseline verification](C73-BUILD350-LATEST-COMPILE-BASELINE.md) for the full artifact and workflow cross-check.

## Previous compile-only artifact — Build #310

Build #310 remains a successful earlier baseline, but is superseded by Build #350 as the latest compile run.

- Workflow run: [#310](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47496650669)
- Head commit: `0a2bc65e53df74878ee32d4c39d980e559c35897`
- Artifact ZIP SHA-256: `e0b23821e27ba1d1bf4ab84953372a2a6a112b8622e8f8afc198d81cfa258998`
- Earlier module-set boundary: [T225_BUILD310_MODULE_SET_AUDIT_2026-12-05.md](T225_BUILD310_MODULE_SET_AUDIT_2026-12-05.md)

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
