# C43 — KernelSU vs stock-control section layout delta

**Target:** Samsung SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / ARM64 / Linux 4.19.191  
**Scope:** Read-only comparison of the two section-header listings in retained CI artifacts. No source changes, rebuild, or device operation.  
**Disposition:** Size and layout deltas measured; attribution to individual source changes remains open.

## 1. Evidence source and reproducibility

Compared these two files from the retained LLD validation artifacts:
- `vmlinux-section-headers.txt` — KernelSU-enabled build.
- `vmlinux-stock-baseline-section-headers.txt` — stock-config ABI control.

Both files were present with identical hashes across the four inspected archives:
- KernelSU section listing SHA-256: `9a473048b32768de63988530e6cccb4416a5a21739f58549c9681e766b9779d7`
- Stock-control section listing SHA-256: `b60b3a260f55d2a48160e642b5779723235f99d70da64b575343eba590ce56b2`

The four archives are repeated snapshots of the same two reports, not four independent builds. Each section table contains 49 entries.

## 2. Main executable and read-only sections

| Section | Stock-control size | KernelSU size | Delta |
|---|---:|---:|---:|
| `.head.text` | 0x40 (64 B) | 0x40 (64 B) | 0 |
| `.text` | 0x110CD58 (17,878,360 B) | 0x111CD98 (17,943,960 B) | +0x10040 (+65,600 B) |
| `.rodata` | 0x94C304 (9,749,252 B) | 0x966B84 (9,857,924 B) | +0x1A880 (+108,672 B) |

The `.text` virtual address is unchanged at `ffffff8008080800`. The `.rodata` virtual address moves from `ffffff8009190000` to `ffffff80091a0000`, a +0x10000 (65,536-byte) shift after alignment. Its file offset also shifts from `0x1120000` to `0x1130000`.

Section flags remain:
- `.head.text`: `AX` in both.
- `.text`: `WAX` in both.
- `.rodata`: `WAMS` in both.

## 3. Other notable deltas

| Section | Stock-control size | KernelSU size | Delta |
|---|---:|---:|---:|
| `.altinstr_replacement` | 157,776 B | 158,060 B | +284 B |
| `.init.text` | 531,860 B | 533,660 B | +1,800 B |
| `.exit.text` | 36,784 B | 37,872 B | +1,088 B |
| `.init.data` | 544,736 B | 562,208 B | +17,472 B |
| `.data` | 2,443,912 B | 2,444,840 B | +928 B |
| `__bug_table` | 122,520 B | 122,628 B | +108 B |

Debug and symbol tables also differ in size, including `.debug_info`, `.debug_loc`, `.debug_ranges`, `.symtab`, and `.strtab`. Those differences can affect the total ELF file layout without representing equivalent growth in the runtime kernel image.

## 4. Interpretation boundaries

1. The measured `.text` and `.rodata` growth is real in these two reports.
2. The section flags do not change between the stock-config control and KernelSU build.
3. The `.rodata` address moves by 64 KiB, consistent with placement/alignment after the larger preceding executable section; this is a layout observation, not proof of a security regression.
4. These reports do not identify which source files or symbols account for each size delta. The deltas cannot be attributed entirely to KernelSU without object-level or map-file evidence.
5. The stock-control is workflow-prepared, not a byte-for-byte pristine Samsung build.
6. No stock-control ELF program-header listing is present. Therefore the direct stock-versus-KernelSU `PT_LOAD` permission comparison remains unavailable.
7. No runtime page-table permissions were measured on the tablet.

## 5. C43 decision

**C43: PASS** for reproducible section-size, address, and flag comparison.  
**PARTIAL** for explaining the origin of the size growth.  
**OPEN** for direct ELF `PT_LOAD` comparison and runtime memory permissions.

The measured deltas do not justify changing linker flags or source code. No changes were made to the build.

**Overall project: HOLD / NO-GO for installation.** No boot-image installation, flashing, partition modification, verification bypass, or device-side experiment is proposed or authorized.

## 6. Next evidence target

To attribute the growth, the next useful evidence is a preserved linker map and per-object size report from the same controlled build pair, or equivalent symbol/object-level size listings. Without those, source attribution would be speculation.
