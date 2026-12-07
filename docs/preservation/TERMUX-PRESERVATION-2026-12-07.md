# Termux preservation snapshot — 2026-12-07

## Source archive

- Original filename: `t225-termux-preservation.tar.gz`
- Archive SHA-256: `09e3de781ba783999c85023edd31c2a46ce4129328dde45a75bcd5c0e1706d08`
- Compressed size: 1,727,049 bytes
- Files: 287
- Uncompressed regular-file payload: 8,510,403 bytes
- Archive integrity: readable as gzip/tar; the supplied SHA-256 was independently reproduced.
- Obvious private-key / GitHub-token / credential pattern scan: no matches. This is a heuristic scan, not a guarantee that every file is safe to publish.

## Contents

The archive contains selected Termux evidence from:

- `t225-audit/`: partition and AVB reports, including the partition report and SHA metadata.
- `t225-audit325/`: kernel build logs, stock-baseline logs, generated configs, Module.symvers/System.map, KSU compatibility evidence, RELR diagnostics, PMIC/linker and module audits, DTBO/DTS evidence, and Kconfig/Makefile excerpts.
- `t225-build310-tools/`: vendor module CRC audit script.
- `t225-avb-check/`: sparse/chunk inspection scripts.
- `t225-ap-audit/`: selected export/vendor audit scripts, boot-audit report, and extracted Android init service configuration files.

The archive intentionally excludes full partition images, virtual environments, private SSH material, and compiled output directories.

## Handling and safety boundary

This snapshot is preservation evidence only. It does not establish AVB acceptance, an exact-device tested recovery/restore route, or runtime compatibility. It is not an installable kernel package.

Project status remains **HOLD / NO-GO for installation and device testing**. Continue compile-only and read-only source/configuration audits until the release gates are independently satisfied.

## Archive storage status

This document records the uploaded archive's verified identity and contents. The binary archive itself is not embedded in this Markdown file; retain the original archive until a separate binary upload to this repository is verified.
