# T225 kernel image size investigation — 2026-12-02

## Compared artifacts

Both workflow artifacts were downloaded and inspected locally:

- Build #263 artifact: `t225-beye4-kernelsu-compile-only`, artifact ID `15588538167`.
- Build #279 artifact: `t225-beye4-kernelsu-compile-only`, artifact ID `15615106133`.

The Samsung OSRC source archive SHA-256 values match across both builds:

- T220 base: `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`
- T225 BEYE4 delta: `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`

The compiler identifies as the same Android Clang r383902 / LLVM 11.0.1 revision in both artifacts. The selected final linker differs: build #263's recorded cross-linker is GNU ld 2.42; build #279 records LLD 11.0.1 and the final vmlinux command explicitly invokes `toolchain/bin/ld.lld`. The pinned Clang archive SHA differs between the two runs, and the build commits differ, so this is a historical comparison rather than a strict one-variable experiment.

## Image size comparison

| Measurement | Build #263 | Build #279 | Difference |
|---|---:|---:|---:|
| `Image.gz` | 15,211,702 B | 15,869,344 B | +657,642 B |
| Decompressed ARM64 `Image` | 32,583,696 B | 32,649,232 B | +65,536 B |

The compressed image increased by about 4.32%; the decompressed image increased by exactly 64 KiB (about 0.20%).

Both gzip files have the gzip XFL header value `2`, which indicates maximum compression. Recompressing build #279's decompressed Image using the system `gzip -n -9` produced a byte-for-byte identical file of 15,869,344 bytes. Therefore, simply rerunning gzip at its maximum level does not recover the required space.

## ELF section changes between historical builds

The archived `readelf -SW vmlinux` reports show these notable changes (build #279 minus build #263):

| Section | Build #263 | Build #279 | Difference |
|---|---:|---:|---:|
| `.text` | 18,054,560 B | 17,943,960 B | −110,600 B |
| `.rodata` | 9,609,820 B | 9,857,668 B | +247,848 B |
| `.init.data` | 613,408 B | 562,208 B | −51,200 B |
| `__modver` | 1,704 B | 3,704 B | +2,000 B |

Other ELF debug/string table differences are not evidence of equivalent growth in the bootable Image: the final ARM64 Image is produced from the kernel image sections, not the full debug-bearing vmlinux file.

These section changes are consistent with a different final link/layout, but they do not prove that LLD alone caused the 64 KiB raw Image increase. The historical comparison also spans different workflow commits and different pinned archive hashes.

## New controlled comparison queued

The current branch now has diagnostic-only CI changes:

1. Preserve the stock-config control build's own `Image.gz`.
2. Record stock-config vmlinux section sizes and largest symbols.
3. Explicitly pass the same pinned LLD executable to the stock-config control build.
4. Compare stock-config and KernelSU-config compressed/decompressed Image sizes and ELF section sizes in one run.

This will give a more useful same-source, same-toolchain comparison of the six KernelSU configuration changes. The workflow run is queued as run #286:

https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46901282043

## AVB implication

The #279 Image.gz is 657,642 bytes larger than #263. With the verified stock ramdisk and base DTB sizes, the #279 page-aligned boot-v2 layout ends at 17,760,256 bytes, while the previously parsed stock AVB boot descriptor covers 17,734,160 bytes. That is a preliminary 26,096-byte overrun before considering the already-known digest mismatch.

AVB hash descriptors are signed metadata for image integrity; changing the covered image bytes requires corresponding valid metadata, not merely a different boot header. See the AOSP AVB design and boot-image header references:

- https://android.googlesource.com/platform/external/avb/%2B/pie-release/README.md
- https://source.android.com/docs/core/architecture/bootloader/boot-image-header

## Conclusions and limits

- Recompressing the existing Image with maximum gzip compression does not reduce its size.
- The historical #263-to-#279 change is dominated by the linker/toolchain transition and altered ELF layout, but causation is not isolated yet.
- The controlled stock-config-vs-KernelSU LLD comparison in run #286 is the next evidence gate.
- No drivers or kernel features have been disabled to chase the size limit.
- This remains compile and offline analysis only. **Do not flash either artifact.**
