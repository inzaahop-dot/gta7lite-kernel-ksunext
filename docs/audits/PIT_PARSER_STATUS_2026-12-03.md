# PIT parser correction status — 2026-12-03

## Scope

This note records a conservative parser correction on branch `work/t225-beye4-lld-validation`. It does not claim that the user's original firmware archive was opened or that the real SM-T225 PIT was parsed in this execution.

## Parser change

`tools/samsung-pit-audit.py` now defaults to `--layout raw`:
- It structurally parses the PIT header and entries.
- It preserves `block_size_or_start` and `block_count` as raw encoded values.
- It does not infer V1/V2 from whether values happen to be equal or different.
- It leaves `capacity_bytes` and `capacity_mib` unset in raw mode.
- Capacity arithmetic is available only when the caller explicitly selects `--layout v1` or `--layout v2`; such output is labelled as an explicit interpretation, not a detected fact.
- `--layout auto` is rejected.

An explicit interpretation is not proof that its units match this device's PIT convention. The BOOT/VBMETA capacities must not be used as verified physical partition sizes until independently corroborated.

## Regression coverage added

- `tests/test_samsung_pit_audit.py`: checks raw-field preservation, no capacity in raw mode, explicit V1/V2 arithmetic, rejection of auto-detection, report semantics, invalid magic, and truncated input.
- `.github/workflows/t225-pit-parser-tests.yml`: dedicated Python 3.12 workflow for compilation, unittest discovery, and the parser self-test.

The workflow file is active in GitHub Actions. A successful run has not yet been confirmed in this report; do not describe the tests as passing until a run result is inspected.

## Real firmware PIT status

The original `Download.7z` is known from prior inventory to contain a CSC TAR.MD5 member with `GTA7LITE_EUR_OPEN.pit`. In the current execution, the materialized archive could not be read by the available container runtime. Therefore:
- no PIT bytes were extracted in this execution;
- no PIT SHA-256 was independently calculated in this execution;
- no real BOOT/VBMETA raw values are asserted here;
- the reported RECOVERY arithmetic (75,776 × 512 = 38,797,312 bytes) remains prior evidence for RECOVERY only and does not establish BOOT/VBMETA semantics.

## Release decision

**HOLD — DO NOT FLASH.**

This parser correction reduces the risk of presenting an unproven capacity as fact. It does not resolve Samsung AVB authentication, establish bootloader acceptance, or make a flashable image safe. The successful kernel build remains compile-only evidence.
