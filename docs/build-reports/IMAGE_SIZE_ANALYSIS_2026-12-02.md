# T225 kernel image size investigation — 2026-12-02

## Compared artifacts

Historical comparison:

- Build #263 artifact: `t225-beye4-kernelsu-compile-only`, artifact ID `15588538167`.
- Build #279 artifact: `t225-beye4-kernelsu-compile-only`, artifact ID `15615106133`.

The Samsung OSRC source archive SHA-256 values match across those builds:

- T220 base: `5bed82eb953cd6b726a6776e161bac1f904ec8c45afdb42ed2ac3648aaa9e806`
- T225 BEYE4 delta: `a4597bf68e43a6c9462ac775f2980b39d8cb6b4fd95b6bc99ef87f9c29ab3634`

The compiler identifies as Android Clang r383902 / LLVM 11.0.1. The selected final linker differs: build #263 records GNU ld 2.42; build #279 records LLD 11.0.1 and the final vmlinux command explicitly invokes `toolchain/bin/ld.lld`. The pinned Clang archive SHA and build commits differ, so this is a historical comparison, not a strict one-variable experiment.

## Historical image size comparison

| Measurement | Build #263 | Build #279 | Difference |
|---|---:|---:|---:|
| `Image.gz` | 15,211,702 B | 15,869,344 B | +657,642 B |
| Decompressed ARM64 `Image` | 32,583,696 B | 32,649,232 B | +65,536 B |

The compressed image increased by about 4.32%; the decompressed image increased by exactly 64 KiB (about 0.20%).

Both gzip files have the gzip XFL header value `2`, indicating maximum compression. Recompressing build #279's decompressed Image using `gzip -n -9` produced a byte-for-byte identical file. Re-running gzip at maximum compression does not recover the required space.

## ELF section changes between historical builds

The archived `readelf -SW vmlinux` reports show these notable changes (build #279 minus build #263):

| Section | Build #263 | Build #279 | Difference |
|---|---:|---:|---:|
| `.text` | 18,054,560 B | 17,943,960 B | −110,600 B |
| `.rodata` | 9,609,820 B | 9,857,668 B | +247,848 B |
| `.init.data` | 613,408 B | 562,208 B | −51,200 B |
| `__modver` | 1,704 B | 3,704 B | +2,000 B |

Debug/string-table differences are not equivalent to growth in the bootable Image. These section changes do not prove that LLD alone caused the 64 KiB raw Image increase.

## Controlled same-LLD comparison — build #286

Run #286 completed successfully on 2026-12-02:

https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46901282043

- Commit: `49ed686c41666c9dac12c69cecae31069d280887`
- Artifact ID: `15618661799`
- Artifact SHA-256: `bea7755bb4c809ce5938fd37a720e6739a758e2870dda9ff92cd278b5ad08a99`
- Pinned linker: LLD 11.0.1; the workflow explicitly selected `toolchain/bin/ld.lld`.
- Both stock-config control and KernelSU-config builds used the same pinned Samsung OSRC archives and the same pinned Clang/LLD toolchain in this run.

### Direct Image comparison

| Measurement | Stock-config control | KernelSU config | KernelSU delta |
|---|---:|---:|---:|
| `Image.gz` | 15,810,459 B | 15,869,889 B | +59,430 B |
| Decompressed ARM64 `Image` | 32,452,624 B | 32,649,232 B | +196,608 B |

This is the controlled estimate of the size cost associated with the KernelSU configuration/integration in this workflow. The stock control is a workflow-prepared control build, not a pristine vendor rebuild. It is not a measurement of KernelSU's runtime memory overhead.

### ELF section deltas (KernelSU minus stock control)

| Section | Stock | KernelSU | Delta |
|---|---:|---:|---:|
| `.text` | 17,878,360 B | 17,943,960 B | +65,600 B |
| `.rodata` | 9,749,508 B | 9,858,180 B | +108,672 B |
| `.bss` | 7,306,048 B | 7,474,432 B | +168,384 B |
| `.init.data` | 544,736 B | 562,208 B | +17,472 B |
| `__modver` | 1,432 B | 3,192 B | +1,760 B |

The ELF debug sections also differ, but should not be treated as boot-image bytes. The `.bss` increase is zero-initialized memory and is not stored as an equal number of bytes in the compressed kernel image.

### ABI and offline checks

- Stock and KernelSU `Module.symvers` are byte-identical: 12,601 rows; SHA-256 `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`.
- `module_layout` symbol-type comparison is byte-identical; diff is empty.
- Config parity: six KernelSU-related option differences; zero unexpected non-KSU changes.
- Nine archived ARM64 modules pass static ELF machine and vermagic checks. No runtime module loading was performed.
- Image gzip integrity, ARM64 Image magic, and kernel release checks pass.
- DTBO overlay audit passes: Samsung overlay structure, 61 root fragments, nested local fixups, compatible strings, revision metadata, fixups, and symbols.
- Three duplicate-export warnings remain: `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`. They are known duplicate exports and have not been removed.

## AVB hash coverage and boot-image layout

The verified stock boot-v2 components have these relevant sizes:

- Kernel Image.gz in build #286: 15,869,889 B.
- Stock ramdisk: 1,480,439 B.
- Stock base-DTB container: 407,377 B.
- Boot page size: 2,048 B.
- Stock AVB boot descriptor coverage: 17,734,160 B.

With page alignment, the stock-config control kernel + unchanged stock ramdisk + unchanged base DTB ends at 17,700,864 B, leaving 33,296 B inside the descriptor coverage. The KernelSU candidate requires 17,760,256 B through the DTB end, exceeding the stock descriptor coverage by 26,096 B. This is consistent with the controlled +59,430 B compressed-kernel delta consuming the stock control's remaining space. The already-known AVB digest mismatch is an additional independent blocker. Build #286 is not a boot image and has not been authenticated or tested on-device.

AVB hash descriptors are signed metadata for image integrity; changing covered image bytes requires valid corresponding metadata. See:

- https://android.googlesource.com/platform/external/avb/%2B/pie-release/README.md
- https://source.android.com/docs/core/architecture/bootloader/boot-image-header

## Conclusions and limits

- The controlled same-LLD comparison measures a +59,430 B compressed and +196,608 B decompressed Image delta for this KernelSU build.
- The historical #263-to-#279 size jump cannot be attributed to LLD alone.
- Recompressing the existing Image at maximum gzip compression does not reduce its size.
- The candidate's page-aligned kernel+ramdisk+DTB data extends 26,096 B beyond the stock boot hash descriptor's coverage; this is a coverage gap, not a proven physical partition overflow. The digest mismatch remains unresolved.
- No drivers or kernel features have been disabled to chase the size limit.
- This remains compile and offline analysis only. **Do not flash either artifact.**


## Follow-up validation — successful CI build #289 (2026-12-03)

Run #289 completed successfully after the Clang compatibility-link and optional-object diagnostic fixes:

https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47130050870

- Workflow head commit: `1461b0bed476b365f8863c664ccbcd5ba7f5d9a2`
- Artifact ID: `15737832507`
- Downloaded evidence archive SHA-256: `25d4484010d34ad72a3f17f17885d4f828ce5368f7f7aadca0b011ab9da26e29`
- Toolchain: AOSP Clang r383902 / LLD 11.0.1; `lld-selection.txt` confirms Kbuild selected the pinned `toolchain/bin/ld.lld`.
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`.
- KernelSU Next source commit: `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`; manager target remains Stable 3.4.2 build 33355, UAPI 5.
- `Image.gz` SHA-256: `12e654e19a000ecf2ea2c7666c165c305a81434bbbfe8187de772e7c48ad4f9f`; compressed size 15,869,505 B; decompressed ARM64 Image 32,649,232 B.
- Stock-config control `Image.gz`: 15,810,118 B. Latest delta: +59,387 B compressed and +196,608 B decompressed.
- `Module.symvers` remains byte-identical to stock control: 12,601 exports; no missing symbols or CRC mismatches.
- `module_layout` symbol-type comparison remains byte-identical.
- Config parity remains six KernelSU-only option differences and zero unexpected non-KSU changes.
- Nine ARM64 modules pass static ELF machine and vermagic checks; MODPOST succeeded. No runtime loading was performed.
- DTBO overlay, kernel release, gzip integrity, ARM64 Image magic, kheaders normalization, and ARM64 read-only source audits passed.
- The diagnostic step now tolerates absent optional SELinux backport object files; the full workflow and artifact upload succeeded.

The latest compressed-size delta leaves the prior AVB hash-coverage calculation effectively unchanged: with the same stock ramdisk and base DTB, the KernelSU candidate's page-aligned data extends approximately 26,091 B beyond the stock boot hash descriptor (the prior controlled calculation was 26,096 B). This is a coverage-gap estimate, not evidence of physical partition overflow. It uses previously verified stock boot-v2 components, not a freshly assembled or authenticated boot image.

**Important:** this CI artifact is explicitly compile-only. The manifest confirms no boot image or flashable package was created and no device operation occurred. The successful build does not resolve the stock AVB digest mismatch or establish bootloader acceptance. Do not flash.


## Interpretation correction — hash coverage versus partition capacity

The ~26 KB figure in this report is the amount by which the candidate's page-aligned kernel+ramdisk+DTB data extends beyond the stock boot hash descriptor's `image_size`. It must not be interpreted as a proven boot-partition size limit or as proof that the bootloader rejects an image for this reason alone. A hash descriptor only authenticates its recorded byte range; bytes outside that range are not covered by that descriptor. Physical partition capacity and bootloader parsing/verification behavior require separate evidence.

No KernelSU feature removal or kernel configuration change is justified solely by this coverage-gap number. The stock digest mismatch for modified bytes inside the descriptor remains unresolved.


## Physical boot-image size reconciliation from the supplied stock cfg.7z

The earlier `SM-T225-offline-validation-matrix.md` records the user's stock BEYE4 `boot.img` from `cfg.7z` as exactly 33,554,432 bytes (32 MiB). This is separate from the primary vbmeta boot descriptor's 17,734,160-byte hash-coverage length.

For the latest #289 KernelSU Image.gz (15,869,505 B), unchanged ramdisk (1,480,439 B), base-DTB table (407,377 B), and page size 2,048 B, the boot-v2 page-aligned payload end is 17,760,256 B.

| Comparison | Bytes |
|---|---:|
| Stock boot.img payload length | 33,554,432 |
| KernelSU data through base-DTB end | 17,760,256 |
| Remaining space relative to stock payload length | 15,794,176 |
| Stock vbmeta boot hash descriptor coverage | 17,734,160 |
| Bytes beyond that descriptor coverage | 26,096 |

This resolves the size interpretation: the candidate data fits comfortably within the stock 32-MiB boot-image payload size. The 26,096-byte difference is only a hash-coverage boundary; it is not evidence that the physical boot partition is too small. The precise PIT entry has not been freshly parsed, so the 32-MiB file length is treated as a strong minimum-capacity bound rather than a newly verified exact PIT size.

**No kernel trimming is justified to chase the 26-KiB descriptor difference.** The stock AVB digest mismatch remains unresolved because the modified kernel changes bytes covered by the signed descriptor. Physical fit and cryptographic authentication are separate questions.


## Latest repeat measurement — build #298 (2026-12-03)

Build #298 repeats the same-LLD stock-config vs KernelSU comparison after the merged source fixes:
- Run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47138496179
- Artifact ID: `15745864108`; compile-only, no boot image/package generated.
- KernelSU `Image.gz`: 15,867,906 bytes; SHA-256 `09a956bd43f33ad8368520254b1319fe05952cc5238ffd9d00a2a9effba471a7`.
- Stock-config control `Image.gz`: 15,809,932 bytes; SHA-256 `e498d086e4ee33141fbeaeb5feaf494a5c1a4be432a929f099aa40aee6f7e533`.
- Compressed delta: **+57,974 bytes**.
- Decompressed KernelSU Image: 32,649,232 bytes; stock control: 32,452,624 bytes; delta: **+196,608 bytes**.
- Both builds used the pinned Samsung OSRC source archives and Clang/LLD 11.0.1.
- The six KernelSU-only config differences remain the only config differences; no unexpected non-KSU option drift.
- Module.symvers remains byte-identical to stock control (12,601 exports); module_layout type files remain byte-identical.

The updated compressed size is 1,599 bytes smaller than build #289, but Android boot-v2 page alignment means the kernel+ramdisk+base-DTB data end remains **17,760,256 bytes** with the same stock ramdisk and base-DTB. Thus the descriptor coverage gap remains **26,096 bytes**, while the stock 32-MiB boot payload lower bound remains comfortably larger. This is a descriptor hash-coverage distinction, not proof of physical partition overflow.

The clock-table lifetime fix is present in this build: seven descriptor arrays consumed by late platform-driver probe paths are no longer discarded with init memory. Build success validates compilation and static audits only; no runtime behavior or device boot is claimed.

**Current size baseline: build #298.** Keep the AVB release gate separate: stock signed digest mismatch for the modified kernel remains unresolved, regardless of image size.
