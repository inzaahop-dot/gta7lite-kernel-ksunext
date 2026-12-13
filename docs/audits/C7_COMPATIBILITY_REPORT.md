# C7-C — SM-T225 BEYE4 static compatibility reconciliation

## Evidence basis

The only firmware source for this C7 work was the main AP:

`/storage/emulated/0/SAMFW.COM_SM-T225_SKZ_T225XXSBEYE4_fac/AP_T225XXSBEYE4_T225XXSBEYE4_MQB96147629_REV00_user_low_ship_MULTI_CERT_meta_RKEY_OS14.tar.md5`

AP size is 5,915,494,525 bytes; SHA-256 is `a235b591456b61e936d8a1d5e749b42666ad223d7484c49f05031f5f39eb2b8f`. No component was read from `no recavery/AP.tar`. `AVB-HEX-DUMP.txt` was explicitly excluded. The AP's internal TAR.MD5 consistency is documented by the prior full static audit; it is not an external authenticity check.

## Cross-artifact comparison

| Item | Exact evidence | Assessment |
|---|---|---|
| Stock boot / base DTB | AP boot `boot.img.lz4` SHA `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df`; decoded boot SHA `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6`. Embedded base FDT: 407,313 bytes, SHA `9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`, root compatible `mediatek,MT6765`. | Stock boot and base FDT are statically identified from the AP. |
| Stock kernel | Extracted gzip stream SHA `f31da5ca3c72b62b766f4896f0afcea5057c136501dd2544b57eb6b5cd1b973b`; raw kernel SHA `a4be3803f1be533ad91e70be1be99a30c0f470bac2e0e6bc672e852ccb417eb5`; release `4.19.191-28847731-abT225XXSBEYE4`. | Full gzip stream and ARM64 signature passed in the previous boot audit; no runtime claim. |
| CI kernel | CI run `49133980306`, commit `fcc51e7828e6189e396987470b5054a21d1ff199`; raw CI Image SHA `9b1bc8f748afbda863505f01e27c9eaf6bc2e489c048198e006a5f5f6813fdc1`, size 32,651,264 bytes. | Different size/hash from stock raw Image (32,518,160 bytes, SHA above); distinct binaries are not by themselves proof of incompatibility. |
| Kernel release/config/platform | Prior full static audit reports same stock/CI release string `4.19.191-28847731-abT225XXSBEYE4`, `CONFIG_MTK_PLATFORM="mt6765"` in both, and no normalized non-KSU config differences; six KSU settings differ. | Static target alignment is positive but insufficient for boot or runtime compatibility. |
| AP super and logical partitions | AP `super.img.lz4` SHA `4c18da01183e0ce737d3cff103d8f622ae9baf5e74624f41b6430a2364c10f38`; decoded sparse super SHA `67e60c1bf2ed54cadf58593e6e4bf3d8048b091268ad5013c5605da6e9870c4c`. C7 direct LP metadata lists unsuffixed `system`, `odm`, `product`, `system_ext`, `vendor`; all five extent starts show ext4 `53 ef` magic. | Exact AP structure and allocated extents confirmed. Build-vs-stock Android properties and full filesystem comparison are blocked because properties were not read. |
| C12 AVB cross-evidence | C12 identifies the same decoded sparse-super SHA above and reports root/system vbmeta embedded-key signature checks plus five logical partition hashtrees PASS. `prism`/`optics` hashtrees are inconclusive due to sparse `DONT_CARE` ranges; Samsung trust anchor is not established. | These are prior local results tied to the exact same super digest; they do not prove modified-boot acceptance or device trust. |
| AP DTBO / CI overlay | AP compressed member SHA `8425dc9d76f736da781905c0a2459dad375d058f576fbc4f8d850f5cf77ccae8`; decoded DTBO SHA `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`; sole entry SHA `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`, equal to recorded CI `mt8768t_gta7lite_eur_open_00.dtb`. | Exact payload match. AP basename is SKZ while entry compatible says EUR OPEN; selection and region implications remain unresolved. |
| MT6765 / MT8768T | AP base FDT hash equals C9's source-built MT6765 base. AP overlay entry matches the MT8768T board overlay; C9 describes the source layering as MT6765 base + MT8768T board overlay, and C8 records offline application success. | The two SoC strings describe base/overlay layers and are not, alone, a mismatch. This does not prove the device applies that overlay or that all board semantics are correct. |
| DTBO table trailer | Decoded file length 41,632; table `total_size` 37,421; 4,211 nonzero trailing bytes contain `cert1`, `cert2`, and Mediatek/certificate-like strings. | Vendor trailer format and signature status **BLOCKED**; no validity/acceptance conclusion. |
| Hardware/runtime | Connected host is TECNO LH7n, not SM-T225. No tablet boot, AVB decision, KernelSU runtime, module loading, or peripheral test was performed. | **BLOCKED** pending exact-device evidence and a separately approved safe test plan. |

## Compatibility interpretation

The AP super metadata and DTBO contents align with the known `gta7lite` structure: the stock base is MT6765, and the single AP overlay payload is byte-identical to the CI MT8768T EUR OPEN overlay. C8/C9 further record offline overlay application against a byte-identical base FDT. The label mismatch between SKZ AP naming and EUR OPEN overlay remains unresolved; it cannot be converted into a pass or an incompatibility finding without authoritative selection/region evidence.

The stock and CI kernels share architecture, release string, and normalized non-KSU configuration according to earlier audit evidence, but are different binaries. C7 confirms the AP's logical partition map and filesystem signatures; it does not read build/vendor properties or establish module loading, bootloader acceptance, AVB trust, or runtime behavior.

**C7 status: BLOCKED.** The static evidence does not establish a proven incompatibility, but it is insufficient to authorize packaging, installation, or boot testing. Do not create a flashable package or modify device partitions.
