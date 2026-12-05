# SM-T225 KernelSU Next — Build #310 Audit

**Repository:** `inzaahop-dot/gta7lite-kernel-ksunext`  
**Target:** Samsung Galaxy Tab A7 Lite LTE, SM-T225 (`gta7lite`)  
**Firmware:** Android 14, `T225XXSBEYE4`, CSC SKZ  
**Kernel release:** `4.19.191-28847731-abT225XXSBEYE4`  
**Build:** GitHub Actions run [47496650669](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/47496650669)  
**Decision:** **HOLD — NOT APPROVED FOR INSTALLATION**

> This report records static evidence only. A successful build and static compatibility checks do not prove that the image boots, that vendor modules load, or that Samsung's boot chain will accept a modified image.

## 1. Build artifact and integrity

Artifact: `t225-beye4-kernelsu-compile-only`  
Artifact ID: `15924026383`  
Artifact ZIP SHA-256: `e0b23821e27ba1d1bf4ab84953372a2a6a112b8622e8f8afc198d81cfa258998`

| Item | Evidence / result |
|---|---|
| GitHub Actions compilation | Completed successfully |
| `Image.gz` SHA-256 | `1a27b015ac34206832076ecb85529af8825e605c108ae51d1dafb60373adde62` |
| Decompressed ARM64 Image size | 32,649,232 bytes |
| `Image.gz` size | 15,867,451 bytes |
| Gzip integrity | PASS |
| ARM64 image identification | PASS |
| Kernel release string | Exact stock target release |
| DTB static audit | PASS |
| Embedded IKHEADERS archive audit | PASS |
| MODPOST | Completed; this is not runtime module-load validation |
| Stock and Build #310 `Module.symvers` | Byte-identical |
| Export count in `Module.symvers` | 12,601 |
| KSU-related config differences | Six expected KSU options; zero unexpected non-KSU changes |
| Duplicate-export warnings | Three, also present in stock-control build: `tpd_get_boot_mode`, `accdet_read_audio_res`, `accdet_late_init` |

The artifact is compile-only: it does **not** contain a rebuilt, signed, installation-ready Samsung boot image or a flashable installer.

## 2. Original stock vendor modules

Ten original modules were extracted from the SM-T225 stock vendor image. All were identified as ARM64 ELF modules with this exact vermagic:

```
4.19.191-28847731-abT225XXSBEYE4 SMP preempt mod_unload modversions aarch64
```

| Stock module | Declared dependency |
|---|---|
| `bt_drv_connac1x.ko` | `wmt_drv` |
| `connfem.ko` | none |
| `fmradio_drv_mt6631.ko` | `wmt_drv` |
| `fpsgo.ko` | none |
| `gps_drv.ko` | `wmt_drv` |
| `met.ko` | none |
| `trace_mmstat.ko` | none |
| `wlan_drv_gen4m.ko` | `wmt_drv`, `wmt_chrdev_wifi` |
| `wmt_chrdev_wifi.ko` | `wmt_drv` |
| `wmt_drv.ko` | none |

## 3. Build #310 module set

Nine modules were present in the compile artifact:

- `sdhci-pltfm.ko`
- `sdhci.ko`
- `mt6359_battery.ko`
- `8250_of.ko`
- `dummy_hcd.ko`
- `trace_mmstat.ko`
- `tcp_htcp.ko`
- `tcp_westwood.ko`
- `mt6359-accdet.ko`

Only `trace_mmstat.ko` overlaps the ten-module stock vendor archive. This is a difference in the compared module sets, not by itself proof of incompatibility: some functionality may be built into the kernel or supplied through other partitions. The complete runtime module inventory and load order still need validation.

## 4. CRC comparison: stock modules against Build #310

The stock modules' `__versions` entries were compared against Build #310 `Module.symvers`.

| Stock module | CRC matches | CRC mismatches | Not present in kernel Module.symvers |
|---|---:|---:|---:|
| `bt_drv_connac1x.ko` | 86 | 0 | 19 |
| `connfem.ko` | 51 | 0 | 0 |
| `fmradio_drv_mt6631.ko` | 89 | 0 | 8 |
| `fpsgo.ko` | 3 | 0 | 0 |
| `gps_drv.ko` | 54 | 0 | 20 |
| `met.ko` | 3 | 0 | 0 |
| `trace_mmstat.ko` | 53 | 0 | 0 |
| `wlan_drv_gen4m.ko` | 289 | 0 | 20 |
| `wmt_chrdev_wifi.ko` | 37 | 0 | 7 |
| `wmt_drv.ko` | 244 | 0 | 0 |
| **Total** | **909** | **0** | **74** |

Interpretation:

- No CRC mismatch was found among the 909 imported symbols that were present in Build #310 `Module.symvers`.
- The 74 absent names are not automatically kernel errors. Many are expected to be supplied by other vendor modules, especially the MediaTek Connectivity stack.
- The 909/0 result does **not** prove that every vendor-to-vendor dependency has a matching CRC or that modules will load successfully.

## 5. MediaTek Connectivity provider investigation

The missing-symbol inventory included families such as `connsys_log_*`, `mtk_wcn_wmt_*`, `mtk_wcn_stp_*`, Wi-Fi control/logging functions, and Connsys memory globals.

Static inspection of the original stock modules found:

- `wmt_drv.ko` defines and lists in `__ksymtab_strings` several key names: `connsys_log_init`, `mtk_wcn_wmt_func_on`, `mtk_wcn_stp_send_data`, `mtk_wcn_wmt_msgcb_reg`, `mtk_wcn_wmt_chipid_query`, and `mtk_wcn_wmt_wlan_reg`.
- `wmt_chrdev_wifi.ko` defines and lists `get_low_latency_mode`.
- Both modules contain `__ksymtab` and `__ksymtab_strings` sections.
- `fw_log_wifi_write_log_to_file` was observed with LOCAL ELF binding; it must not be treated as an ordinary externally visible export.

**Important limitation:** the inspection so far established symbol definitions and names in the export string tables, but did not yet decode every `__ksymtab` entry and its relocation to prove each exact export record and associated CRC. The full vendor-to-vendor CRC map remains outstanding.

## 6. Remaining work before any installation decision

1. Decode actual `__ksymtab` entries and associated relocations for the ten stock modules.
2. Build a complete provider map for all 74 symbols absent from kernel `Module.symvers`.
3. Compare each vendor import CRC with the CRC of its actual vendor-module provider.
4. Verify the complete stock module inventory, dependencies, and expected load order against the target firmware.
5. Review the boot image packaging and Samsung boot-chain acceptance requirements.
6. Establish and document a tested stock recovery path before any device-side experiment.
7. Only after independent review, decide whether a controlled boot test is technically justified.

## 7. Boot-chain and installation safety

The candidate has not been demonstrated to boot on the SM-T225. No Samsung-signed modified image or verified custom signing/enrollment path has been established. The compile-only artifact is not an installation package.

**Do not flash Build #310. Do not treat an unlocked bootloader alone as proof that Samsung will accept the modified image.** No AVB/verity bypass or unverified boot-image installation procedure is part of this audit.

## 8. Current gate

| Gate | Status |
|---|---|
| Build and artifact integrity | PASS |
| Target kernel release / ARM64 | PASS |
| DTB and IKHEADERS static checks | PASS |
| Expected KSU config delta | PASS |
| CRCs for symbols present in kernel Module.symvers | PASS (909 matches, 0 mismatches) |
| Candidate provider CRC mapping for 74 missing symbols | PASS (74 matches reported by static script; export-record proof pending) |
| Vendor-to-vendor CRC candidate comparison | PASS (74 matches reported; exact `__ksymtab` relocation proof pending) |
| Full runtime module loading | NOT TESTED |
| Device boot test | NOT TESTED |
| Samsung boot-chain acceptance | NOT ESTABLISHED |
| Installation approval | **HOLD** |

**Latest audit result:** the committed `vendor-module-crc-audit.py` reported 909 `KERNEL_MATCH` and 74 `VENDOR_MATCH`, with no mismatch, unresolved, or ambiguous classifications in the console output. See [the recorded result](BUILD-310-VENDOR-CRC-RESULT.md). The script still needs full `__ksymtab` relocation decoding before those candidate providers can be treated as proven kernel exports. Runtime module loading and Samsung boot-chain acceptance remain untested.
