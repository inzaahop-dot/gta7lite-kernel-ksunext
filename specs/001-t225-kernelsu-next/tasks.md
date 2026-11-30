# Tasks — T225 KernelSU Next

Status values: PASS, FAIL, BLOCKED, NOT RUN, REVIEW.

## A. Source and build provenance
- [x] A001 Verify pinned Samsung OSRC archive SHA-256 values in CI. — PASS in run #175.
- [x] A002 Record KernelSU Next source pin and toolchain. — PASS in run #175.
- [x] A003 Record final build artifact hashes and manifest. — PASS in run #175.
- [ ] A004 Reconcile run #175 evidence with the exact current release branch/commit. — BLOCKED pending branch/release freeze.

## B. Kernel / ABI / UAPI
- [x] B001 Compare final .config with stock-derived KSU config. — PASS, byte-identical.
- [x] B002 Verify module_layout CRC against stock vendor CRC 0xa6405d15. — PASS.
- [x] B003 Verify KSU Manager/UAPI 5 compatibility and public feature IDs. — PASS in CI checks.
- [x] B004 Confirm UAPI-6 preinit subsystem is not compiled into the UAPI-5 build. — PASS.
- [x] B005 Confirm seccomp struct layout remains stock-compatible. — PASS in CI checks.
- [ ] B006 Review all compiler warnings against the clean stock baseline. — REVIEW; legacy MediaTek/GPU warnings remain in the build log.

## C. Device tree and boot structure
- [x] C001 Confirm the compiled FDT is a DTBO overlay, not a base-DTB container. — PASS.
- [x] C002 Confirm Image.gz decompresses byte-for-byte to the original ARM64 Image. — PASS; independently rechecked from artifact.
- [x] C003 Confirm Image.gz fits the stock kernel component capacity. — PASS.
- [ ] C004 Run the exact stock boot.img + kernel + DTBO through structural audit and preserve report. — NOT RUN in CI run #175; optional repack step was skipped.
- [ ] C005 Independently verify boot header, ramdisk, base-DTB container, trailer and output read-back. — BLOCKED pending exact stock boot/dtbo files in the current audit workspace.

## D. AVB / firmware trust
- [x] D001 Run AVB parser and digest/signature unit tests. — PASS, 21 tests.
- [ ] D002 Verify full stock AVB chain including prism/optics child vbmeta, rollback locations and all required descriptors from the exact complete firmware set. — BLOCKED; prior manual analysis found unresolved hashtree/FEC questions.
- [ ] D003 Verify exact stock boot descriptor against the pinned stock boot image and record candidate digest result. — BLOCKED pending revalidation with current exact files.
- [ ] D004 Establish a device-supported trusted boot path for a modified kernel without bypassing AVB or claiming Samsung signing. — BLOCKED; no Samsung private signing key or confirmed device trust path.
- [ ] D005 Verify the complete stock recovery/restore route and partition mapping. — NOT RUN.

## E. Device-level validation
- [ ] E001 Confirm all device-side prerequisites and exact firmware identity. — NOT RUN.
- [ ] E002 Conduct separately approved boot and recovery validation. — NOT RUN.
- [ ] E003 Validate touch, display, storage, charging, battery, thermal, suspend/resume and radio stability. — NOT RUN.
- [ ] E004 Validate KernelSU Manager/driver runtime interaction. — NOT RUN.

## Stop conditions
- Any stock input hash mismatch.
- Any ABI/config/DTB mismatch.
- Any unexplained boot component truncation or changed ramdisk/base-DTB.
- Any AVB authentication or rollback ambiguity.
- No verified recovery path.
- Any request to bypass verification or represent a modified image as Samsung-authenticated.
