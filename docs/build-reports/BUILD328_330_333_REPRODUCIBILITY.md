# SM-T225 BEYE4 — repeat-build comparison for #328, #330, and #333

Date: 2026-12-06  
Branch: `work/t225-beye4-lld-validation`

## Compared artifacts

| Build | Artifact ID | Artifact size | Artifact ZIP SHA-256 |
|---|---:|---:|---|
| #328 | 15977814790 | 46,942,312 bytes | `839dd872ffa9d8eccdfbc4887d8cc7e64caaa4c01e0e4de442db8ed5767d2f1d` |
| #330 | 15980471267 | 46,944,230 bytes | `4d88e2b420bd9482f01b8d85b99034c2449d4ea0e087ccc8ec59a753b215a0cd` |
| #333 | 15983764441 | 46,948,288 bytes | `7060e521aef586fb7f300fc383c39c67f760f9f160419a5e63bb611d55c95151` |

All three ZIP archives passed local ZIP integrity testing.

## Cross-build comparison

The three archives share 200 paths. Of those, **193 files are byte-identical across all three builds** and seven evidence/log files differ.

The following primary build outputs are byte-identical across #328, #330, and #333:

| Output | SHA-256 |
|---|---|
| Kernel `Image.gz` | `daca987d27c8aa788a42b500184a389907c7daddf055aa8d6ff082fed930c8b9` |
| Target DTB | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |
| KernelSU `Module.symvers` | `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b` |
| Stock-control `Module.symvers` | identical file bytes across all three |
| `System.map` | `4c252ea45906e64c8d5321aaf84ce7ab803eb56e0686162e41364df350950b61` |
| Compiled target DTBO decompilation | identical `target-dtbo.dts` bytes |
| Kernel configs | identical `kernel-config`, `kernel-config-ksu`, and `kernel-config-stock-baseline` |
| Module type evidence | identical stock and KernelSU `module_layout` symtypes |
| Archived modules | all nine common module files are byte-identical |

The seven differing common files are evidence or build-log outputs, not the kernel image, DTB, symbol tables, configs, or archived modules:

- `arm64-memory-audit/SHA256SUMS`
- `arm64-memory-audit/source-audit.txt`
- `kernel-build.log`
- `kernel-size-breakdown.txt`
- `linker-pmic-source-audit.txt`
- `stock-baseline-build.log`
- `stock-kernel-size-breakdown.txt`

The ZIP archives themselves are not byte-identical because the artifacts contain different evidence/log files and have different overall contents.

## Reproducibility conclusion

**PASS — repeat-build identity for the compared primary outputs across #328, #330, and #333.**

The identical `Image.gz`, target DTB, Module.symvers, System.map, configs, symtypes, and nine archived modules provide strong evidence that these primary outputs remained stable across the three successful runs.

**Not established:** complete bit-for-bit reproducibility of every artifact file, the full unarchived `vmlinux` file across all three runs, or equivalence to an independently reproduced pristine Samsung build. The full `vmlinux` is not present as a comparable file in all three downloaded artifacts. The differing source-audit and build-log files remain evidence-output differences whose causes are not fully attributed here.

## Readiness boundary

This is an offline artifact comparison only. It does not establish successful boot, KernelSU runtime operation, DTBO application against the exact tablet base DTB, peripheral operation, or installation/recovery readiness.
