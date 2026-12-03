# PIT parser correction status — 2026-12-03

## Scope and evidence boundary

This note records a conservative structural-parser correction on branch `work/t225-beye4-lld-validation`. It does not claim that the original firmware archive was opened in the CI environment or that the real SM-T225 PIT was parsed during this audit.

## Parser behavior

`tools/samsung-pit-audit.py` now performs structural parsing only:
- validates the PIT magic, entry count, and minimum encoded length;
- preserves `block_size_or_start` and `block_count` exactly as raw 32-bit values;
- does not infer a PIT layout from equality or inequality of field values;
- does not offer V1/V2 capacity calculations;
- does not multiply the raw fields or report a physical partition capacity.

This is deliberate. The field's device/format-specific semantics and units have not been independently established for the SM-T225 PIT. A raw structural parse is not a partition-map validation.

## Regression coverage

`tests/test_samsung_pit_audit.py` checks:
- default raw parsing and preservation of both encoded values;
- no inferred capacity in generated reports;
- preservation of distinct raw values across entries;
- rejection of invalid magic and truncated input.

`.github/workflows/t225-pit-parser-tests.yml` runs Python compilation, unittest discovery, and the parser self-test on the target branch. A workflow file being present is not evidence that a run succeeded. Record a PASS only after inspecting a completed GitHub Actions run and its job steps.

## Real firmware PIT status

The supplied archive was previously identified as containing `GTA7LITE_EUR_OPEN.pit` inside the CSC TAR.MD5 member. However, the archive bytes were not accessible to the execution environment during this audit. Therefore:
- no PIT bytes were extracted or parsed here;
- no PIT SHA-256 is claimed;
- no BOOT or VBMETA entry values are claimed;
- no partition capacity or offset is validated from the real PIT.

The recovery-size observation from earlier work is separate evidence and does not establish BOOT/VBMETA geometry.

## Pull request scope

PR #9 is not the PIT-parser change request: its head branch is `spec-kit/t225-audit-baseline`, and its changed-file list concerns the PRISM/OPTICS FEC and KernelSU safety-gate audit. Do not describe PR #9 as containing the PIT parser commits. The PIT parser changes are on `work/t225-beye4-lld-validation`; they need a dedicated PR if they are to be reviewed and merged independently.

## Release gate

- Structural parser: implementation updated; CI result must be tied to a verified run URL.
- Real PIT: NOT VERIFIED.
- BOOT/VBMETA physical geometry: NOT VERIFIED.
- Samsung bootloader acceptance / AVB signature compatibility: NOT VERIFIED.
- Runtime boot and module loading: NOT TESTED.

**Decision: HOLD — DO NOT FLASH.**

A successful parser unit test cannot establish Samsung bootloader acceptance, AVB validity, physical partition capacity, or runtime compatibility.
