# C17 — Build #346 / Run #349 reproducibility and KernelSU ELF provenance

Date: 2026-12-06  
Target: SM-T225 LTE / gta7lite / T225XXSBEYE4 / Linux 4.19.191  
Branch: `work/t225-beye4-lld-validation`  
Scope: compare committed CI evidence for Build #346 and Run #349. Read-only; no device operations.

## Executive result

**PASS — the final linked `source/out/vmlinux` is identical between Build #346 and Run #349 by matching SHA-256. The recorded KernelSU source pin, KSU configuration, KSU symbol listing, and selected build outputs are also identical.**

This closes the earlier C16 provenance gap. The two workflow runs are distinct, and their ZIP artifact digests differ; the conclusion is limited to the exact files and hashes compared below.

## Run and artifact identity

| Field | Build #346 | Run #349 |
|---|---|---|
| Actions run ID | `47662096402` | `47666649017` |
| Commit | `48650d173d359d6db8087c12e189bde95e51bd90` | `101275830e9f3302f5cc07734a2703e01adf0c36` |
| Branch | `work/t225-beye4-lld-validation` | `work/t225-beye4-lld-validation` |
| Conclusion | success | success |
| Artifact ID | `15993974464` | `15997043844` |
| Artifact size | 47,125,215 bytes | 47,125,123 bytes |
| Artifact ZIP SHA-256 | `a92d6b7cfb1eddc8644309bce01c41f3179f3504ddbf2cc2dcedb2dd0e11a49` | `62cc5f24dd127256a39096dd327da6defb4f6dbb82994b054fc3962496b6b63e` |

The ZIP artifact digests are different. This report does not call the ZIP files identical.

## Exact linked vmlinux identity

Both committed `ksu-vmlinux-symbol-audit.txt` files contain the same full-file hash:

`7b177f60a06b86b10a144b90ce8b21febd5af8f6958796c006c9baa7897d18ae  source/out/vmlinux`

The symbol-list evidence is also identical:

- Defined `ksu_*` symbols: 260
- Undefined `ksu_*` symbols: 0
- SHA-256 of `evidence/ksu-vmlinux-defined-symbols.txt`: `ec83b0f30265b432b81504ea442a5b6e55911122265e788863e9ab956f722cd9`
- The committed defined-symbol listing files have the same Git blob SHA in both run directories.
- The undefined-symbol listing is empty in both runs and has the same empty-blob SHA.

Seven selected manual-hook symbols are reported present in both runs: `ksu_handle_sys_reboot`, `ksu_handle_execveat`, `ksu_handle_faccessat`, `ksu_handle_sys_read`, `ksu_handle_stat`, `ksu_handle_newfstat_ret`, and `ksu_handle_input_handle_event`.

## Compared evidence files

The following Build #346 and Run #349 report files were fetched from the repository and compared byte-for-byte; each pair was identical:

- `kernelsu-source-commit.txt`
- `ksu-config.txt`
- `ksu-uapi-compatibility.txt`
- `ksu-vmlinux-symbol-audit.txt`
- `ksu-vmlinux-defined-symbols.txt`
- `ksu-vmlinux-undefined-symbols.txt`
- `ksu-compatibility-backports.txt`
- `ksu-kbuild-dry-run.txt`
- `manifest.txt`
- `run-info.txt` (expected run-specific metadata differs by design; run identity is recorded separately)
- `build-output-sha256.txt`
- `vmlinux-section-content-sha256.txt`
- `vmlinux-section-headers.txt`
- `kernel-release-final-audit.txt`
- `stock-vs-build-config-diff.txt`
- `stock-vs-kernelsu-config-parity.txt`
- `stock-vs-kernelsu-symbol-crc-audit.txt`
- `module-layout-symtypes-audit.txt`
- `source-archive-sha256.txt`
- `duplicate-export-warnings.txt`
- `module-preflight-summary.txt`
- `dtbo-base-overlay-application-audit.txt`

Run-specific `run-info.txt` contents are expected to differ because the run IDs and commit SHAs differ; all substantive build identity fields above match.

## Repeated build output hashes

The committed `build-output-sha256.txt` files are identical and record:

- `evidence/Image.gz`: `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9`
- `evidence/mt8768t_gta7lite_eur_open_00.dtb`: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`
- `evidence/Module.symvers`: `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`

Both runs record the same KernelSU source commit `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`, manager target KernelSU Next Stable 3.4.2 build 33355 / UAPI 5, and effective `CONFIG_KSU=y` plus `CONFIG_KSU_MANUAL_HOOK=y`.

The same static ABI evidence is recorded in both: 12,601 exported symbols; zero stock exports missing; zero shared CRC mismatches; zero KSU-only exports; and byte-identical `module_layout` symbol-type files.

## Remaining caveats

- The artifact ZIPs differ, so auxiliary files, logs, timestamps, or packaging metadata may differ. The exact vmlinux hash and named outputs match.
- A matching `vmlinux` hash does not establish that the kernel boots on the tablet or that KernelSU initializes correctly at runtime.
- The module inventory issue from C15 remains: only `trace_mmstat.ko` overlaps the audited stock vendor module set; eight generated modules are build-only and nine stock-only vendor modules are absent from the generated set.
- Three duplicate export warnings remain for `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`.
- `CONFIG_TOOLS_SUPPORT_RELR` remains a stock-vs-build configuration difference and requires a separate compatibility disposition.
- AVB signature-chain / bootloader acceptance and a safe recovery path remain unverified.
- SIM modem EINT interpretation remains unresolved.
- No tablet boot, runtime, thermal, radio, touch, camera, audio, suspend/resume, or battery validation was performed.

## Gate update

| Gate | Result |
|---|---|
| Build #346 and Run #349 exact `vmlinux` identity | PASS — matching SHA-256 |
| KernelSU source and effective config parity | PASS — evidence files identical |
| KSU symbol-list parity | PASS — identical listing blob SHA |
| Image.gz / DTB / Module.symvers parity | PASS — identical SHA-256 |
| Stock export CRC / module_layout parity | PASS — identical audit evidence |
| ZIP artifact identity | NOT IDENTICAL — ZIP digests differ |
| Vendor module replacement completeness | NOT PASS — C15 mismatch remains |
| Device runtime / boot acceptance / AVB | NOT TESTED / BLOCKED |
| Overall project readiness | HOLD |

**Conclusion: Build #346's KernelSU-linked vmlinux is no longer an unproven separate-run claim: Run #349 independently records the same full vmlinux SHA-256. This improves reproducibility confidence, but it does not change the compile-only status or clear any device boot/AVB gate.**
