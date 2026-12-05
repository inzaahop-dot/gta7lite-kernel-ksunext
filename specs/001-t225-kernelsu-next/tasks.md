# Tasks — T225 KernelSU Next

Status values: PASS, FAIL, BLOCKED, NOT RUN, REVIEW.

## A. Source and build provenance
- [x] A001 Verify pinned Samsung OSRC archive SHA-256 values in CI. — PASS in run #175.
- [x] A002 Record KernelSU Next source pin and toolchain. — PASS in run #175.
- [x] A003 Record final build artifact hashes and manifest. — PASS in run #175.
- [x] A004 Reconcile run #175 evidence with the exact audit branch/commit. — PASS: run #175 used `audit/build157-stock-avb-analysis` at `4a9e42bb0b9fedbe004e307c79efd1aed5186a85`.
- [x] A005 Reassemble and audit the pinned Samsung OSRC base plus T225 BEYE4 source delta in CI. — PASS in source-tree audit run #14; expected LTE defconfig and target DTS are present. Archive hashes are mirror integrity pins, not Samsung signatures. Upstream helper script defaults to Wi-Fi defconfig; controlled LTE build workflow intentionally uses the captured T225 running-kernel config instead.

## B. Kernel / ABI / UAPI
- [x] B001 Compare final .config with stock-derived KSU config. — PASS, byte-identical.
- [x] B002 Verify module_layout CRC against stock vendor CRC 0xa6405d15. — PASS.
- [x] B003 Verify KSU Manager/UAPI 5 compatibility and public feature IDs. — PASS in CI checks.
- [x] B004 Confirm UAPI-6 preinit subsystem is not compiled into the UAPI-5 build. — PASS.
- [x] B005 Confirm seccomp struct layout remains stock-compatible. — PASS in CI checks.
- [ ] B006 Review all compiler warnings against the clean stock baseline. — REVIEW; legacy MediaTek/GPU warnings remain; complete warning-by-warning baseline comparison is not recorded.
- [x] B007 Compare actual supplied stock vendor-module __versions against run #263 kernel and vendor exports. — PASS; 10 modules, 983 imports, zero kernel/vendor CRC mismatches, zero unresolved imports within supplied set, all ten module_layout CRCs 0xa6405d15 and vermagic strings match BEYE4.

## C. Device tree and boot structure
- [x] C001 Confirm the compiled FDT is a DTBO overlay, not a base-DTB container. — PASS.
- [x] C002 Confirm run #175 Image.gz decompresses byte-for-byte to the original ARM64 Image. — PASS; independent check recorded.
- [x] C003 Confirm run #175 Image.gz fits the stock kernel component capacity. — PASS; 15,464,382 bytes versus 15,842,433 bytes.
- [x] C004 Structurally repack exact stock boot.img with the run #175 kernel and stock DTBO. — PASS for local analysis-only candidate SHA-256 8086da3c3268fe24948f72e0fe3111130fabf331ed3a55c4f67c6917b51f4b89; ramdisk, base-DTB and 703-byte trailer preserved; payload ends at 17,355,280, within the descriptor image_size 17,734,160. This local candidate was not created by CI run #175.
- [x] C005 Verify boot header, ramdisk, base-DTB container, trailer and output read-back for that local candidate. — PASS for structural invariants only; not a bootability or authentication result.

- [x] C006 Structurally repack exact stock boot.img with run #263 Image.gz and read back all preserved components. — PASS for structure only; candidate SHA-256 3b380f85ad9e48b0f12eb0ea0b3e709d23e4ad5b07c9489a00d48f8f360fdc89; stock ramdisk, base-DTB, 703-byte trailer and boot ID checks pass. Not authenticated or flashable.

## D. AVB / firmware trust
- [x] D001 Run AVB parser and digest/signature unit tests. — PASS, 21 tests.
- [x] D002a Verify PRISM hashtree and FEC correction against its signed child-vbmeta root. — PASS; all 255 corrected symbols in data block 0 verified, reconstructed tree matches stored tree byte-for-byte, root matches descriptor.
- [x] D002b Verify OPTICS hashtree and FEC correction against its signed child-vbmeta root. — PASS; all 255 corrected symbols in data block 0 verified, reconstructed tree matches stored tree byte-for-byte, root matches descriptor.
- [ ] D002 Verify the remaining full stock AVB chain and all root descriptors from the exact complete firmware set. — INCOMPLETE; the full AP TAR.MD5 was previously supplied (recorded SHA-256 `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`), and the user previously reported a `download.zip` containing AP and extracted `super` files. Those prior attachments are not currently mounted for byte-level revalidation; recover/reopen them and verify actual `odm`, `product`, `system`, `system_ext`, and `vendor` hashtrees. Do not treat the currently mounted eleven-image `Ap.7z` subset as the full AP.
- [x] D003 Verify stock boot descriptor against exact stock boot image and compute candidate digest. — PASS for stock match; modified candidates from builds #175 and #263 do not match the stock descriptor and remain unsigned.
- [ ] D004 Establish whether the unlocked BEYE4 bootloader supports owner-controlled boot of an unsigned modified kernel, without bypassing protections or claiming Samsung signing. — BLOCKED; Orange/unlocked was reported historically, but exact device acceptance remains unverified. No Samsung signing key is available.
- [ ] D005 Verify the complete stock recovery/restore route and partition mapping. — NOT RUN; stock recovery and PIT are present in supplied files, but no end-to-end restore test was performed.

## E. Device-level validation
- [ ] E001 Confirm all device-side prerequisites and exact firmware identity. — NOT RUN; previously reported Orange/unlocked state is historical and needs a fresh read-only confirmation before any approved test.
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

## Release decision
HOLD — NOT SAFE OR APPROVED FOR DEVICE INSTALLATION. The kernel compile and local structural candidate are supported by evidence, but the modified boot candidate is not authenticated by the stock AVB descriptor, the full firmware chain remains incomplete, and no device boot/recovery test exists.
