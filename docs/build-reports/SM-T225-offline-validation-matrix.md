# SM-T225 BEYE4 — offline validation matrix

Date: 2026-12-01  
Target: Samsung Galaxy Tab A7 Lite LTE (SM-T225), T225XXSBEYE4, Linux 4.19.191  
Latest successful offline evidence: GitHub Actions run 199, commit `77969e782bc99df5f25b8cf74a685b4c21dd61f4` (artifact `15467492099`). Earlier compile and preflight evidence is retained in runs 193 and 198.

## Purpose and limit

This matrix separates checks that can be performed on a build server from checks that require the actual tablet. Static checks can eliminate packaging, architecture, ABI, configuration, and device-tree mistakes. They cannot prove that Samsung's boot chain accepts the kernel or that the physical peripherals work.

A generic ARM64 QEMU machine is not an SM-T225/MT8768T emulator. Booting an image under `virt` would not validate this tablet's clocks, regulators, PMIC, display, touch, modem, storage, or power-management paths.

## Verified against the captured stock configuration

The stock config and KernelSU build config agree on the module framework settings:

- `CONFIG_MODULES=y`
- `CONFIG_MODULE_UNLOAD=y`
- `CONFIG_MODVERSIONS=y`
- `# CONFIG_MODULE_SIG is not set`
- `# CONFIG_MODULE_COMPRESS is not set`

The nine module outputs recorded in build #193 correspond to stock-config module selections:

| Built module | Stock config selection |
|---|---|
| `drivers/mmc/host/sdhci-pltfm.ko` | `CONFIG_MMC_SDHCI_PLTFM=m` |
| `drivers/mmc/host/sdhci.ko` | `CONFIG_MMC_SDHCI=m` |
| `drivers/power/supply/mt6359_battery.ko` | `CONFIG_BATTERY_MT6359=m` |
| `drivers/tty/serial/8250/8250_of.ko` | `CONFIG_SERIAL_OF_PLATFORM=m` |
| `drivers/usb/gadget/udc/dummy_hcd.ko` | `CONFIG_USB_DUMMY_HCD=m` |
| `kernel/trace/trace_mmstat.ko` | `CONFIG_TRACE_MMSTAT=m` |
| `net/ipv4/tcp_htcp.ko` | `CONFIG_TCP_CONG_HTCP=m` |
| `net/ipv4/tcp_westwood.ko` | `CONFIG_TCP_CONG_WESTWOOD=m` |
| `sound/soc/codecs/mt6359-accdet.ko` | `CONFIG_SND_SOC_MT6359_ACCDET=m` |

This establishes that the generated module list is consistent with the captured stock `.config`; it does **not** establish that each module is loaded on every boot or that the stock firmware's module search paths and dependency files match.

## Completed offline checks (run #199)

- **Kernel image:** `Image.gz` passes gzip integrity; ARM64 Image magic is present at offset `0x38`; embedded release is `4.19.191`; text offset is `0x80000`; decompressed image size is 32,583,696 bytes.
- **DTB:** `dtc` successfully decompiles the generated DTB. Its compatible strings identify `Samsung,Tab-A7-Lite EUR OPEN 00` and `Mediatek,MT8768T`.
- **Modules:** all nine `.ko` files are archived. Every file is ELF64 little-endian AArch64 and has `vermagic=4.19.191 SMP preempt mod_unload modversions aarch64`. The metadata audit reports 452 undefined-symbol references across the modules; all 452 names are present in the build's `Module.symvers` (12,601 exported-symbol entries). This is static symbol-table coverage, not proof of runtime module loading.
- **Module metadata and dependency graph:** `sdhci-pltfm.ko` declares `depends=sdhci`; the remaining modules have no declared module dependency. An offline `depmod -e -F System.map` pass generated `modules.dep` with the expected `sdhci-pltfm.ko → sdhci.ko` edge and emitted no unresolved-symbol diagnostics. It did warn that `modules.builtin` and `modules.builtin.modinfo` were not included in the evidence archive, so this is a partial generated dependency graph, not a complete stock-firmware module-tree validation. No stock module manifest/dependency tree is available for comparison.
- **ABI:** stock-vs-build `module_layout` symtypes comparison passes; MODPOST succeeds. This does not prove that modules load on the tablet.
- **KSU:** driver reports UAPI 5, matching the selected KernelSU Next Stable Manager target (3.4.2, build 33355, UAPI 5). Driver source remains pinned to `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`.

Artifact hashes from run #199:

| Output | SHA-256 |
|---|---|
| `Image.gz` | `d5225e8f2db4bca2dfc1e6383028bd1e0124fc8b0cfda4f6fc4c69ab652fb9ff` |
| DTB | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |

## CI audit-script corrections

The image-header audit was corrected after a `pipefail`/SIGPIPE issue in run #195. The DTB compatible-string check was corrected after run #197 searched for a `model =` property that this DTS does not provide. The module metadata audit was hardened after review identified early-closing `grep -q`/`head` pipelines that could also trigger SIGPIPE. Run #199 completed successfully with all three corrections in place.

## Checks that cannot be completed without the SM-T225

- Bootloader acceptance and successful hand-off to the kernel.
- Early boot, initramfs/root filesystem mount, and Android userspace startup.
- Actual panel, touch controller, Wi-Fi, Bluetooth, LTE/modem, audio, cameras, USB, and storage operation.
- Runtime module loading in the vendor environment.
- Suspend/resume, thermal throttling, charging, battery behavior, and sustained stability.
- Real-world performance and regression testing.

## Release gate

Before describing the build as device-tested, all offline checks above must pass and the exact stock firmware baseline must be matched. Even then, without a physical SM-T225 test, the honest status remains **static-preflighted / unverified on hardware**, not boot-tested or ready for use.


## Important DTBO clarification (2026-12-01)

A deeper inspection of the run #199 artifact's decompiled `mt8768t_gta7lite_eur_open_00.dtb` shows that this board-specific blob is a **device-tree overlay (DTBO)**, not a standalone base DTB. Its structure contains `fragment@...` nodes, `__fixups__`, `__local_fixups__`, `__symbols__`, and `dtbo-hw_rev` metadata. The compatible strings identify the Samsung Tab A7 Lite / MT8768T target, but they do not prove that the matching base device tree is present or correctly paired.

Therefore, the earlier wording “DTB validation passed” was too broad. What passed in run #199 was decompilation and compatible-string detection of the overlay blob. It did **not** validate the base DTB, the complete DTBO/base-tree pairing, or the stock BEYE4 boot image.

The CI audit is being corrected to identify this artifact explicitly as a DTBO overlay and to require overlay-specific structure: hardware-revision metadata, fragment nodes, fixups, symbols, and target compatible strings. The resulting evidence file is `dtbo-overlay-audit.txt`. A successful rerun will validate the overlay structure only.

## Exact stock boot-image baseline — validated offline; hardware status pending

The original user-uploaded `cfg.7z` archive now supplies the stock BEYE4 `boot.img`, embedded base DTB, separate `dtbo.img`, `vbmeta.img`, `vbmeta_system.img`, and `recovery.img`. Their exact structure and selected AVB descriptors are documented in the later section “Exact BEYE4 stock boot-image audit from cfg.7z”. The CI compile-only artifact still does not contain a complete boot image.

The offline checks now cover the stock boot header, page size, kernel/ramdisk offsets, embedded DT-table structure, external DTBO metadata, base-DTBO fixup-symbol pairing, and selected AVB descriptors. The static checks do not prove bootloader selection or runtime overlay application.

## Corrected release status

- Kernel compile and offline ARM64 image/module checks: **passed** in run #199.
- Samsung board DTBO overlay structural check: **passed** in later CI runs; the stock payload is byte-identical to the compiled overlay.
- Base-DTB / DTBO structural pairing and exact BEYE4 boot-image metadata: **validated offline**; no hardware boot test.
- Physical SM-T225 boot and peripheral testing: **not performed**.

The overall status remains **compile-verified / partially static-preflighted / unverified on hardware**. No bootability or device-readiness claim is made.


## Corrected DTBO audit and full CI result (run #201, 2026-12-01)

Run #201 completed successfully on commit `5ec635313c5f40304375558f19ea179b32819c59`. The corrected audit decompiled the generated board blob and confirmed it is a Samsung DTBO overlay, not a standalone base DTB. It found **71 overlay fragments** and verified the Samsung board compatible, MT8768T compatible, `dtbo-hw_rev` metadata, `__fixups__`, and `__symbols__`.

Run #200 failed only in the first version of this post-build audit: its fragment-count expression did not match the decompiler's tab-indented `fragment@N` lines. The kernel compile and evidence upload had completed. Run #201 corrected the expression and passed the full workflow; this is an audit-script correction, not a kernel-source regression.

Run #201 also completed the compile-only image and module preflight. The generated `Image.gz` passed gzip integrity and ARM64 image-header checks, with release `4.19.191`, text offset `0x80000`, and decompressed size 32,649,232 bytes. All nine archived modules passed the existing AArch64/vermagic checks. This still does not demonstrate that modules load on the tablet.

Run #201 output hashes:

| Output | SHA-256 |
|---|---|
| `Image.gz` | `7ac90a695ba9fd6f2bf26796d8fb8294394cdf5c583e3d14f0e80bcbb64fa382` |
| Board DTBO overlay | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |
| `Module.symvers` | `af527923668484f0ddb501d8fc8b733c8ab74ee9a7718f5f31c179ee47dc1a77` |

The DTBO hash and `Module.symvers` hash match the previously inspected run #199 outputs; the kernel image hash differs. The run #201 manifest continues to identify this as **compile-only** and confirms that no device operation or flashable package was produced.

The corrected DTBO check establishes overlay structure and target metadata only. It still cannot establish which base DTB or stock DTBO table the exact BEYE4 firmware pairs with this overlay. The exact stock AP images and physical tablet validation remain outstanding.

## Updated status after run #201

- Kernel compile and ARM64 image preflight: **passed**.
- Nine module ELF/vermagic checks: **passed**.
- KernelSU Next UAPI 5 compatibility checks: **passed**.
- Samsung board DTBO overlay structure (61 root fragments, plus 9 nested local-fixup records): **passed structurally; precise count correction is being rerun in CI**.
- Base DTB / DTBO table pairing and exact BEYE4 boot-image metadata: **not validated**.
- Physical SM-T225 boot, peripheral operation, suspend/resume, thermal and stability testing: **not performed**.

Overall status remains **compile-verified / static-preflighted / unverified on hardware**. No bootability or device-readiness claim is made.


## DTBO fragment-count precision correction (2026-12-01)

A deeper review found that the first successful audit counted lines beginning with `fragment@` at any indentation level. In the decompiled DTS, this also counts the nine nested fragment records under `__local_fixups__`. The actual overlay contains **61 root-level fragments**, numbered `fragment@0` through `fragment@60`, plus those nine nested local-fixup records.

The audit expression has been tightened to count only one-tab-indented root fragment nodes, check that their identifiers are unique, and report nested local-fixup records separately. Run #202 is validating this corrected count. Until that rerun completes, the earlier run #201 result still establishes the DTBO structure, but its reported fragment total of 71 should not be used.


## Image-size delta from the clock-table lifetime adjustment

The run #199 and run #201 artifacts were compared directly. Their captured kernel configs are byte-identical; `Module.symvers` and the generated board DTBO are also byte-identical. The run #201 `System.map` and `Image.gz` differ because the build includes the seven MediaTek clock-table lifetime adjustments listed in `clock-table-lifetime-fix.txt`.

ELF section evidence shows `.rodata` grew from `0x92eb3c` to `0x93243c` (an increase of `0x3900`, 14,592 bytes). The following init section begins one `0x10000` alignment unit later, so the compressed image's decompressed size increased by 65,536 bytes, from 32,583,696 to 32,649,232 bytes. The kernel config did not change. This is a static size comparison, not a runtime memory or stability measurement.

The build still has the previously documented RWX LOAD-segment link-time warning; the ARM64 runtime read-only transition is present in source, but has not been verified on the tablet.


## Corrected DTBO audit: CI run #202 completed successfully (2026-12-01)

Run #202 completed with **success** on workflow commit `0270e7098a1ae2398bf8a2f7f492cbadc02e92e5`. Artifact: `t225-beye4-kernelsu-compile-only` (ID `15471512674`).

The corrected DTBO audit passed:
- 61 root-level overlay fragments, IDs 0–60;
- 9 nested records under `__local_fixups__`, counted separately;
- Samsung board compatible and MT8768T compatible;
- `dtbo-hw_rev`, `__fixups__`, and `__symbols__` present;
- successful decompilation with `dtc`.

The kernel build and static preflight also passed. The artifact contains all nine expected `.ko` files; all are AArch64 ELF and all report `vermagic=4.19.191 SMP preempt mod_unload modversions aarch64`. KernelSU UAPI 5 checks passed. The image passed gzip integrity and ARM64 header checks: release `4.19.191`, text offset `0x80000`, decompressed length 32,649,232 bytes. The seven MediaTek clock-table lifetime changes were applied and recorded.

Run #202 output hashes:
| Output | SHA-256 |
|---|---|
| `Image.gz` | `b43b576288b416eb2e2a034b126c7d41b579ddbd4c0655fec8fc485afca0c9df` |
| Board DTBO overlay | `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31` |
| `Module.symvers` | `af527923668484f0ddb501d8fc8b733c8ab74ee9a7718f5f31c179ee47dc1a77` |

**Reproducibility note:** Run #201 and #202 have identical kernel config, source-archive hashes, toolchain version, DTBO hash, and `Module.symvers` hash, but their `Image.gz` and `System.map` hashes differ. Both decompressed images have the same length. Section-map comparison shows a `0x300` change in `.rodata` and corresponding layout changes; the exact cause of the binary differences has not yet been isolated. Therefore, bit-for-bit reproducibility is **not established**. Do not treat either image hash as a canonical release hash until this is explained.

The build still reports the three known duplicate-export warnings and the link-time RWX LOAD-segment warning. These remain documented; no attempt was made to suppress them by altering the linker layout.

Run #202 remains compile-only. Later offline analysis of `cfg.7z` validates the stock base-DTBO structure and exact boot-image metadata, but does not validate module loading or actual tablet boot and runtime behavior.


## Forensic root cause of run #201 / #202 Image.gz differences (2026-12-01)

The embedded XZ stream in the decompressed ARM64 Image was extracted and inspected directly for both artifacts. This isolates the reproducibility issue rather than inferring it from section sizes alone.

- The embedded XZ stream starts at the same image offset, `0x11541d8`, in both builds.
- Its compressed size is 3,524,908 bytes in run #201 and 3,525,640 bytes in run #202 (a 732-byte difference). Both decompress to the same 31,252,480-byte tar archive containing 8,795 entries.
- All 8,795 tar entries have different modification times between runs. Run #201 entries span 2026-12-01 08:52:09–08:52:14 UTC; run #202 entries span 09:37:31–09:37:36 UTC. Both archives use the runner's uid/gid 1001.
- The member-name sets and order are identical. The only differing file payload is `./include/generated/compile.h`: its UTS_VERSION embeds the build time, and LINUX_COMPILE_HOST embeds the ephemeral runner hostname/IP. The file is 395 bytes in #201 and 394 bytes in #202.
- The stock config has `CONFIG_IKHEADERS=y`, and both build logs explicitly show `GEN kernel/kheaders_data.tar.xz`. The workflow previously did not set stable `KBUILD_BUILD_TIMESTAMP`, `KBUILD_BUILD_USER`, or `KBUILD_BUILD_HOST`.

This identifies the embedded CONFIG_IKHEADERS archive and generated compile metadata as the source of the observed non-reproducibility. The +0x300 (.rodata) size delta is consistent with the changed compressed archive size plus section alignment. No evidence points to a changed kernel configuration, source archive, compiler, DTBO, or Module.symvers between #201 and #202.

A reproducibility correction is now being tested in the workflow: derive a fixed build timestamp from the source commit, use fixed build user/host values, and normalize the generated kheaders tar member ordering, mtimes, ownership, and modes before it is embedded. The workflow also adds a post-build audit of the archive and compile.h metadata. Commits `dbed88ea784a1906104a4b0834451dbce761b103` and `d284994b51bfee2fb7b9b402037c648fddc06261` are under CI validation (runs #203 and #204); this correction is not yet considered verified until a successful build and repeat-build comparison confirm matching Image.gz hashes.



## Exact BEYE4 stock boot-image audit from cfg.7z (2026-12-01)

The user-provided `cfg.7z` archive was extracted and the compressed images were decompressed for offline inspection. This supersedes the earlier “Exact stock boot-image baseline — pending” status above. The archive contains selected firmware images, not the complete AP package.

### Stock boot.img structure

| Field | Verified value |
|---|---:|
| Raw boot image size | 33,554,432 bytes (32 MiB) |
| SHA-256 | `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` |
| Android boot header | v2 |
| Header size | 1,660 bytes |
| Page size | 2,048 bytes |
| Compressed kernel offset / size | 2,048 / 15,842,433 bytes |
| Compressed ramdisk offset / size | 15,845,376 / 1,480,439 bytes |
| Embedded DTB-table offset / size | 17,326,080 / 407,377 bytes |
| Embedded DTB-table address | `0x47880000` |

The stock kernel payload is gzip-compressed. It decompresses to 32,518,160 bytes and contains the release string `4.19.191-28847731-abT225XXSBEYE4`. Its ARM64 Image header contains magic `ARMd`, `text_offset=0x80000`, and `image_size=0x2603000`.

The boot image embeds an Android DT table with exactly one entry (table version 0): header size 32 bytes, entry size 32 bytes, entry count 1, entry-array offset 32 bytes, and page size 2,048 bytes. The single base-DTB payload is 407,313 bytes at offset 64 relative to the table; the table total size is 407,377 bytes. Its SHA-256 is `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`. The embedded FDT root has `model = "MT6765"` and `compatible = "mediatek,MT6765"`. This base DTB is separate from the external `dtbo.img` overlay emitted by the kernel build.

### Separate stock dtbo.img

- Raw size: 41,632 bytes; SHA-256: `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`.
- Android DT table: one entry, table version 0, page size 2,048.
- Overlay payload: 37,357 bytes at offset 64.
- The CI board overlay payload from run #208 is byte-for-byte identical to this stock DTBO entry.
- Payload SHA-256: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.

The stock DTBO table has one entry and version 0. Its entry is 37,357 bytes at offset 64; the table's custom fields are `[0, 32, 0, 0]`, consistent with the overlay's `dtbo-hw_rev = <0>` and `dtbo-hw_rev_end = <0x20>` properties. The overlay's `__fixups__` section names 45 base-tree symbols, and all 45 names exist in the embedded base DTB's `__symbols__` section. This is a static structural compatibility check for the stock base-DTB/DTBO pair; it does not prove bootloader selection or runtime overlay application.

### Kernel payload comparison with CI run #208

| Measurement | Stock BEYE4 | CI #208 |
|---|---:|---:|
| Kernel payload (gzip) | 15,842,433 bytes | 15,212,888 bytes |
| Kernel after gzip decompression | 32,518,160 bytes | 32,583,696 bytes |
| Linux release | `4.19.191-28847731-abT225XXSBEYE4` | `4.19.191-28847731-abT225XXSBEYE4` |
| ARM64 Image magic | `ARMd` | `ARMd` |
| Text offset | `0x80000` | `0x80000` |
| Image size field | `0x2603000` | `0x263c000` |

Run #208 therefore fixes the previous release/vermagic mismatch. Its `Image.gz` SHA-256 is `ced9ba306745d406021575d48ceff3de2d8f1e4449a8fb85dc365c0b3fb4211a`. All nine modules report `vermagic=4.19.191-28847731-abT225XXSBEYE4 SMP preempt mod_unload modversions aarch64`.

A size-only calculation using the CI #208 kernel payload and the unchanged stock ramdisk and embedded base-DTB table gives a final data end at byte 17,104,721 of the 33,554,432-byte boot partition. This is capacity arithmetic only; no new boot image was assembled.

### AVB checks on supplied images

- `vbmeta.img` (7,424 bytes) and `vbmeta_system.img` (3,648 bytes) have valid AVB 1.0 headers and SHA256_RSA4096 signatures. For both, the stored header-plus-auxiliary-block digest matches the recomputed SHA-256 and the signature verifies with the public key embedded in that vbmeta image.
- The primary vbmeta `boot` hash descriptor matches the first 17,734,160 bytes of the supplied boot image using the descriptor salt and SHA-256.
- The primary vbmeta `recovery` hash descriptor matches the first 29,616,656 bytes of the supplied recovery image using the descriptor salt and SHA-256.
- The signatures were verified against embedded keys. This does not independently establish that those keys chain to a Samsung-trusted root. Hashtree descriptors for system/vendor partitions were not verified because those partition images were not included in `cfg.7z`.
- The existing `vbmeta.img` authenticates the stock `boot.img` bytes only. The CI kernel is not a complete boot image, and no new vbmeta signed with a trusted key is generated; successful verification of the supplied stock images does not mean a modified boot image would pass AVB.

### Remaining boundary

The archive does not contain a full set of AP partition images, and run #208 remains a compile-only build. The exact stock boot layout, single-entry embedded base-DTB table, separate DTBO payload, selected AVB descriptors, and all 45 overlay fixup references to base-DTB symbols are now checked offline. No complete boot image, flashable package, hardware boot, or peripheral test is claimed.


## Stock kernel embedded configuration verified from the uploaded BEYE4 boot image (2026-12-01)

The stock kernel payload contains the standard `IKCFG_ST` / `IKCFG_ED` markers. Its embedded gzip configuration was extracted from the kernel inside the user-provided `boot.img` and decompressed independently.

- `IKCFG_ST` begins at kernel offset 17,937,528.
- `IKCFG_ED` ends the compressed configuration at kernel offset 17,973,420.
- Extracted configuration size: 158,701 bytes.
- Git blob SHA-1 of the extracted config: `b1c9ccf88b12c75d20f5d65807d111806ec07c1d`.

The repository's former `T225-stock-config.txt` was 317,402 bytes and consisted of two concatenated copies of this configuration (with one trailing-space/newline discrepancy at the join). It has now been replaced by the exact single configuration extracted from the stock BEYE4 kernel. This removes 4,756 duplicate config entries from the baseline without changing the unique option values.

Confirmed stock settings include:
- `CONFIG_LOCALVERSION=""` and `CONFIG_LOCALVERSION_AUTO=y`;
- `CONFIG_MODULES=y`, `CONFIG_MODVERSIONS=y`, and `CONFIG_IKHEADERS=y`;
- `CONFIG_BATTERY_MT6357=y`, `CONFIG_BATTERY_MT6359=m`;
- `CONFIG_SND_SOC_MT6357_ACCDET=y`, `CONFIG_SND_SOC_MT6359_ACCDET=m`.

The previous successful run #212 had already parsed the duplicated file into 4,757 unique options with no conflicting duplicate values; its nine config differences were the six KernelSU options plus three toolchain metadata entries. The cleaned single-copy baseline is now the canonical source for the next CI validation.

## Vendor Kconfig cleanup results (run #212)

The workflow now normalizes malformed line endings and removes stray leading unified-diff markers in nine vendor Kconfig files. Run #212 passed the full build and all offline preflight stages.

Compared with run #208, Kconfig parser warning lines fell from 453 to 140. The 243 unsupported-character apostrophe warnings and 70 unsupported-character plus warnings disappeared. The remaining warning set still includes touchscreen choice-membership/default warnings, some symbol type redefinitions, MediaTek GPU integer-to-pointer warnings, PMIC macro redefinitions, duplicate exports, and the RWX linker warning. These are retained as open findings rather than silenced or changed without source/runtime evidence.

Run #212 is compile-only: it does not prove a successful SM-T225 boot or runtime hardware behavior.


## Same-commit reproducibility check (run #212, attempt 2)

Run #212 was rerun on the exact same workflow head `bc625c93adce424c5789a514fdc82c718b3f0fbe`. Both successful attempts produced byte-identical:
- `Image.gz`: `ca5f0b45813535cf850dbf97c216f28b8c4f2710be90c385c63588708650e77d`;
- `Module.symvers`: `af527923668484f0ddb501d8fc8b733c8ab74ee9a7718f5f31c179ee47dc1a77`;
- Samsung board DTBO overlay: `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.

The complete `Image.gz` files also compare byte-for-byte identical. This establishes same-commit reproducibility for the pinned runner/toolchain/workflow environment. It does not imply that different commit SHAs produce the same image, because the deterministic build timestamp is derived from the source commit timestamp.
