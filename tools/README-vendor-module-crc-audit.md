# Vendor module CRC audit

The script `vendor-module-crc-audit.py` performs a static comparison of vendor-module imports against a kernel `Module.symvers` and against other vendor modules in the supplied directory.

## Requirements

- Python 3
- GNU or LLVM `readelf`
- ARM64 Linux modules with 64-byte `__versions` records (the layout audited for the SM-T225 stock modules)

## Example on the SM-T225 Termux environment

Assuming the Build #310 archive has already been extracted or its `Module.symvers` copied out:

```sh
python tools/vendor-module-crc-audit.py \
  --symvers "$HOME/t225-build310-Module.symvers" \
  --modules "$HOME/t225-ap-audit/stock-modules" \
  --json "$HOME/t225-vendor-module-crc-audit.json"
```

Exit codes:
- `0`: no unresolved, ambiguous, or CRC-mismatched imports were found by this static parser.
- `1`: input, ELF parsing, or tool execution error.
- `2`: one or more imports have no provider in kernel `Module.symvers` or the supplied vendor module directory.
- `3`: one or more CRC mismatches.
- `4`: ambiguous vendor provider mapping.

## Interpretation and limitations

- `KERNEL_MATCH` means the import CRC matches the symbol in kernel `Module.symvers`.
- `VENDOR_MATCH` means the import CRC matches a provider module's `__crc_<symbol>` entry and the name appears in that module's `__ksymtab_strings`.
- `UNRESOLVED`, `VENDOR_CRC_MISMATCH`, and `AMBIGUOUS_PROVIDER` require investigation; they are not silently accepted.
- The parser assumes the audited 64-byte `__versions` layout and the conventional `__crc_<symbol>` representation. Review its output against the exact toolchain/kernel format before relying on it.
- A name in `__ksymtab_strings` plus a CRC symbol is a useful static provider indication, but this script does not fully decode every architecture-specific `__ksymtab` relocation or validate symbol namespaces, GPL-only restrictions, module load order, or runtime behavior.
- It does not load modules, boot the tablet, build/sign a boot image, or establish Samsung boot-chain acceptance.

**This tool is an audit aid, not installation approval. Build #310 remains HOLD until independent review and the remaining boot-chain/recovery gates are satisfied.**
