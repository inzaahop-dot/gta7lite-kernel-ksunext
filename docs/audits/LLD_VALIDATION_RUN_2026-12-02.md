# LLD validation run — 2026-12-02

This branch is a dedicated non-release validation branch for checking the BEYE4 kernel with the pinned AOSP Clang r383902 toolchain and its bundled LLD.

The workflow now exports the pinned `toolchain/bin/ld.lld` as Kbuild's command-line `LD` through `MAKEFLAGS`, so the override propagates into recursive make invocations. It records the selected linker and its version.

Validation gates for this run:

1. Confirm the selected linker is the pinned `ld.lld`, not GNU `aarch64-linux-gnu-ld`.
2. Confirm Kconfig resolves `CONFIG_LD_IS_LLD=y` from the actual linker probe.
3. Build the stock-config control and KernelSU-enabled variant using the same LLD toolchain.
4. Compare generated configs, Image, Module.symvers, module CRCs, module_layout, DTB/DTBO, and warning sets.
5. Keep the existing GNU-ld Build #263 artifact unchanged as the comparison baseline.

This is compile-only CI. It does not create an authenticated boot image, bypass AVB, or authorize device flashing. A successful LLD build is only one of the remaining validation gates.
