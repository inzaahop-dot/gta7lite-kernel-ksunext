# C40 — RWE LOAD segment evidence gate

**Target:** Samsung SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / ARM64 / Linux 4.19.191  
**Base evidence:** C16 linker evidence closure and C39 kernel integration reconciliation.  
**Scope:** Read-only evidence review. No source, linker, build-workflow, kernel image, or device changes.  
**Disposition:** RWE LOAD segment confirmed in the archived KernelSU ELF; regression status and runtime permissions remain UNKNOWN.

## 1. Question

C39 carries forward a confirmed RWE (Read/Write/Execute) ELF LOAD segment in the archived KernelSU vmlinux. C40 asks whether the available evidence establishes that this segment is a KernelSU-specific regression relative to the stock-control kernel, or whether the segment is only an ELF/link-layout observation whose runtime effect is not established.

## 2. Evidence reviewed

C16's archived evidence review records:

- vmlinux-program-headers.txt contains one RWE LOAD segment at file offset 0x010800, virtual address 0xffffff8008080800, size 0x111cd98, mapped to .text.
- The selected linker is pinned LLD 11.0.1.
- The ARM64 Makefile contains the linker flags --no-undefined -X -z norelro.
- The stock-config ABI control also selected the pinned LLD, but the archived run folder inspected by C16 did not contain a stock-control vmlinux-program-headers.txt.
- The archived section-content comparison covers __modver and .rodata, not ELF program headers.
- The workflow has a step named “Audit ARM64 runtime read-only mapping and linker flags”, but the inspected archived run evidence did not preserve its arm64-memory-audit/ output.
- The archived linker source audit did not establish an explicit custom PHDRS declaration.

C40 relies on these documented C16 observations; it does not claim to have re-fetched or re-hashed the original build artifact.

## 3. What the RWE flag does and does not prove

An RWE ELF program header is a real property of the archived linked ELF's load-segment metadata. It is sufficient to retain a static ELF finding and to request a comparator.

It is **not**, by itself, proof that the running kernel maps its text pages writable and executable. Runtime permissions depend on the architecture's kernel mapping and page-table setup; the archived C16 memory-audit output needed to assess that path was not preserved.

Likewise, -z norelro is a linker option concerning RELRO behavior. C16 explicitly found that its presence does not explain the RWE segment. It must not be used as a substitute explanation or as evidence that runtime text protections are absent.

## 4. Regression comparison

A regression claim requires equivalent stock-control and KernelSU ELF program-header evidence produced from comparable source/configuration and toolchain conditions.

| Required evidence | Available in C16 record | Result |
|---|---|---|
| KernelSU vmlinux PHDR output | Yes; one RWE LOAD recorded | CONFIRMED |
| Stock-control vmlinux PHDR output | No | MISSING |
| Same linker/toolchain identity | LLD 11.0.1 recorded for both control selection and KernelSU build | PARTIAL |
| Comparable build/config provenance | Stock-config ABI control is referenced; full PHDR comparator absent | PARTIAL |
| Captured ARM64 mapping/page-table source audit | Workflow step exists; archived output absent | MISSING |
| Runtime page permissions | No runtime evidence | UNKNOWN |

**Conclusion:** the evidence cannot classify the RWE segment as introduced by KernelSU, inherited from the stock layout, or caused by a particular linker/layout interaction. Regression status is **UNKNOWN**, not PASS and not FAIL.

## 5. Safe closure requirements

To close the *static comparison* without touching the tablet, the repository would need to preserve:

1. Stock-control and KernelSU readelf -lW (or equivalent) program-header reports from their exact archived vmlinux files.
2. The corresponding artifact hashes, build IDs, source revisions, configs, and linker/tool versions so the comparison is traceable.
3. The previously missing memory-audit output and the exact source-file hashes it examined.
4. A side-by-side comparison of LOAD segment flags, offsets, virtual/physical addresses, sizes, alignment, and section-to-segment mapping.

If the stock-control ELF or memory-audit output no longer exists, the corresponding claim remains UNKNOWN. Repeating report-only passes cannot recreate missing evidence. This audit does not request device-side root access, boot tests, or any change to the tablet.

## 6. Gate matrix

| Area | C40 result |
|---|---|
| Archived KernelSU RWE LOAD segment | CONFIRMED |
| LLD 11.0.1 selection | CONFIRMED by C16 record |
| -z norelro presence | CONFIRMED by C16 record |
| -z norelro explains RWE | NOT ESTABLISHED |
| Stock-vs-KernelSU PHDR regression | UNKNOWN — stock comparator missing |
| Runtime text mapping writable/executable | UNKNOWN |
| Memory-audit output | MISSING from inspected archive |
| Linker/source repair required | NOT DETERMINED |
| Device runtime / boot acceptance | NOT TESTED |

## 7. Decision

**C40: PASS for evidence classification; RWE regression closure BLOCKED by missing comparator and memory-audit output.**

The RWE finding remains a valid static warning, but the available evidence does not justify calling it a KernelSU regression or declaring it harmless. No linker flag, linker script, config, workflow, source file, or image is changed.

**Overall project: HOLD / NO-GO for installation.** This report authorizes no boot-image installation, flashing, partition modification, verification bypass, or device-side experiment.
