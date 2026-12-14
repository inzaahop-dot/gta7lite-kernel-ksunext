# C16 — RELR, linker evidence and config-delta closure

Date: 2026-12-14
Target: Samsung SM-T225 / gta7lite / T225XXSBEYE4 / MT6765 / Linux 4.19.191 / ARM64.
Base: C15 commit `91df9a1ce1e899f262dc38ddcc5e94bf8cd29289`.
Branch: `audit/c16-reler-linker-evidence-closure`.

## 1. Scope and method

Read-only review of the exact archived Build #350 / run 47676527213 records, the tracked workflow, and prior C94–C97 RELR/config reports. No source, config, workflow, linker, or image changes; no new build or device action.

## 2. Resolve the apparent config-parity contradiction

The archived `stock-vs-build-config-diff.txt` reports seven differences between the original stock `/proc/config.gz` snapshot and the generated KernelSU config:
- six `CONFIG_KSU*` options;
- `CONFIG_TOOLS_SUPPORT_RELR`, stock `y`, generated config absent.

This does not contradict the six-option generated-stock-control → generated-KernelSU comparison. The comparisons use different baselines.

C96 and C97 establish the layered result:
1. Original checked-in stock config has `CONFIG_TOOLS_SUPPORT_RELR=y`.
2. The normal workflow's generated stock-control config loses that option during `olddefconfig` because its resolved GNU cross `NM/OBJCOPY` pair fails the RELR capability probe.
3. Generated stock-control and generated KernelSU configs therefore share the same RELR-disabled state; their relative difference is six KSU options.
4. C94/C95 independently ran a controlled real-Samsung-source `olddefconfig` experiment: holding source, stock config, CC, LD, architecture, and cross prefix constant, changing only NM/OBJCOPY from GNU cross tools to LLVM tools changed the RELR probe from fail to pass and changed exactly one option.
5. C97's direct normalized comparison of the original stock config and preserved generated KernelSU config found exactly seven differences: six KSU-related and one RELR.

**C16 conclusion:** the seven-option original-stock → generated-KernelSU delta and six-option generated-control → generated-KernelSU delta are both consistent. The RELR delta is a build-tool capability/configuration discrepancy, not a KernelSU-specific Kconfig option. The controlled experiment was `olddefconfig` only; it did not compile or boot a kernel with RELR enabled.

## 3. RELR disposition

| Claim | Result |
|---|---|
| Original stock config has RELR=y | CONFIRMED by C97 input identity and diff |
| Main generated KernelSU config omits RELR | CONFIRMED by C97 |
| Cause is GNU NM/OBJCOPY capability probe | CONFIRMED within C94/C95 controlled olddefconfig experiment |
| LLVM NM/OBJCOPY makes the option y | CONFIRMED in that experiment |
| RELR-enabled kernel was fully compiled | NOT TESTED |
| RELR is required for SM-T225 boot/runtime | UNKNOWN |
| Main build workflow has been corrected | NO — no workflow change made |

Do not silently call the final config fully identical to original stock. Equally, do not label the RELR difference a proven boot defect. A separate build-policy decision is required before changing the main workflow's NM/OBJCOPY selection.

## 4. Linker and RWE evidence reconciliation

Directly inspected archived files:
- `vmlinux-program-headers.txt`: one RWE LOAD segment at offset `0x010800`, virtual address `0xffffff8008080800`, size `0x111cd98`, mapped to `.text`.
- `linker-pmic-source-audit.txt`: records `source/arch/arm64/Makefile:13: LDFLAGS_vmlinux := --no-undefined -X -z norelro`.
- `lld-selection.txt` and `lld-version.txt`: selected linker is pinned LLD 11.0.1.
- `stock-baseline-config-audit.txt`: the stock-config ABI control also selected the pinned LLD, but the archived run folder does not contain a stock-control `vmlinux-program-headers.txt`.
- `stock-vs-kernelsu-section-content-audit.txt`: compares only `__modver` and `.rodata` section bytes, not ELF program headers.

Important distinction: `-z norelro` controls RELRO behavior; its presence alone does not explain an RWE LOAD segment and is not evidence that the kernel's text remains writable after runtime page-table protections. C15's caution remains correct.

The workflow contains a step named “Audit ARM64 runtime read-only mapping and linker flags”. It writes `evidence/arm64-memory-audit/source-audit.txt`, copies linker/MMU/page-table source files, and hashes them. However, the inspected archived run directory does not contain that `arm64-memory-audit/` evidence directory or those copied source files. Therefore the source audit step is visible in the workflow, but its captured output is not available in the repository's archived run folder examined for C16.

The archived `linker-pmic-source-audit.txt` also shows no output under its PHDRS grep heading, so it does not establish a custom explicit PHDRS declaration in the ARM64 linker script.

### C16 linker conclusion

- RWE ELF program header: **CONFIRMED**.
- Pinned LLD 11.0.1 selected: **CONFIRMED**.
- `-z norelro` present in ARM64 Makefile: **CONFIRMED**.
- `-z norelro` explains RWE: **NOT ESTABLISHED**.
- Runtime text page permissions: **UNKNOWN from the archived files inspected**.
- Stock-vs-KernelSU PHDR regression comparison: **NOT AVAILABLE**.
- Workflow's additional memory audit output: **NOT PRESERVED in the inspected run evidence directory**.

No linker flags or scripts are changed.

## 5. Duplicate-export source context

The archived source audit shows multiple MediaTek accdet implementations in the source tree, including MT6357, MT6358, and MT6359 variants. The config excerpt selects MT6357 codec/accdet built-in and MT6359 battery/accdet as modules. This provides plausible source context for variant-specific duplicate names, but it does not identify the exact provider chosen at runtime or prove that duplicate export registration is harmless.

The archived provider audit's matching CRCs remain useful ABI evidence only. Runtime module loading and provider resolution remain untested.

## 6. C16 consolidated status

| Area | Status |
|---|---|
| Original stock → generated KernelSU config | Seven differences confirmed |
| Generated stock control → generated KernelSU config | Six KSU-only differences confirmed |
| RELR root cause | Controlled olddefconfig experiment PASS |
| RELR-enabled full kernel build | NOT TESTED |
| RWE program header | CONFIRMED |
| LLD 11.0.1 / `-z norelro` | CONFIRMED |
| Runtime RWX mapping | UNKNOWN |
| Stock vs KernelSU PHDR comparison | MISSING |
| Duplicate export runtime behavior | UNKNOWN |
| Exact T225 ARM32 path-stat runtime behavior | UNKNOWN |
| KernelSU manager handshake on tablet | NOT TESTED |
| AVB OEM trust / modified boot acceptance | HOLD |
| Restore path tested | NO |
| Tablet KernelSU runtime / modules | NOT TESTED |

## 7. Remaining work and stopping criteria

Further documentation-only passes cannot manufacture the missing evidence. The following items require distinct inputs or authorized testing:
1. Exact assembled T225 source and post-injection `fs/stat.c` excerpts to close ARM32 compat source coverage.
2. Preserved stock-control and KernelSU ELF program-header outputs plus archived memory-audit source output to explain the RWE segment.
3. Exact Manager 3.4.2 acceptance contract or an authorized runtime handshake.
4. Trusted Samsung provenance and OEM AVB trust evidence; embedded-key self-consistency is not an OEM trust anchor.
5. Verified DTBO SignerVer02 format and region-selection rule.
6. Exact-device recovery/restore evidence and non-invasive runtime validation.

These are not tasks that can be solved by repeatedly creating more report files. When the evidence is absent, the correct final result is UNKNOWN/HOLD. No source or workflow repair is authorized by C16.

## 8. Final decision

**C16: PASS for evidence reconciliation; PARTIAL for linker closure.**

C16 resolves the seven-vs-six config-delta discrepancy and identifies exactly what the archived linker evidence does and does not establish. It does not close runtime, boot, AVB, DTBO, or restore gates.

**Overall project: HOLD. No READY TO FLASH.** This report authorizes no installation, bootloader operation, image modification, or partition write.
