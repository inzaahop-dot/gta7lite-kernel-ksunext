# C13 — Final report (deep static compatibility & firmware trust audit)

Date: 2026-12-14
Base commit: `1475147937fbd005848111f3408545d3229a3092`
Branch: `audit/c13-firmware-trust-audit`
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / gta7litexx.

## Scope

Read-only continuation of the C10/C11/C12 evidence chain. No flashing, no Odin, no partition/PIT writes, no bootloader changes, no AVB bypass, no boot.img creation, no flashable ZIP, no new kernel build. All firmware files treated as immutable evidence.

## Report index

| Report | Status summary |
|---|---|
| C13_VBMETA_VENDOR_REPORT.md | PARTIAL (live node reported; PIT entry reported; actual payload, signature, chain UNKNOWN) |
| C13_PIT_PARTITION_AUDIT.md | PARTIAL (C13-reported PIT extraction/hash; C13.1 reproduction BLOCKED; complete entry-table dump remains incomplete) |
| C13_SIGNERVER02_RESEARCH_REPORT.md | PARTIAL (DTBO payload identity PASS; signature/selection BLOCKED; public documentation status UNKNOWN because search was unavailable) |
| C13_FIRMWARE_PROVENANCE_REPORT.md | PARTIAL (C13 historical hash measurements reported; C13.1 reproduction BLOCKED; AP basename does not encode SKZ; Samsung authenticity UNKNOWN) |
| C13_AVB_TRUST_CHAIN_REPORT.md | A: PASS (internal self-consistency); B: BLOCKED (no Samsung OEM trust anchor); C: NOT ESTABLISHED (device acceptance insufficient); D: BLOCKED (no tested restore route) |
| C13_KERNELSU_BUILD_QUALITY_REPORT.md | PARTIAL (pin/UAPI patch/toolchain/config/output hashes/symbol checks PASS; duplicate exports and RWE LOAD recorded as warnings; runtime NOT TESTED) |
| C13_RESTORE_READINESS_REPORT.md | PARTIAL (C13-reported local AP/BL/CP/CSC/PIT inventory and hash measurements); BLOCKED (restore route and exact restore exercise) |
| C13_FINAL_REPORT.md | this report |

## Gate summary

| Gate | Status | Basis |
|---|---|---|
| AP identity | PARTIAL (C13-reported measurement) | C13 report records size 5,915,494,525 B and SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`; history confirms local hashing was launched, but raw stdout is not archived and C13.1 could not reproduce it. Previously recorded TAR.MD5 internal consistency is not Samsung authenticity. |
| AP authenticity | UNKNOWN | No authoritative Samsung source/checksum was available to establish provenance; C13 local SHA-256 does not prove authenticity. |
| Live identity vs static | PASS | Live model/device/product/build/fingerprint match C9/C10 ext4 readback exactly; kernel release string matches stock/CI release (string-level only) |
| CSC identity / package mapping | PARTIAL | Supplied live record reports CSC SKZ; the AP basename does not contain SKZ. The parent-directory label contains SKZ, while CSC archive/PIT names contain OXM/EUR OPEN tokens; package-to-live-CSC mapping is unproven. |
| DTBO payload identity | PASS | Sole entry byte-identical to CI overlay (`6356171b…b3e31`) |
| DTBO trailer signature / selection | BLOCKED | Signature unvalidated (all RSA candidates failed); no selection rule; search for public SignerVer02 spec unavailable |
| AVB internal consistency | PASS | vbmeta header hashes, RSA-4096 (embedded key), boot/recovery salted hashes, five dm-verity roots MATCH |
| AVB OEM trust anchor | BLOCKED | No Samsung OEM cert/chain or device key-hash record |
| `vbmeta_vendor` | UNKNOWN (existence PASS) | Live node and PIT entry recorded; payload/signature/descriptors/chain not available; no `vbmeta_vendor.img` in AP; no AVB descriptor named `vbmeta_vendor` |
| PIT geometry | PARTIAL | C13 execution record reports extraction/hash of the CSC PIT stream (7,932 B, SHA-256 `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`); 56 entries is a reported count only and the complete independent entry-table dump remains incomplete |
| Kernel build quality | PARTIAL | Pin, UAPI-5 patch, toolchain, Image.gz/DTBO/Module.symvers hashes, config parity, symbol CRCs confirmed; 3 duplicate exports and 1 RWE LOAD segment recorded; runtime NOT TESTED |
| Restore readiness | BLOCKED | Stock recovery inventory and AVB-prefix consistency only; AP/BL/CP/CSC/PIT local files present, but no restore exercise or Download Mode session |

## Unresolved blockers (consolidated)

1. AP/BL/CP/CSC Samsung authenticity UNKNOWN (no authoritative Samsung source/checksum available).
2. Package-to-live-CSC mapping and package-level restore matching remain unverified.
3. SignerVer02 format availability is UNKNOWN (public search unavailable); trailer signature and DTBO selection (SKZ/EUR rule) remain unresolved.
4. AVB OEM trust anchor; modified-boot acceptance on the specific tablet (C12 live values are a PARTIAL unlocked-state indication only).
5. `vbmeta_vendor` actual partition payload, signature and chain role UNKNOWN; complete independent PIT entry-table dump.
6. Live partition contents/sizes (no sysfs access).
7. Runtime: module loading, KernelSU manager operation, custom-kernel boot, recovery exercise.

## Explicit non-conclusions

- Kernel release string match does not prove boot compatibility.
- Absence of root does not prove incompatibility.
- Static ABI parity does not prove runtime module loading.
- Partition presence does not prove AP-identical contents.
- `orange` + `flash.locked=0` does not prove modified-image acceptance.
- No `READY TO FLASH` label is assigned.

**Final decision: HOLD.**

## C13.1 correction note

C13's execution history confirms that local hashing was launched for AP, BL, CP, CSC, and HOME_CSC; the recorded sizes and SHA-256 values are retained as measurements reported from that execution. Raw command output was not retained in the repository, and the supplied device-storage path is unavailable in C13.1; independent reproduction is BLOCKED. This corrects the older decision text that said BL/CP/CSC were inaccessible, without promoting reported local hashes to Samsung authenticity (UNKNOWN) or restore verification.

The AP basename does not contain `SKZ`; that token occurs in the parent directory name. The supplied live CSC is `SKZ`; CSC archive and PIT names contain `OXM`/`EUR_OPEN` labels, whose relationship to that live CSC remains unproven. PIT geometry remains PARTIAL: 56 entries is retained as a reported count, not a complete independent parse. SignerVer02 search unavailability is not evidence that no public specification exists; failed RSA candidates do not prove corruption. `vbmeta_vendor` node/PIT naming is reported, while its actual payload, signature, and chain relationship remain UNKNOWN.

## Метод проверки
Сводка статусов из всех C13-отчётов; без новых вычислений.

## Ограничения
Итоговая сводка; без новых вычислений; решение HOLD.

## Оставшиеся вопросы
Все перечисленные блокеры закрыты?

## Verified facts

- All figures in the C13 gate summary are carried from the referenced C10/C11/C12 reports; no new computation was performed in this audit.
