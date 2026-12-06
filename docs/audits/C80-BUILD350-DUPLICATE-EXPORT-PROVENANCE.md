# C80 — Build #350 duplicate-export warning provenance

Date: 2026-12-06  
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4  
Source artifact: Build #350, run `47676527213`, artifact ID `16000666249`  
Artifact ZIP SHA-256: `f6ef08d8b7cb4d1c3ff91141c099cf9f10c3af485c0a2ad9629c089e44eb6927`  
Scope: read-only analysis of duplicate-export warnings and provider metadata in the archived compile artifact. No source/config changes, module loading, device access, or packaging.

## Result

**C80: PASS — all three duplicate-export warnings are reproducible from the archived provider audit; each symbol appears in both `vmlinux` and an MT6359-named module, with matching CRC values.**

This is a symbol-provider inventory, not proof that loading either module would succeed or fail. The exact target DTB evidence in C79 does not show the corresponding MT6359 compatible nodes, and C75/C79 keep these MT6359 modules outside the audited stock target module set. Therefore these modules remain excluded from target stock-matched claims regardless of the matching CRCs.

## Evidence file identity

| Artifact member | SHA-256 |
|---|---|
| `duplicate-export-warnings.txt` | `4c634c3f51840cb41ae10922240439f5cd60ecde459428a10590eb5307fee309` |
| `duplicate-export-provider-audit.txt` | `2ac55b0da3e306e66247e13c7e6a01228cc8f585526ff51e6101e074b655190d` |
| `duplicate-export-module-symbols.txt` | `7fea40154708430022355a38171e6320e794d5ebb3c34718b571a5e1810a9f27` |

## Duplicate provider matrix

| Symbol | Provider 1 | Provider 2 | CRC in both providers |
|---|---|---|---|
| `tpd_get_boot_mode` | `vmlinux` | `mt6359_battery.ko` | `0x9a80b8a9` |
| `accdet_read_audio_res` | `vmlinux` | `mt6359-accdet.ko` | `0x3746acd8` |
| `accdet_late_init` | `vmlinux` | `mt6359-accdet.ko` | `0x80c9cb7b` |

The provider audit records a global symbol-table entry and a module-local symbol-table entry for each pair. The module metadata's MODPOST warning file reports each symbol as exported twice, with the previous export in `vmlinux`.

## Interpretation

- Matching CRCs show that the two export records have matching symbol version CRC values. They do not prove that the implementations are byte-identical or semantically interchangeable.
- The warning is a real compile-time duplicate-export finding and should remain visible in release documentation.
- A successful link/build does not establish that the module loader will accept both providers or that symbol resolution is safe in the target runtime.
- The two modules are MT6359-named compile outputs explained by the downstream Kconfig defaults in C71.
- C79 identifies MT6357 gauge and ACCDET compatibles in the archived target DTB, not the MT6359 compatible strings exposed by these outputs.
- C75/C79 establish that these MT6359 modules are not members of the audited stock vendor module set.

## Disposition

Do not load, package, or recommend either MT6359 module for the target based on this artifact. Do not remove exports or change Kconfig based only on the duplicate warning; that would require a separately controlled source/config/build review and target-specific justification.

**C80: PASS — duplicate-export provenance and CRC parity recorded.**  
**Runtime module-loader behavior: NOT TESTED.**  
**Overall project: HOLD / NO-GO — DO NOT FLASH.**
