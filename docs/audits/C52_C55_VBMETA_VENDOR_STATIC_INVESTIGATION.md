# C52–C55 — Static AVB / vbmeta_vendor Investigation

Date: 2026-12-15
Target: Samsung SM-T225 / gta7lite / T225XXSBEYE4 / CSC SKZ
Scope: Repository, firmware metadata, kernel configuration, and public documentation/source review only. No device partition access or modification.

## Executive result

The available evidence does not establish how the exact Samsung SM-T225 bootloader handles the physical `vbmeta_vendor` partition.

The user's captured `avbtool info_image` outputs for stock `vbmeta.img` and `vbmeta_system.img` show Chain Partition descriptors for `prism` and `optics`, and no Chain Partition descriptor named `vbmeta_vendor`. Both images contain hashtree descriptors for `odm`, `product`, `system`, `system_ext`, and `vendor`.

The exact stock kernel configuration contains `CONFIG_MTK_AVB20_SUPPORT=y`. This is evidence that the kernel configuration enables a MediaTek AVB 2.0 support option; it is not evidence of the bootloader's partition traversal, trust-chain policy, or runtime use of `vbmeta_vendor`.

The PIT confirms that a physical `vbmeta_vendor` partition exists and has 65,536-byte capacity. Its payload and descriptor table remain unavailable.

Disposition remains **HOLD / NO-GO**.

## C52 — Exact-repository source/configuration search

A targeted GitHub code search was performed in `inzaahop-dot/gta7lite-kernel-ksunext` for:
- `vbmeta_vendor`
- `androidboot vbmeta_vendor`
- `CHAIN_PARTITION`
- `avb_slot_verify`
- `avb_custom`
- `libavb`
- `verify_vbmeta`
- `MTK_AVB20_SUPPORT`
- `avb20`
- `bootloader avb`

Findings:
1. No tracked implementation of AVB bootloader verification or libavb integration was found by these searches.
2. No source-level `CHAIN_PARTITION` descriptor definition or `vbmeta_vendor` bootloader handler was found.
3. The exact stock config file `T225-stock-config.txt` contains `CONFIG_MTK_AVB20_SUPPORT=y`.
4. The same config also contains `CONFIG_DM_VERITY_AVB=y` and `CONFIG_DM_VERITY=y` (kernel-side dm-verity integration).
5. These are configuration indicators, not proof of how LK/boot ROM reads metadata partitions. AVB verification is normally performed by earlier boot-chain firmware, not inferred solely from Linux kernel config.

Config source: `T225-stock-config.txt`, repository revision `64c26bdef2c35ce70ca188d44f75492db47ec5bd`, blob SHA `e53c52616c53a290053bf38a0f631e7a2522ec1e`.

Result: **PARTIAL** — config option confirmed; exact bootloader implementation not present in the repository evidence searched.

## C53 — AVB descriptor semantics and public reference comparison

AOSP's AVB 2.0 documentation distinguishes:
- Hash descriptors, which authenticate a named image by digest.
- Hashtree descriptors, which carry dm-verity metadata such as root digest, salt, and offsets.
- Chain Partition descriptors, which delegate verification authority to a named partition and carry the trusted public key and rollback-index location.

AOSP also documents that a device may use `vbmeta_system`, `vbmeta_vendor`, both, or neither; the existence of a physical partition name alone does not establish that it is part of an active AVB chain.

References:
- AOSP AVB 2.0 README: https://android.googlesource.com/platform/external/avb/+/android11-release/README.md
- AOSP dynamic-partition AVB configuration guidance: https://source.android.com/docs/core/ota/dynamic_partitions/implement

Applied to this device's captured output:
- `vendor` appears as a Hashtree descriptor in the supplied `vbmeta.img` and `vbmeta_system.img` output.
- `vendor` as a hashtree name is not equivalent to a chain descriptor named `vbmeta_vendor`.
- Neither captured image reports a chain descriptor named `vbmeta_vendor`.
- The two chain descriptors actually reported by `vbmeta.img` are `prism` and `optics`.

Result: **PASS** for descriptor classification; **UNKNOWN** for the exact device-specific trust graph beyond the two captured images.

## C54 — MediaTek LK source comparison (non-device-specific)

A public community repository for an MT6765 LK port contains an AVB 2.0 boot-verification source file:
https://github.com/DavidBuchanan314/lk-mt6765/blob/main/lk/platform/common/boot/avb20/load_vfy_boot.c

The visible source includes libavb interfaces such as `avb_slot_verify` and declares boot and recovery partition lists in that file. This demonstrates that an MT6765-family LK codebase can integrate AVB 2.0 verification.

Critical scope limitation:
- This is not authenticated Samsung SM-T225 BEYE4 bootloader source.
- It is a community repository, not a verified match for this tablet's shipped LK binary.
- Its boot/recovery lists cannot be transferred to the Samsung device as proof.
- No conclusion about the SM-T225's `vbmeta_vendor` handling is drawn from it.

Result: **REFERENCE ONLY** — useful architectural context, not device-specific evidence.

## C55 — Physical partition, firmware package, and evidence-boundary reconciliation

Previously audited exact PIT:
- File: `GTA7LITE_EUR_OPEN.pit`
- Size: 7,932 bytes
- SHA-256: `2614a3eddc2f46e45268d75319178fd1924d898a1074868fd4682954d0fa86e1`
- Entry count: 56
- `vbmeta_vendor`: partition ID 41, start LBA 1,309,008, 128 sectors, 512-byte sectors, capacity 65,536 bytes.

Previously supplied archive inventory:
- No separate `vbmeta_vendor.img` was found in AP, BL, CP, CSC, or HOME_CSC.
- The absence of a separate archive member does not prove that the physical partition is blank or unused.
- The actual raw `vbmeta_vendor` partition payload has not been preserved or parsed.
- The current evidence does not identify a chain descriptor or key/rollback metadata for that physical partition.

Result:
- Physical partition existence and capacity: **PASS**.
- Payload, signature, descriptor table, rollback index, and bootloader use: **UNKNOWN**.

## Combined evidence matrix

| Question | Result |
|---|---|
| Does the PIT contain `vbmeta_vendor`? | YES, 64 KiB |
| Is a separate `vbmeta_vendor.img` present in the examined firmware archives? | NOT FOUND |
| Does captured `vbmeta.img` declare a chain to `vbmeta_vendor`? | NO |
| Does captured `vbmeta_system.img` declare a chain to `vbmeta_vendor`? | NO |
| Is `vendor` present as a hashtree descriptor? | YES |
| Does stock kernel config enable `CONFIG_MTK_AVB20_SUPPORT`? | YES |
| Is exact Samsung LK/bootloader source available in this repository evidence? | NO |
| Is actual `vbmeta_vendor` payload available? | NO |
| Is exact bootloader policy for this partition established? | NO |

## What remains unresolved

To close the AVB trust graph, evidence would need to identify the actual contents and verification role of the physical `vbmeta_vendor` partition, or provide exact Samsung bootloader source/documentation describing its policy. The present user environment does not provide a verified, non-invasive source for that information. This audit therefore does not request privileged partition reads or device changes.

The generic AOSP and community MediaTek references cannot substitute for Samsung-specific evidence.

## Safety and release disposition

No root access was requested. No tablet partition was read or written. No boot image or vbmeta image was generated or modified. No signature bypass, flashing, or installation was attempted.

AVB trust-chain closure: **BLOCKED / UNKNOWN**.
Candidate boot acceptance: **BLOCKED**.
Recovery readiness: **NOT VALIDATED**.
Overall project: **HOLD / NO-GO**.
