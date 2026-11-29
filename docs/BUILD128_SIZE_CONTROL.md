# Build 128 matched stock-size control

This marker triggers a compile-only control build on the same repository revision as the KernelSU-enabled Build 128. The `work/t225-stock-abi-baseline2` workflow path disables KernelSU and manual hooks while retaining the same pinned Samsung source archives, toolchain, and stock-derived configuration. Compare its `Image.gz` byte size with the KernelSU-enabled artifact from Build 128 to isolate the KSU/manual-hook size contribution. This is diagnostic evidence only; it does not produce or approve a boot image and does not authorize device installation.
