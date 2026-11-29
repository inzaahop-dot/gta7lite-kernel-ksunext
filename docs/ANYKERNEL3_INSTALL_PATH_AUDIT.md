# SM-T225 BEYE4 — KernelSU Next installation path audit

Status: **POSSIBLE ROUTE IDENTIFIED — NOT APPROVED FOR INSTALLATION**

## Does AnyKernel3 require root?

No, not when it is installed from a compatible custom recovery. KernelSU's installation documentation lists custom recovery (for example TWRP) as a separate installation route and does not require an already-rooted Android system for that route. The recovery environment performs the privileged partition operation.

Root is required for the alternative route that uses an Android kernel-flasher app. These are different workflows.

References:
- KernelSU installation guide: https://kernelsu.org/guide/installation.html
- AnyKernel3 upstream README: https://github.com/osm0sis/AnyKernel3

## What AnyKernel3 does

AnyKernel3 is an installer framework, not a kernel and not a root solution. A device-specific package generally reads the existing boot image, unpacks it, retains components not being replaced, swaps the kernel payload, repacks the image and writes it to the configured partition.

The exact partition path, device checks, slot handling, ramdisk compression and repacking behavior are controlled by the package's installer script. A generic AnyKernel3 ZIP must not be assumed compatible with SM-T225.

## SM-T225 BEYE4 facts

- Target: Samsung Galaxy Tab A7 Lite LTE, SM-T225 / gta7lite, Android 14 BEYE4.
- The observed partition map has a boot partition and no vendor_boot or init_boot partition.
- The stock boot image is Android boot image v2 with a ramdisk and DTB.
- The boot image contains AVB metadata. The standalone stock vbmeta has a hash descriptor for the stock boot payload.
- Build #110 provides a gzip-compressed ARM64 kernel (Image.gz) and a separate DTB artifact.
- The existing structural candidate retains stale stock AVB metadata and is explicitly NOT FLASHABLE.

## Why AnyKernel3 does not automatically solve AVB

AnyKernel3 can automate unpacking, replacement and repacking. That does not create an OEM-trusted signature for the modified image. The upstream framework exposes AVB-related options, but their existence is not evidence that a particular setting is correct for SM-T225 BEYE4.

This repository will not guess AVB flags, silently strip verification metadata, or claim that a successful ZIP installation guarantees a successful Android boot.

## Release gate before an SM-T225 package can be approved

1. Confirm the exact recovery build and its ability to access the target boot partition on BEYE4.
2. Review the exact AnyKernel3 version and installer implementation to establish correct Android boot v2 parsing and repacking for this image.
3. Verify that the installer targets the correct boot partition and does not touch unrelated partitions.
4. Establish a device-specific, evidence-backed AVB path for the modified boot image.
5. Verify the complete stock restoration image and a recovery route before any device write.
6. Only then create a clearly labelled, device-specific package and test it under controlled conditions.

Until these conditions are met, this repository remains compile/audit-only. No AnyKernel3 ZIP is approved for installation.