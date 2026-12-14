# C17 — Consolidated static-audit closure and evidence gate

Date: 2026-12-14
Target: Samsung Galaxy Tab A7 Lite LTE SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / Linux 4.19.191.
Base: C16 commit `49029616107531d6962d9abfcbfa3b01716fb483`.
Branch: `audit/c17-static-audit-final-gate`.

## 1. Purpose

C17 consolidates the C10–C16 evidence chain and the earlier C93/C102 gates. It identifies which questions are answered by static evidence, which remain unresolved, and which cannot be closed by another documentation-only pass.

This is a read-only report. It does not alter source, config, workflows, firmware, boot images, partitions, or device state. No build, package, boot, recovery, or runtime test is performed.

## 2. Important correction: compat coverage is hook-mode dependent

The C102 report on branch `audit/c102-opencode-vfs` adds an important distinction to C15:

- Project build uses `CONFIG_KSU_MANUAL_HOOK=y`. In this manual integration, `newfstatat` receives `ksu_handle_stat`; `newfstat/fstat` and conditional `fstat64` receive return-side stat-buffer adjustment hooks.
- The manual integration does not add entry-time path rewrite calls to `stat64`, `lstat64`, or `fstatat64`.
- Pinned KernelSU Next's separate tracepoint hook manager can call `ksu_handle_stat` for `__NR_fstatat64` if that macro is defined in the compiled target. The syscall-table-hook source reviewed in C102 did not show a corresponding `fstatat64` wrapper.
- Pinned KernelSU Next has no separate `ksu_handle_stat64` or `ksu_handle_lstat64` path handler in the files inspected by C102.
- C102's own limitation is explicit: the exact assembled T225 source was not extracted/opened in that session; some syscall table mapping was based on a public Samsung 4.19 reference mirror.

Therefore C15's manual-hook limitation remains valid, but it must not be generalized to every KernelSU hook backend. The exact T225 compat table and runtime behavior remain unresolved. No hook patch is proposed.

## 3. Consolidated gate matrix

| Gate | Current evidence | Status |
|---|---|---|
| Device identity and firmware | Live read-only properties: SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765; tablet has no root | PASS for identity only |
| Bootloader/Verified Boot state | Live properties reported orange and flash-locked 0 | PASS for reported state only; not candidate acceptance |
| AP internal integrity | TAR.MD5 internal consistency and local measurements recorded; C13 raw hash stdout not preserved for independent replay | PARTIAL |
| Samsung AP/BL/CP/CSC authenticity | No authoritative Samsung trust source/checksum chain established | UNKNOWN |
| CSC/package mapping | Live SKZ vs OXM/EUR_OPEN labels; mapping not proven | UNKNOWN |
| PIT | Historical 7,932-byte extraction/hash and 56-entry count reported; full independently saved entry table absent | PARTIAL |
| Stock boot/recovery inventory | AP members and section boundaries inventoried; recovery AVB descriptor matches covered prefix | PASS for inventory/self-consistency only |
| Modified-image AVB acceptance | No Samsung OEM trust anchor or device-confirmed candidate acceptance | BLOCKED |
| `vbmeta_vendor` | Node/PIT presence reported; payload and chain not inspected | UNKNOWN |
| DTBO table/payload | Standard table parsed; CI payload byte-identical to AP payload | PASS for payload identity |
| DTBO SignerVer02 trailer | Proprietary trailer structure partially mapped; cryptographic verification unresolved | BLOCKED |
| DTBO selection for SKZ | EUR OPEN compatible string present; Samsung selection rule unknown | BLOCKED |
| Kernel source/build pin | Pinned source, toolchain, compile-only output and run records inspected | PASS within recorded compile scope |
| Kernel config | Six KSU deltas relative to generated stock control plus one RELR delta vs original stock config | PARTIAL; exact comparisons reconciled |
| Module ABI | Static module/version/CRC checks recorded; no module loading test | PASS static only |
| KernelSU UAPI | Driver/manager UAPI 5 match in archived metadata | PASS static only |
| Manager handshake | No exact manager acceptance proof or tablet handshake | NOT TESTED |
| ARM32 compat hooks | Manual-hook coverage incomplete for legacy path-stat family; exact T225/runtime coverage not established | OPEN |
| ELF RWE segment | RWE LOAD segment confirmed; runtime page permissions and stock-vs-KSU PHDR comparison unavailable | OPEN |
| Duplicate exports | Three warnings; matching CRCs/provider records; runtime effect unknown | WARNING |
| KernelSU boot/runtime | No tablet KernelSU startup, root grant, SELinux, manager handshake, or module-load test | NOT TESTED |
| Recovery/restore route | Stock recovery inventory and PIT geometry only; no tested restore on exact tablet | BLOCKED |
| Peripheral behavior | No candidate kernel boot/peripheral tests | NOT TESTED |

## 4. What is actually established

1. The target tablet's live software identity is consistent with the recorded T225XXSBEYE4 build and SKZ CSC.
2. The tablet is currently unrooted; the C12 data came from ordinary, non-rooted Termux access. No root-only read is implied by this report.
3. The stock AP and its boot/recovery payloads have extensive internal structural and hash evidence. This does not authenticate the AP as an OEM-trusted Samsung release.
4. The pinned KernelSU Next source and project adaptations have static/source/workflow evidence, and a compile-only build completed successfully.
5. The manager/driver UAPI values match at 5. Build-number metadata 33327 vs 33355 is not, by itself, proof of rejection.
6. The original-stock-to-generated-KernelSU config comparison has seven differences: six KSU options plus `CONFIG_TOOLS_SUPPORT_RELR`. The latter was traced to tool resolution in `olddefconfig` by a separate controlled configuration experiment; no full kernel build with the alternate RELR tool tuple was established.
7. The archived ELF contains an RWE LOAD segment. Neither runtime writable-executable mapping nor regression attribution is established.
8. The recovery gate remains open even though the stock recovery image and partition geometry were inventoried.

## 5. Evidence ceiling — why another static-only C pass cannot close the project

The remaining blockers require new evidence of a different kind, not more restatement:

- Firmware authenticity requires a trusted Samsung source or authenticated provenance, not another local hash of the same files.
- OEM AVB trust requires the relevant trusted key/chain/device acceptance evidence; an embedded-key signature that verifies against its own embedded key proves internal consistency only.
- DTBO selection/signature requires authoritative SignerVer02 interpretation or device/vendor selection evidence.
- Exact compat closure requires the exact assembled source and generated syscall tables or a validated preserved source artifact, followed by a bounded source-level test plan.
- RWE closure requires preserved memory-audit output, matching stock-control PHDRs, exact linker inputs, and runtime protection evidence if the question is runtime mapping.
- Manager compatibility requires the exact acceptance contract or an authorized runtime handshake.
- Restore readiness requires an independently reviewed, exact-device recovery route and a successful stock restoration exercise. This is not established by a stock recovery file or partition size.
- KernelSU runtime and peripheral compatibility require a candidate actually running on the target device; compile-only evidence cannot substitute.

No additional C-number report can honestly turn these unknowns into PASS without those inputs. A future stage should be opened only when new evidence becomes available and should target the specific blocker, not rerun already-completed static checks.

## 6. Project decision

**STATIC AUDIT: CLOSED TO THE CURRENT EVIDENCE CEILING.**

**DEVICE COMPATIBILITY: NOT ESTABLISHED.**

**INSTALLATION / BOOT / FLASH READINESS: NO-GO.**

Overall status remains **HOLD**. This report does not authorize creating a boot image or flash package, changing the bootloader, bypassing AVB, writing partitions, or attempting a modified boot.

## 7. Source trail

- C13.1 firmware provenance and trust corrections.
- C14 KernelSU Next pinned-source/build review.
- C15 compat, manager metadata, and linker review.
- C16 RELR/config and linker evidence reconciliation.
- C93 exact-device recovery-path evidence gate.
- C102 exact T225 VFS/compat hook audit (with its explicit exact-source limitation).
- C94/C95 controlled RELR olddefconfig experiment.
- C96/C97 original-stock/generated-KernelSU config reconciliation.
- Archived compile evidence: Actions run 47676527213.

The above are historical evidence reports; their limitations remain in force unless a later report explicitly closes them with new, independently verifiable evidence.
