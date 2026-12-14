# C11 — Build quality review

Scope: static review of recorded kernel build artifacts; no rebuild was performed in C10/C11.

## vmlinux ELF program headers

Recorded vmlinux (`/root/.buddy/work/c10/ci/vmlinux-program-headers.txt`): ELF EXEC, entry point `0xffffff8008080000`, 20 program headers.

- One large `LOAD` segment has flags `RWE` (offset 0x010800, FileSiz 0x111cd98): kernel code/data writable/executable in a single segment.
- `GNU_STACK` segment: RW.
- One `NOTE` segment (0x000030): R.
- Segment/section mapping shows 18 `LOAD` segments plus `GNU_STACK` and `NOTE`.

## Duplicate symbol/export warnings

Three warnings were recorded:

- `tpd_get_boot_mode` exported twice (previous export in vmlinux; also exported by `drivers/power/supply/mt6359_battery.ko`).
- `accdet_read_audio_res` exported twice (previous export in vmlinux; also exported by `sound/soc/codecs/mt6359-accdet.ko`).
- `accdet_late_init` exported twice (previous export in vmlinux; also exported by `sound/soc/codecs/mt6359-accdet.ko`).

Duplicate-export details (symbol, addresses in vmlinux and in the module) are in `/root/.buddy/work/c10/ci/duplicate-export-warnings.txt` and `/root/.buddy/work/c10/ci/duplicate-export-provider-audit.txt`.

## Other recorded build facts (from C10 kernel build audit)

- CI runs #346/#349 show identical vmlinux, Image.gz, DTBO and Module.symvers hashes.
- Kernel ABI (static): 10 AP vendor `.ko` files, 983 `__versions` entries, 0 CRC mismatches, `module_layout=0xa6405d15`.
- Runtime loading NOT TESTED.

## Result

**PARTIAL build quality review: static ELF audit done; duplicate exports and a RWE LOAD segment are recorded; runtime/build reproducibility not re-run.**
