# SM-T225 BEYE4 KernelSU Next — Build #333 detailed static audit

Date: 2026-12-06  
Branch: `work/t225-beye4-lld-validation`  
Commit under test: `92fc2e161c33e5fcaf9b5c750caf4f32b9d80dc0`  
GitHub Actions: [Run #333](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47639084018)

## Disposition

**PASS — compile-only CI and offline/static checks. NOT DEVICE-TESTED. NOT INSTALLATION-READY.**

The workflow completed successfully. The artifact was downloaded from GitHub Actions and its SHA-256 was checked against the artifact metadata.

## Artifact identity

- Name: `t225-beye4-kernelsu-compile-only`
- Artifact ID: `15983764441`
- Size: `46,948,288` bytes
- SHA-256: `7060e521aef586fb7f300fc383c39c67f760f9f160419a5e63bb611d55c95151`
- ZIP entries: 206
- ZIP integrity: PASS
- Retention expiry: 2027-03-06
- Contains no `boot.img`, `vendor_boot`, flashable installer, or recovery package.

## Final linked KernelSU ELF audit

- `source/out/vmlinux` exists and was inspected with the pinned LLVM binutils.
- Defined `ksu_*` symbols: 260.
- Undefined `ksu_*` symbols: 0.
- Seven selected manual-hook symbols are visible in the final linked ELF:
  - `ksu_handle_sys_reboot`
  - `ksu_handle_execveat`
  - `ksu_handle_faccessat`
  - `ksu_handle_sys_read`
  - `ksu_handle_stat`
  - `ksu_handle_newfstat_ret`
  - `ksu_handle_input_handle_event`
- ELF identity: ELF64, little-endian, EXEC, AArch64.
- `vmlinux` SHA-256: `7b177f60a06b86b10a144b90ce8b21febd5af8f6958796c006c9baa7897d18ae`.

**Interpretation:** this establishes that KernelSU-related code and the selected hook symbols are present in the final linked kernel ELF and that no unresolved `ksu_*` references were found. It does not establish that KernelSU initializes, exposes a working manager interface, or functions correctly at runtime.

## Independent stock-config ABI control in this run

Build #333 performed a separate stock-config control build with KernelSU disabled.

- `CONFIG_KSU` is not set.
- `CONFIG_KSU_MANUAL_HOOK` is not enabled.
- `CONFIG_MODULES=y`.
- `CONFIG_MODVERSIONS=y`.
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`.
- Stock-control `Module.symvers` rows: 12,601.
- Unique exported symbol names: 12,601.
- `module_layout` rows: 1.
- Stock-control `Module.symvers` SHA-256: `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`.

Stock-control vs KernelSU ABI comparison:

| Check | Result |
|---|---:|
| Stock exports | 12,601 |
| KernelSU exports | 12,601 |
| Stock exports missing from KSU | 0 |
| Shared symbol CRC mismatches | 0 |
| Conflicting duplicate names | 0 |
| KSU-only exports | 0 |
| `module_layout` type comparison | byte-identical |

The stock and KernelSU `module_layout` symtypes files are byte-identical (114,408 bytes each; SHA-256 `2d80e892f1eca3004667feb3306b93565ea1bf9dc96bbc624f3e1b59710f1e30`).

**Control limitation:** the build uses the pinned Samsung OSRC archives plus workflow-prepared source changes (Kconfig namespace normalization and the MediaTek clock-table lifetime adjustment). It is not a pristine, unmodified Samsung source rebuild and does not prove equivalence to Samsung's original binary.

## Configuration parity

The normalized stock-control config and KernelSU config differ in exactly six KernelSU-related options:

- `CONFIG_KSU`: n → y
- `CONFIG_KSU_ALLOWLIST_WORKAROUND`: absent → n
- `CONFIG_KSU_DEBUG`: absent → n
- `CONFIG_KSU_DISABLE_MANAGER`: absent → n
- `CONFIG_KSU_DISABLE_POLICY`: absent → n
- `CONFIG_KSU_MANUAL_HOOK`: absent → y

Unexpected non-KSU changes in this comparison: 0.

A separate comparison against the tablet's captured `/proc/config.gz` reports one additional difference, `CONFIG_TOOLS_SUPPORT_RELR` (stock y, CI config absent). This is a distinct comparison baseline and must not be conflated with the six-option normalized stock-control parity report.

## Device-tree / DTBO structural review

The archived target blob decompiles successfully and is identified as a Samsung DTBO overlay, not a standalone base DTB.

- Root compatible: `Samsung,Tab-A7-Lite EUR OPEN 00` and `Mediatek,MT8768T`.
- Hardware revision range: `0x00–0x20`.
- Root overlay fragments: 61, all identifiers unique.
- Every one of the 61 root fragment target placeholders has a corresponding `__fixups__` target path.
- No target-fixup path refers to a fragment absent from the root fragment inventory.
- `__symbols__` contains 61 named overlay symbols.
- Nested local-fixup fragment records: 9 (fragments 1, 6, 9, 10, 12, 14, 16, 18, 56).

This is a stronger structural consistency check than merely counting fragments. However, the DTBO has not been applied to the exact stock base DTB from the user's device; target phandle resolution against that exact base tree and runtime overlay application remain unverified. A successful decompile and internally consistent fixup map are not a physical-device compatibility test.

## Kernel image and modules

- Kernel release exactly matches `4.19.191-28847731-abT225XXSBEYE4`.
- `Image.gz` SHA-256: `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9`.
- Decompressed ARM64 Image size: 32,649,232 bytes.
- Gzip integrity and ARM64 Image magic: PASS.
- Nine ARM64 ELF modules were archived; their vermagic matches the target release and MODPOST succeeded.
- Runtime module loading is not established.

## Toolchain cache observations

- AOSP Clang r383902 archive: **cache hit**; no Clang archive download was required.
- Samsung OSRC source archive cache: **cache hit**.
- ccache object cache: no cache was found for this run's key or restore prefix. The workflow did not restore a prior ccache archive in this run.

## Remaining evidence gaps

1. KernelSU runtime initialization and communication with Manager 3.4.2.
2. DTBO application against the exact stock base DTB and exact tablet hardware revision.
3. Physical boot and peripheral operation on the exact SM-T225 / BEYE4 device.
4. Runtime module loading.
5. A device-appropriate, independently verified recovery path.
6. Authentication of Samsung source provenance beyond pinned archive bytes and public archive metadata.
7. Full bit-for-bit reproducibility across independent clean builds.

## Final conclusion

Build #333 closes the final-linked KernelSU symbol audit and adds a dedicated stock-config ABI control to the CI evidence. The static ABI comparison passed, and the DTBO's fragment/fixup structure is internally consistent.

**Compile/static-audit stage: PASS.**  
**Runtime/device validation: NOT TESTED.**  
**Installation readiness: NOT ESTABLISHED.**

This artifact is compile-only evidence and must not be treated as a flashable package.
