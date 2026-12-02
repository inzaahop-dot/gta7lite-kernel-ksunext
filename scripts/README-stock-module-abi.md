# Stock module ABI CRC check

The checker compares the actual CRC records embedded in stock ARM64 modules
(`__versions`) with the kernel build's `Module.symvers`. This is stricter than
checking `vermagic` or comparing `struct module` type layouts.

## Run

After extracting the stock module archive and the compile artifact:

```bash
python3 scripts/check_stock_module_abi.py \
  --symvers path/to/Module.symvers \
  --modules path/to/extracted-stock-modules \
  --report evidence/stock-module-abi-report.txt
```

The command exits non-zero if any CRC differs or any module symbol is absent
from `Module.symvers`. Use `--allow-missing` only for an exploratory report;
it does not suppress CRC mismatches.

Requirements: Python 3 and GNU `objcopy` capable of reading the ARM64 ELF
modules. The checker assumes the little-endian ARM64 `modversion_info` record
layout (8-byte CRC plus 56-byte symbol name).

This is a diagnostic only. A PASS is evidence for exported-symbol CRC
compatibility; it does not prove that a kernel image boots or that all runtime
vendor interfaces are compatible.
