# SM-T225 BEYE4 KernelSU Next — Build #330 provenance addendum

Date: 2026-12-06  
Branch: `work/t225-beye4-lld-validation`  
Commit: `66d4064a0b3b4198001f86a6cacb3e2a258ad332`  
GitHub Actions: [Run #330](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47629544557)

## Result

**PASS — compile-only CI and static checks. NOT DEVICE-TESTED; NOT INSTALLATION-READY.**

The workflow completed successfully. The `compile-ksu-kernel` job completed all 35 listed steps, including the previously skipped `Record Samsung OSRC archive provenance` step.

Artifact:
- Name: `t225-beye4-kernelsu-compile-only`
- Artifact ID: `15980471267`
- Size: 46,944,230 bytes
- SHA-256: `4d88e2b420bd9482f01b8d85b99034c2449d4ea0e087ccc8ec59a753b215a0cd`
- Retention expiry shown by GitHub: 2027-03-06

## Source archive integrity and metadata

The workflow verified these pinned SHA-256 values before extraction:

| Input | SHA-256 |
|---|---|
| Samsung OSRC base archive (`SM-T220_14_Opensource.zip`) | `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806` |
| T225/T225N/T227 Android 14 DTS delta | `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634` |

The workflow fetched the Archive.org metadata record:
- Identifier: `samsung-opensource-13155`
- Public date: `2025-06-16 18:44:53`
- Media type: `software`
- Base archive listing: 243,745,320 bytes; listed SHA-1 `945900195675178a9d63d084d2c49da9005bdea2`
- T225 DTS delta listing: 43,156 bytes; listed SHA-1 `8eb53fb63e09c0cd4c3ad069689074ae21a4a33e`

Expected target inputs were present after extraction:
- `arch/arm64/configs/gta7lite_defconfig`
- `arch/arm64/boot/dts/mediatek/mt8768t_gta7lite_eur_open_00.dts`
- DTS Makefile target `mt8768t_gta7lite_eur_open_00.dtb`

**Provenance limitation:** this is useful archive-integrity and repository-metadata evidence. The Archive.org record is not a cryptographic signature from Samsung and does not independently authenticate the uploader or establish a signed chain to Samsung's official OSRC portal. The archive SHA-256 pins prove that the build used the pinned byte sequences, not who originally published them.

## Build outputs and static checks

- `Image.gz` SHA-256: `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9`
- Decompressed ARM64 Image: 32,649,232 bytes
- ARM64 Image magic and gzip integrity: PASS
- Kernel release exact match: `4.19.191-28847731-abT225XXSBEYE4`
- DTB SHA-256: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`
- `Module.symvers` SHA-256: `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`
- Config parity: six KSU-related differences; zero unexpected non-KSU differences.
- Export ABI comparison: 12,601 exports on each side; zero missing stock exports; zero shared CRC mismatches; zero conflicting duplicate names; zero KSU-only exports.
- Modules: nine ARM64 ELF modules; target vermagic matches; MODPOST succeeded. Runtime module loading is not claimed.
- DTBO: decompilation passed; 61 root overlay fragments and nine nested local-fixup fragment records; Samsung board/MT8768T metadata, fixups, and symbols passed.
- Embedded kheaders: 8,798 entries; mtimes normalized to epoch 1796083200; uid/gid normalized to 0; archive size 3,491,356 bytes; SHA-256 `5271cfebc6ffa034902cd0d6bb89df35e4f5a58473eb4f1ac38022070d06bd86`.

The stock-config control versus KernelSU section-content comparison remains descriptive rather than byte-identical:
- `__modver`: 1,688 vs 3,448 bytes; 60 differing positions in the common prefix.
- `.rodata`: 9,749,252 vs 9,857,924 bytes; 8,205,140 differing positions in the common prefix.
- The stock control is workflow-prepared from the same source inputs, not a pristine Samsung binary/source equivalence proof.

## Readiness boundary

The artifact contains a kernel `Image.gz`, DTB, modules, and audit evidence. It does **not** contain `boot.img`, `vendor_boot`, or a flashable installer. No device partition was read or written in this workflow. Physical boot, KernelSU runtime initialization, module loading, peripheral behavior, Samsung bootloader acceptance, and a verified recovery path remain untested or unestablished.

**Conclusion:** Build #330 closes the missing *Archive.org metadata collection step* and confirms another successful compile/static-audit run. It does not close official-source authentication, boot-image/AVB, runtime, or installation-readiness gates.
