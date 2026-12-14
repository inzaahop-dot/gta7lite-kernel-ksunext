# C22 — Build #350 Artifact Reconciliation

Date: 2026-12-06

## Scope

Reconcile GitHub Actions run #350 (run ID `47676527213`) with prior compile-only runs #346 and #349. This is a static artifact and CI-evidence audit only. It does not establish tablet bootability, runtime KernelSU operation, Samsung bootloader acceptance, or safe deployment.

## Run and artifact provenance

- Workflow: `T225 BEYE4 KernelSU Next compile-only test`
- Branch: `work/t225-beye4-lld-validation`
- Commit: `733a3a6008bb43b3297a422a54f5b2abf3a02de9`
- Run conclusion: `success`
- All 36 main workflow steps completed successfully.
- Artifact ID: `16000666249`
- Artifact name: `t225-beye4-kernelsu-compile-only`
- Artifact size: `47,125,065` bytes
- Artifact SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`

The downloaded ZIP was independently hashed and matched the GitHub artifact digest.

## Reconciled kernel outputs

The Build #350 evidence reports:

| Output | SHA-256 |
|---|---|
| KernelSU `Image.gz` | `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9` |
| Target LTE DTB | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |
| KernelSU `Module.symvers` | `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b` |

These three hashes match the corresponding recorded outputs from Build #346 and Run #349. This establishes output-level reproducibility for these files across the three runs, not byte-identical ZIP archives. Build #350 does not archive the complete `vmlinux` binary, so no full-vmlinux hash comparison is claimed for #350.

The Image.gz checks passed: gzip integrity, ARM64 image magic, and release string `4.19.191-28847731-abT225XXSBEYE4`. The decompressed KernelSU image is 32,649,232 bytes; the stock-config control image is 32,452,624 bytes. The compressed delta is +59,026 bytes and decompressed delta +196,608 bytes.

## Configuration and ABI findings

- Stock-config control build completed successfully with KernelSU disabled.
- KernelSU build completed successfully.
- Config parity reports six KSU-related differences and zero unexpected non-KSU changes between the control and KSU build configs.
- Stock and KernelSU `Module.symvers` each contain 12,601 exports.
- No stock exports are missing from the KSU build.
- No shared CRC mismatches, conflicting duplicate names, or KSU-only exports were reported.
- The module preflight reports nine AArch64 modules with the expected release vermagic. This is a static ELF/MODPOST result, not a module-loading test.

The stock control is explicitly based on a workflow-prepared source tree. It includes Kconfig namespace normalization and a MediaTek clock-table lifetime adjustment; it is not a pristine, byte-for-byte Samsung source rebuild.

## Remaining module and PMIC caveats

The artifact contains nine generated `.ko` files. The prior stock-vendor inventory comparison found that only `trace_mmstat.ko` overlaps the stock vendor module set; the other generated modules are not evidence of stock replacement compatibility. The artifact has no generated `modules.load` or `modules.dep` manifest. Do not treat these modules as a deployable vendor module set.

The PMIC configuration still selects both MT6357 and MT6359 variants:
- `CONFIG_BATTERY_MT6357=y`
- `CONFIG_BATTERY_MT6359=m`
- `CONFIG_SND_SOC_MT6357_ACCDET=y`
- `CONFIG_SND_SOC_MT6359_ACCDET=m`
- `CONFIG_MTK_SND_SOC_CODEC="mt6357"`

The target DT evidence identifies MT6357. The MT6359 modules also duplicate three exported names already present in `vmlinux`. Matching CRC values do not establish that duplicate module exports are safe; the separate Samsung loader audit found duplicate export names are rejected. Keep the MT6359 modules out of any deployment or module-load plan. The configuration/source dependency discrepancy remains an open audit item.

## DTBO and embedded headers

- The LTE overlay structural audit passed: 45/45 external fixups resolved against the source-built MT6765 base DTB and `fdtoverlay` applied successfully.
- This remains a source-tree structural check, not an exact-stock-FDT or runtime overlay test.
- The embedded `CONFIG_IKHEADERS` archive contains 8,798 entries with normalized timestamps and ownership metadata. This is reproducibility evidence only.

## RELR interpretation

The artifact retains the RELR tool-capability diagnostic. C94/C95 subsequently completed the isolated two-arm olddefconfig test: the GNU cross `nm`/`objcopy` pair fails the capability probe, while pinned LLVM `nm`/`objcopy` passes; exactly one normalized config option changes, `CONFIG_TOOLS_SUPPORT_RELR`. The C94 run [47701423085](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47701423085) and C95 run [47702859757, attempt 2](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47702859757) passed. This closes the cause of the marker discrepancy. Neither compared target config contains `CONFIG_RELR` or `CONFIG_ARCH_HAS_RELR`, so the evidence does not show RELR packing enabled. No production toolchain change or forced config value is justified.

## Gate conclusion

**CI compile-only gate: PASS. Device readiness: HOLD.**

Build #350 adds a third successful compile-only run and reproduces the recorded Image.gz, target DTB, and Module.symvers hashes from #346/#349. It does not resolve:
1. Samsung AVB/trust acceptance for a modified boot image;
2. exact target-device boot/runtime validation;
3. MT6359 duplicate-export and PMIC selection concerns;
4. stock vendor module compatibility and loading manifest;
5. RELR Kconfig A/B semantics.

No flashing, partition writes, boot-image packaging, AVB bypass, or runtime claims are in scope.
