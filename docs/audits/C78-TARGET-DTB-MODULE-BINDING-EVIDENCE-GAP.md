# C78 — target DTB to module binding evidence gap

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Build reference: Build #350, run `47676527213`, artifact ID `16000666249`  
Target DTB SHA-256 recorded by C73: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`  
Scope: read-only review of whether the retained Build #350 DTB evidence is sufficient to map generated modules to target nodes. No source/config edits, device access, module loading, or binary packaging.

## Result

**C78: PARTIAL / EVIDENCE GAP — DTB/DTBO structural checks passed, but the retained evidence reviewed here does not provide the extracted target compatible/alias inventory needed for a reproducible module-binding matrix.**

C73 records that the Build #350 artifact contains a target DTB, and that the source-built MT6765 base DTB plus LTE board overlay structurally applies with 45/45 external fixups resolved. It also records successful DTBO decompilation and structural checks. Those are meaningful build-structure results, but they do not by themselves prove that a particular generated module matches a target node or is part of the stock runtime load path.

## Existing evidence

From C73 and the release-gate matrix:

- Target DTB is present in the Build #350 artifact; recorded SHA-256 is `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.
- DTBO decompilation and structural audit passed.
- The DTBO audit recorded 61 root fragments and 9 nested local-fixup fragment records.
- Applying the source-built MT6765 base DTB plus LTE board overlay succeeded structurally.
- All 45 external overlay fixups resolved against base symbols.
- C75 inventories nine Build #350 modules; only `trace_mmstat.ko` overlaps the audited stock vendor module set.
- C76 provides direct config-to-object provenance for all nine outputs.
- C71 and C77 explain why MT6359-named outputs exist in the build without demonstrating an MT6359 target binding.

## Missing evidence for a complete binding matrix

The retained audit excerpts reviewed for C78 do not enumerate, in one reproducible record:

1. Every `compatible` string and relevant enabled/disabled status from the exact archived target DTB.
2. Every OF alias embedded in each of the nine exact Build #350 module binaries.
3. The exact compatible-to-module matches, including negative matches.
4. The relationship between those matches and the stock vendor module inventory / load metadata.

Without those inputs, assigning SDHCI or 8250 module outputs to a target node would be inference from generic module names, not a verified binding. The same restriction applies to any claim that a module is required merely because the kernel config builds it.

## Module conclusions carried forward

- `mt6359_battery.ko` and `mt6359-accdet.ko`: C71/C77 show no target MT6359 binding in the reviewed DTS evidence; do not treat them as target stock modules.
- `sdhci.ko` and `sdhci-pltfm.ko`: target-node binding remains unproven by the retained compatible/alias evidence.
- `8250_of.ko`: exact config/object provenance is known from C76; target-node binding remains unproven.
- `dummy_hcd.ko`, `tcp_htcp.ko`, and `tcp_westwood.ko`: generic/test or networking functionality does not establish a target hardware binding.
- `trace_mmstat.ko`: stock vendor-set overlap is proven by C75; this does not prove that replacing the stock copy is safe.

## Next static-only evidence task

If the original Build #350 artifact remains available, extract the exact archived DTB compatible inventory and the OF alias metadata from each exact module binary into a hash-pinned report. Record both positive and negative matches, then compare them with the stock module metadata and load list. This is a static association check only; it cannot establish successful runtime probe, load order, or stability.

## Final disposition

**C78: PARTIAL — structural DTB/DTBO evidence exists; module binding matrix is not yet reproducible from the retained audit records.**  
**Module packaging: NOT APPROVED. Runtime loading: NOT TESTED.**  
**Overall project: HOLD / NO-GO — DO NOT FLASH.**
