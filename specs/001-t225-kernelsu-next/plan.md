# Implementation Plan — T225 KernelSU Next

Status: **HOLD — static audit in progress; no device test authorized by this plan.**

## Goal
Reach an evidence-backed decision on whether the SM-T225 / T225XXSBEYE4 KernelSU Next build is suitable for a later owner-controlled validation. Do not equate compilation or structural repacking with bootability.

## Phase 1 — Freeze and identify inputs
- Pin the Samsung OSRC base and T225 BEYE4 delta archive hashes.
- Pin KernelSU Next commit, Manager/UAPI target, Clang and linker versions.
- Record exact source branch/commit and all artifact SHA-256 values.
- Reject mixed firmware revisions and unverified inputs.

## Phase 2 — Kernel and vendor compatibility
- Compare final .config byte-for-byte with the stock-derived KSU config snapshot.
- Verify module_layout CRC and relevant exported symbol/type data.
- Verify KSU UAPI 5, public feature IDs, hook configuration and absence of UAPI-6-only preinit support.
- Preserve stock DTB/DTBO roles, vendor ABI, scheduler, frequency, thermal and memory policy.
- Review warnings and known duplicate exports against the clean stock baseline; do not make speculative driver changes.

## Phase 3 — Boot image structural audit
- Use the exact pinned BEYE4 stock boot.img and dtbo.img.
- Verify Android boot header, component bounds, original boot ID, ramdisk and base-DTB preservation.
- Verify the compiled overlay against the intended stock DTBO entry; never substitute an overlay for the base DTB.
- Check compressed kernel size and all component offsets against stock limits.
- Treat any structurally repacked output as analysis-only.

## Phase 4 — AVB and firmware trust audit
- Verify stock vbmeta signatures and descriptor structure, plus each chained partition and rollback-index location.
- Verify the stock boot descriptor against the exact stock boot image.
- Compare any modified candidate against the stock descriptor; record mismatches as a hard release blocker.
- Do not disable verification, bypass rollback protection, fabricate OEM signatures, or claim Samsung authentication.
- A stock AVB digest mismatch proves the candidate is not Samsung-authenticated; it does not, by itself, prove an unlocked bootloader will refuse it. The device was historically reported as Orange/unlocked, but the exact BEYE4 acceptance policy is still unverified. Do not infer acceptance from the Orange state alone.
- If no supported unlocked-device boot path and verified recovery route can be established, stop the custom-kernel release path and retain stock firmware.

## Phase 5 — Device validation gate
- This phase is separate from CI and is not authorized by compile success.
- Before any owner-controlled test, require a verified stock recovery route, matching complete firmware set, exact device/firmware identity, and a reviewed risk checklist.
- No flashing, unlocking, wiping, or device operation is performed by CI.
- Record boot, recovery, thermal, charging, touch, storage, radio, suspend/resume, and KernelSU runtime results only after an independently approved test.

## Release decision
Release status remains **HOLD** until every static gate is PASS and the device validation gate is separately completed. If Samsung-authenticated boot cannot be retained or a trusted device-supported development path is not established, do not release the modified image as safe or flash-ready.
