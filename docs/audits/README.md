# SM-T225 BEYE4 audit archive

Archive snapshot: 2026-11-30
Device: Samsung Galaxy Tab A7 Lite LTE (SM-T225)
Firmware: T225XXSBEYE4 / OXM (SKZ lineage)

## Canonical audit

- `T225XXSBEYE4_FULL_PACKAGE_AUDIT_2026-11-30.md` is the latest consolidated audit and supersedes earlier partial AVB reports where they conflict.
- Release gate: **HOLD — DO NOT FLASH**.
- The PRISM/OPTICS FEC correction was **not run or verified**. Any earlier chat claim that FEC corrected the images is invalid.
- The current modified boot candidate is structural analysis only; it does not match the stock AVB boot descriptor and is not flashable.

## Supporting historical reports

The Library contains additional earlier records:
- `AVB-CHAIN-AUDIT-2026-11-30.md`
- `full-avb-chain-audit.md`
- `SM-T225_BEYE4_AVB_AUDIT_build108.txt`
- `SM-T225-build65-*-audit.txt`
- build 55/108/150/110 analysis artifacts and checksums.

These are retained as historical evidence. The latest full-package audit is the controlling status where older reports disagree.

## Binary artifacts still retained in ChatGPT Library

- Stock `boot.img`, `dtbo.img`, `vbmeta.img`, `vbmeta_system.img`, `tee-verified.img`
- `t225-avb-audit-bundle.zip` and `audit_avb_chain.py`
- Build analysis bundles and non-flashable boot candidates

This GitHub archive commit copies the text audit and index only. It does **not** copy or verify the binary artifacts. Do not delete Library originals until a separate binary backup is verified by checksum and successful retrieval.

## Unresolved gates

1. Full AP/BL/CP/CSC/HOME_CSC archive inventory and checksums.
2. Actual logical-partition hashtree verification from matching `super.img`.
3. PRISM/OPTICS FEC decoding and independent verification.
4. Fresh BL-side hash checks for bootloader/lk/tee1.
5. Exact device bootloader policy and recovery evidence.
6. On-device runtime validation is not available from static CI.

No firmware package or flashing approval is produced by this archive.
