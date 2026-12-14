# C42 — Stock / KernelSU section-permission parity

**Target:** Samsung SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / ARM64 / Linux 4.19.191  
**Scope:** Read-only forensic comparison of retained CI archives. No source changes, no rebuild, and no device operation.  
**Disposition:** Stock-control and KernelSU section-header evidence now shows matching WAX / WAMS section flags. Direct PT_LOAD comparison remains unavailable.

## 1. Artifacts inspected

Four retained GitHub Actions artifacts from the LLD validation workflow were downloaded and inspected:

| Artifact ID | Run ID | Artifact ZIP SHA-256 |
|---|---:|---|
| 16000666249 | 47676527213 | `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927` |
| 15997043844 | 47666649017 | `62cc5f24dd127256a39096dd327da6defb4f6dbb82994b054fc3962496b6b63e` |
| 15996580234 | 47666122357 | `bc9c55a57068c1fa13c31ac61530de3d1dfaa51f84f3b5641404987159868f4e` |
| 15993974464 | 47662096402 | `a92d6b7cfb1eddc8644309b9ce01c41f3179f3504ddbf2cc2dcedb2dd0e11a49` |

The four ZIPs contain identical hashes for the key comparison files:
- KernelSU `vmlinux-program-headers.txt`: `7f45ee75c51e1fc4e2ab4ae7cb1437ff453fbf0fd9def2032bab88c25e3144ba`
- Stock-control `vmlinux-stock-baseline-section-headers.txt`: `b60b3a260f55d2a48160e642b5779723235f99d70da64b575343eba590ce56b2`
- KernelSU `vmlinux-section-headers.txt`: `9a473048b32768de63988530e6cccb4416a5a21739f58549c9681e766b9779d7`
- ARM64 `runtime-ro-check.txt`: `bea7d6209a8e33f95c3300c86dbe15523c6bdb3a9c8f18d6220970cfebcd0de5`

These are repeated snapshots of the same evidence, not four independent builds or four independent confirmations.

## 2. New stock-control comparison

The stock-control section-header listing reports:
- `.head.text`: `AX`
- `.text`: `WAX`
- `.rodata`: `WAMS`

The KernelSU section-header listing reports the same flags for those sections:
- `.head.text`: `AX`
- `.text`: `WAX`
- `.rodata`: `WAMS`

In particular, the stock-control `.text` section already carries the section-level `WAX` flags. The KernelSU build's `.text` section also carries `WAX`. The two section tables contain 49 section headers each; section sizes and subsequent addresses differ, as expected from the changed image contents.

This is important new evidence: the section-level writable+executable attribute is present in the stock-config control too. It is not unique to the KernelSU section table.

## 3. What this does and does not prove

The KernelSU ELF program-header report continues to show an RWE `PT_LOAD` containing `.head.text` / `.text`.

However:
- The stock-control artifact has section headers, but no stock-control `vmlinux` and no stock-control program-header listing.
- Section flags (`WAX`) are not the same object as ELF program-header flags (`RWE`).
- Therefore this comparison does not directly prove that the stock-control ELF also had an RWE `PT_LOAD`.
- It does show that the underlying section-level WAX attribute predates the KernelSU-enabled output in this workflow's stock-config control.
- The stock control is workflow-prepared, not a byte-for-byte pristine Samsung source build.

The source-level ARM64 audit also records:
- `kernel_init()` calls `mark_readonly()` after `free_initmem()`;
- `mark_rodata_ro()` remaps `.rodata` with `PAGE_KERNEL_RO`;
- `rodata_enabled` defaults to true under strict kernel RWX.

These are source-level checks, not runtime page-table measurements on the tablet. They do not prove the entire RWE LOAD mapping becomes non-writable after initialization.

## 4. Evidence matrix

| Question | C42 result |
|---|---|
| Does KernelSU ELF contain an RWE PT_LOAD? | CONFIRMED |
| Does stock-control `.text` have WAX section flags? | CONFIRMED |
| Does KernelSU `.text` have WAX section flags? | CONFIRMED |
| Do the compared `.text` / `.rodata` section flags match? | YES |
| Is the WAX section attribute unique to KernelSU? | NO, not in this stock-config control |
| Does stock-control ELF have an RWE PT_LOAD? | UNKNOWN; no stock PHDR evidence |
| Is the RWE PT_LOAD a KernelSU-introduced regression? | NOT ESTABLISHED |
| Are runtime page permissions measured? | NO |

## 5. C42 decision

**C42: PASS** for recovery and comparison of stock-control versus KernelSU section-header flags.  
**PARTIAL** for RWE root-cause classification: the section-level WAX attribute is shared with the stock-config control, but the missing stock PT_LOAD evidence prevents a direct segment-level conclusion.

This materially narrows the concern: RWE is not simply explained as a newly introduced section-level WAX property from KernelSU. It does not certify the ELF segment as harmless or prove runtime memory protection.

No linker flags, linker scripts, kernel source, build workflow, or device state are changed.

**Overall project: HOLD / NO-GO for installation.** No boot-image installation, flashing, partition modification, verification bypass, or device-side experiment is proposed or authorized.

## 6. Next evidence target

Only a stock-control `vmlinux` or its `readelf -lW` program-header output from the same controlled build can close the direct PT_LOAD comparison. If no such artifact exists, the segment-level regression question must remain UNKNOWN rather than being inferred from section flags.
