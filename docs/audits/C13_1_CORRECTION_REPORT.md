# C13.1 — Independent Audit Corrections

Date: 2026-12-14
Base: `audit/c13-firmware-trust-audit` at `a627260f9721371348f966559503677021f32569`
Scope: read-only documentation corrections. No firmware, kernel, or device data was modified.

## Purpose

Resolve inconsistencies in C13 reports about local firmware hash measurements, CSC naming, PIT parsing, SignerVer02 claims, AVB trust, and `vbmeta_vendor` evidence. Preserve the C13 results without treating reported hashes as proof of Samsung authenticity or restore readiness.

## Evidence basis and limits

- The C13 execution history confirms that local hashing was launched for AP, BL, CP, CSC, and HOME_CSC. The C13 report records their sizes and SHA-256 values as measurements from that execution; PIT extraction and hashing are also reported there.
- The raw command stdout was not retained as a repository artifact. The supplied source path `/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/` is unavailable in this C13.1 shell, so no repeat hash measurement was possible here.
- Therefore, evidence is split into **A. C13 historical execution:** hashing was launched and values are retained as reported measurements; **B. C13.1 independent reproduction: BLOCKED** because the files and raw stdout are unavailable; **C. Samsung authenticity: UNKNOWN** because local hashes do not establish origin.
- The reported measurements establish recorded local byte identities only; they do not prove Samsung origin, package-to-device CSC compatibility, or successful restore.

| Evidence question | Status | Meaning |
|---|---|---|
| C13 historical local hash execution | **PARTIAL / reported measurement** | Execution history confirms hashing was launched; the sizes and hashes in C13 are retained as reported values. Raw stdout is absent, so successful output cannot be independently audited here. |
| C13.1 independent reproduction | **BLOCKED** | Source firmware directory unavailable; C13 stdout not preserved. No hash was repeated in C13.1. |
| Samsung authenticity | **UNKNOWN** | A local SHA-256 alone cannot establish Samsung provenance. |

## Corrections

### Firmware hashes and package provenance

The C13 provenance report's statement that AP/BL/CP/CSC/HOME_CSC were locally re-hashed agrees with C13's execution history, which confirms hashing was launched. The conflicting C13 text saying BL/CP/CSC were inaccessible is stale and has been corrected. Independent reproduction is **BLOCKED** because source files and raw stdout are unavailable. Samsung authenticity is **UNKNOWN**; package-level restore readiness remains **BLOCKED**.

### AP, directory, CSC archive, and live CSC names

The AP basename is:

`AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`

It does **not** contain `SKZ`. `SKZ` appears in the parent directory name and in the supplied live-device CSC property. The CSC archive filename contains `OXM`/`T225OXMBEYE4`; the PIT filename is `GTA7LITE_EUR_OPEN.pit`. These are distinct fields, and their naming does not prove that the package maps to live CSC SKZ.

### PIT

The reported PIT facts are preserved: `GTA7LITE_EUR_OPEN.pit`, 7,932 bytes, SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`, and 56 reported entries. The entry count remains a reported value; a complete independent entry-table parse was not saved. PIT geometry remains **PARTIAL**. No partition operation was performed.

### SignerVer02

Reports now separate observed binary structures and certificate metadata from an unverified signature and unknown selection rule. Public search was unavailable, so whether a public specification exists is **UNKNOWN**, not disproven. The tested RSA candidates failed for the selected algorithms/message ranges, but this does not prove corruption or invalidity under an unverified scheme.

### AVB and `vbmeta_vendor`

Internal AVB self-consistency using embedded keys remains distinct from a Samsung OEM trust anchor, actual modified-image acceptance, and restore readiness. For `vbmeta_vendor`, the live node and PIT entry are reported, but actual partition payload, signature, and chain relation remain **UNKNOWN**. No conclusion that the partition is empty or unused is made; absence of a separate `vbmeta_vendor.img` from the analyzed AP inventory is not evidence about live partition contents.

## Files changed

- Created: `C13_1_CORRECTION_REPORT.md`
- Corrected C13 reports: `C13_FIRMWARE_PROVENANCE_REPORT.md`, `C13_RESTORE_READINESS_REPORT.md`, `C13_AVB_TRUST_CHAIN_REPORT.md`, `C13_SIGNERVER02_RESEARCH_REPORT.md`, `C13_PIT_PARTITION_AUDIT.md`, `C13_VBMETA_VENDOR_REPORT.md`, `C13_FINAL_REPORT.md`
- Updated: `full-static-audit-t225-beye4/COMPATIBILITY_MATRIX.md`, `full-static-audit-t225-beye4/NEXT_STAGE_DECISION.md`

## Safety and decision

Only Markdown documentation was changed. No firmware or kernel artifacts were edited; no build, boot image creation, Odin/PIT operation, flashing, partition write, root acquisition, or AVB bypass was performed.

**Final decision: HOLD.** Samsung authenticity is UNKNOWN; AP-to-CSC mapping, complete PIT geometry, SignerVer02 validation/selection, AVB OEM trust, `vbmeta_vendor` contents/chain, and tested restore readiness remain unresolved.
