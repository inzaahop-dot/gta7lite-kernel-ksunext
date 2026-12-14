# C39 — KernelSU source-integration and static-kernel evidence reconciliation

**Target:** Samsung SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / ARM64 / Linux 4.19.191  
**Scope:** Read-only reconciliation of existing C16 and C20 evidence. No source or workflow changes, no new build, and no device operation.  
**Disposition:** Source integration and compile evidence PASS within stated scope; linker/runtime/boot gates remain open.

## 1. Evidence sources

- C20: `docs/audits/C20_ARM32_STAT_COMPAT_HOOK_EXTENSION.md`, branch `audit/c20-arm32-stat-compat-validation`.
- C16: `docs/audits/C16_RELR_LINKER_EVIDENCE_CLOSURE.md`, branch `audit/c16-reler-linker-evidence-closure`.
- Earlier build and release-gate reports referenced by those audits.

This report does not re-run the CI jobs or independently re-hash their artifacts. It records the results already documented by those reports.

## 2. KernelSU sucompat path-hook coverage

C20 records the AArch32 stat-family hook extension against the exact T225 BEYE4 source inputs:

- AArch32 `newstat`, `newlstat`, `stat64`, `lstat64`, and `fstatat64` wrappers receive the expected `ksu_handle_stat` path hook.
- Native `newfstatat` remains hooked.
- Existing descriptor-return and `faccessat` coverage is kept distinct from path rewriting.
- The integration helper was corrected to check each matched function body independently, avoiding a duplicate-insertion/idempotency defect.
- The deterministic transformation audit and its independent C104 comparison both report PASS.

**Result:** AArch32/native path-stat source integration assertions **PASS** for the exact archived source transformation.

## 3. Compile and module ABI evidence

C20 records successful compile-only build #371:

- Target kernel release matches `4.19.191-28847731-abT225XXSBEYE4`.
- `fs/stat.o`, `vmlinux`, ARM64 `Image`, gzip and MODPOST stages completed.
- The final image gzip/header/release checks passed.
- Final vmlinux audit recorded 260 defined `ksu_*` symbols and zero undefined `ksu_*` symbols.
- All seven required manual-hook symbols were present.
- Nine generated modules had expected AArch64 ELF machine and T225 BEYE4 vermagic.
- `Module.symvers` and `modules.order` matched the prior compile-control evidence; all nine module binaries were byte-identical to that prior control.

**Result:** source integration, compile/link, KSU symbol presence and static module-ABI comparison **PASS** within the C20 evidence scope.

This does not prove that the modules load on the tablet or that the 32-bit syscall paths behave correctly at runtime.

## 4. Duplicate exports

C20 records three duplicate-export warnings:

- `tpd_get_boot_mode`
- `accdet_read_audio_res`
- `accdet_late_init`

The same warnings were observed in the earlier stock/control baseline. This means the C20 evidence does not show them as newly introduced by the AArch32 hook extension.

C16 documents multiple MediaTek accdet implementations in the source tree and configuration selections that provide plausible source context. It does not establish which provider is selected at runtime or prove the duplicate-export behavior harmless.

**Result:** baseline warning provenance **CONFIRMED**; runtime provider resolution and module-load impact **UNKNOWN**. Do not mark the warnings as fixed or harmless.

## 5. RELR configuration discrepancy

C16 reconciles the apparent six-vs-seven config-difference counts:

- Original checked-in stock config to generated KernelSU config: seven differences — six KSU options plus `CONFIG_TOOLS_SUPPORT_RELR`.
- Generated stock-control config to generated KernelSU config: six KSU-only differences.
- A controlled `olddefconfig` experiment found that switching the NM/OBJCOPY pair from GNU cross tools to LLVM tools changed the RELR capability probe and exactly one config option.

This explains the comparison discrepancy. It does not mean the main workflow was corrected, and the controlled experiment did not compile or boot a full RELR-enabled kernel.

**Result:** config-delta explanation **PASS**; RELR-enabled full build **NOT TESTED**; main workflow tool-selection correction **NOT APPLIED**.

## 6. RWE program-header finding

C16 confirms one RWE ELF LOAD segment in the archived KernelSU vmlinux program-header output. It also confirms pinned LLD 11.0.1 and the ARM64 Makefile's `-z norelro` flag.

The presence of `-z norelro` does not explain the RWE LOAD segment and does not establish runtime page permissions. The archived evidence lacks a matching stock-control PHDR output and the additional memory-audit output needed for a direct regression comparison.

**Result matrix:**

| Claim | Status |
|---|---|
| RWE LOAD segment exists in archived KernelSU vmlinux | CONFIRMED |
| LLD 11.0.1 selected | CONFIRMED |
| `-z norelro` present | CONFIRMED |
| `-z norelro` explains RWE | NOT ESTABLISHED |
| Runtime text mapping is writable | UNKNOWN |
| Stock-vs-KernelSU PHDR regression comparison | MISSING |

No linker flags or scripts are changed by this audit.

## 7. Consolidated gate matrix

| Area | Result |
|---|---|
| AArch32/native stat-family hook source integration | PASS |
| Independent transformation audit | PASS |
| Compile-only target kernel build | PASS |
| KSU symbol audit | PASS |
| Static module ABI comparison | PASS |
| Duplicate warning baseline comparison | PASS; runtime behavior UNKNOWN |
| RELR config-delta explanation | PASS |
| Full RELR-enabled kernel build | NOT TESTED |
| RWE runtime page permissions | UNKNOWN |
| Stock-vs-KernelSU PHDR comparison | MISSING |
| KernelSU Manager handshake on tablet | NOT TESTED |
| 32-bit app syscall runtime behavior | NOT TESTED |
| Module loading / peripheral / boot stability | NOT TESTED |
| Samsung AVB acceptance and restore path | OPEN / BLOCKED |

## 8. Decision

C39 closes no device-runtime or boot-trust gate. It consolidates the strongest existing source and compile evidence and prevents already-explained baseline findings from being mislabeled as new KernelSU regressions.

**C39: PASS for documented source integration, compile, KSU symbol and static module-ABI checks. PARTIAL for linker/config closure. Runtime and boot acceptance remain unverified.**

**Overall project: HOLD / NO-GO for installation.** No boot-image installation, flashing, partition modification, verification bypass, or device-side experiment is proposed or authorized.
