# KernelSU Next Manager target — v3.4.2

This project targets the manager APK selected by the project owner.

## Pinned release asset

- Upstream repository: https://github.com/KernelSU-Next/KernelSU-Next
- Release tag: `v3.4.2`
- Release page: https://github.com/KernelSU-Next/KernelSU-Next/releases/tag/v3.4.2
- Asset: `KernelSU_Next_v3.4.2-spoofed_33355-release.apk`
- Official asset URL: https://github.com/KernelSU-Next/KernelSU-Next/releases/download/v3.4.2/KernelSU_Next_v3.4.2-spoofed_33355-release.apk
- GitHub release asset ID: `638398899`
- Asset size: `16,684,355` bytes
- GitHub release asset SHA-256: `e27ad21204e8f58a4268c41725de97341c62a2f4acca7fa4dda256e9d7863d01`
- Release published: `2026-10-13T22:00:10Z`

The SHA-256 above is the digest reported by GitHub's release-assets API for this exact asset. It is a useful integrity pin for a locally obtained copy; it is not a separate APK signing-certificate verification.

## Kernel compatibility target

The current SM-T225 BEYE4 build audit records:

- Manager target: KernelSU Next Stable `3.4.2`, build `33355`, UAPI `5`.
- Driver-side `GET_INFO` UAPI: `5`.
- Pinned legacy KernelSU source base: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.
- Build compile metadata currently reports `KSU_VERSION=33327` and tag `v3.4.0-legacy`.

The UAPI values match. The manager's build number and the driver's source/build metadata are not identical; that difference is recorded rather than hidden. A matching UAPI is necessary compatibility evidence, but it does not by itself prove manager-driver runtime operation.

## Scope

This is a version-selection and artifact-integrity record only. It does not approve installation, prove runtime initialization, or establish device compatibility. The kernel project remains compile-only and not device-tested.
