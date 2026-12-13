# Kernel comparison — stock BEYE4 boot payload vs CI build

## Compared inputs

| Input | Identity | Result |
|---|---|---|
| Stock boot/kernel | Main AP member `boot.img.lz4`, 17,473,492 bytes, SHA-256 `ac5cca024eb8f600f9401096ee8313dc0c35c4189599f7448dd58fe521d788df`; decompressed boot SHA-256 `cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6` | Full LZ4 test/decompression passed. Kernel section was extracted by header size and passed full gzip validation. |
| CI build | Run `49133980306`, commit `fcc51e7828e6189e396987470b5054a21d1ff199`, artifact `t225-beye4-kernelsu-compile-only` | Complete offline artifact downloaded and checksums verified. |

## Image identity and size comparison

| Property | Stock boot kernel payload | CI output | Status |
|---|---:|---:|---|
| Storage in container | Gzip kernel payload inside LZ4-framed Android boot image | Standalone `Image.gz` | **PASS** format family at prefix / artifact level |
| Compressed kernel size / SHA-256 | `kernel.gz`: 15,842,433 bytes; `f31da5ca3c72b62b766f4896f0afcea5057c136501dd2544b57eb6b5cd1b973b` | `Image.gz`: 15,868,693 bytes; `23b46ba318c6f96c4a394223492ab1267e8a4d5f9dd950ed5d28655dfb5133dc` | **PASS** both sources hashed; CI is 26,260 bytes larger |
| Gzip integrity | `gzip -t kernel.gz` exit 0 | `gzip -t Image.gz` exit 0 | **PASS** |
| Decompressed ARM64 Image size / SHA-256 | 32,518,160 bytes; `a4be3803f1be533ad91e70be1be99a30c0f470bac2e0e6bc672e852ccb417eb5` | 32,651,264 bytes; `9b1bc8f748afbda863505f01e27c9eaf6bc2e489c048198e006a5f5f6813fdc1` | **PASS** measurement; content differs |
| ARM64 Image magic | `ARMd` at offset `0x38` | `ARMd` at offset `0x38` | **PASS** architecture identity |
| Linux release | `4.19.191-28847731-abT225XXSBEYE4`, built Tue May 13 2025 | `4.19.191-28847731-abT225XXSBEYE4`, built Sun Dec 13 2026 | **PASS** release string match |
| Raw kernel binary SHA-256 | `a4be3803f1be533ad91e70be1be99a30c0f470bac2e0e6bc672e852ccb417eb5` | `9b1bc8f748afbda863505f01e27c9eaf6bc2e489c048198e006a5f5f6813fdc1` | **WARNING** distinct binaries; not a compatibility verdict |

Stock commands: `lz4 -t` and `lz4 -d` on AP-extracted `boot.img.lz4`; `dd` section extraction using the v2 header (`page_size=2048`, `kernel_size=15842433`); `gzip -t kernel.gz`; `gzip -dc kernel.gz`; `xxd -p -s 56 -l 4 kernel.uncompressed`; `strings kernel.uncompressed | grep 'Linux version '`. The stock input and outputs are detailed with hashes in `BOOT_IMAGE_REPORT.md`.

CI commands: run `gh run download 49133980306 --repo inzaahop-dot/gta7lite-kernel-ksunext --name t225-beye4-kernelsu-compile-only`; then `sha256sum Image.gz kernel-config kernel-config-stock-baseline`; `gzip -t Image.gz`; `gzip -dc Image.gz`; inspect Image magic at offset `0x38` and release string with `strings`. `Image.gz` and config hashes are recorded in `SHA256SUMS.txt`.

## Configuration comparison

- CI result: **success / compile-only**, run [49133980306](https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/49133980306), branch `work/t225-beye4-c106-compile-preflight`.
- Build release: `4.19.191-28847731-abT225XXSBEYE4`.
- Config: `CONFIG_ARM64=y`, `CONFIG_MTK_PLATFORM="mt6765"`, `CONFIG_MODULES=y`, `CONFIG_MODVERSIONS=y`, `CONFIG_KSU=y`, `CONFIG_KSU_MANUAL_HOOK=y`.
- Stock embedded config was recovered from the verified uncompressed stock kernel using `IKCFG_ST` offset 17,937,528 and `IKCFG_ED` offset 17,973,420; its gzip stream passed `gzip -t`. Output `stock.config`: 158,701 bytes, SHA-256 `f5bd65e8a5afd0aafefcd66923f13ab752c4b531e8a34ad3e57017f735adf984`.
- Config comparison normalized only symbol assignment lines (`CONFIG_...=` and `# CONFIG_... is not set`) by sorting them before `diff -u`, avoiding differences from textual Kconfig ordering/comments. CI `kernel-config-stock-baseline` (SHA-256 `f3c1abb890b372979932b3f629e821790f4d7b01438792115107bea9fd70252c`) differed from actual stock only by explicitly adding `# CONFIG_KSU is not set`; no non-KSU symbol changes appeared. CI `kernel-config` (SHA-256 `635706796289b723ce5ad748a5024e07ca0078081ba05ca8723cf67399f45009`) differed from actual stock in six KSU entries only: `CONFIG_KSU=y`, `CONFIG_KSU_MANUAL_HOOK=y`, and four KSU options disabled. `diff` exit code 1 was handled as the expected result for non-identical configs; unexpected errors were not treated as differences.
- Normalized diff outputs: stock vs CI baseline SHA-256 `6c5e5cd4b02b629dd904926dc2a383aa9e35b41a6d4712c706a5b53b89a684fc`; stock vs CI KernelSU config SHA-256 `78faaee0a9a218dc8f5b307c0511bd0682486e7ebe39009dcb79d45a3ede0a8a`.
- Workflow artifact manifest explicitly says **no boot image or flashable package created**.
- Stock-config vs KSU config report: exactly six KSU option differences, zero non-KSU differences.
- `Module.symvers` and `Module.symvers-stock-baseline` are byte-identical; each is 699,151 bytes and SHA-256 `c9121ab512d2286ca2c43ecc513b23975e0d7ecba9119362578277bb4816fd3b`.
- `modules.order` and `modules.order-stock-baseline` are byte-identical.
- 9 generated `.ko` files are ELF64/AArch64 and carry the expected `4.19.191-28847731-abT225XXSBEYE4` vermagic. `MODPOST` succeeded. Runtime loading and exact stock super-partition module membership were not tested.
- Artifact `module-preflight-summary.txt` (SHA-256 `f7067f05be86435528f509149a6b64340a46aad1f657aa8b161d09e53d2afa74`) reports all nine checks passed. Downloaded module files were independently inspected with `readelf -h` and `readelf -p .modinfo`; those commands returned `ELF64`, `AArch64`, and the expected vermagic for each module:

| Module file | SHA-256 |
|---|---|
| `modules/drivers/mmc/host/sdhci-pltfm.ko` | `0eb9d0b4a4e8e1ab4bfae327661c96cde9d4a562bd6abef3e7b5691e33a184c4` |
| `modules/drivers/mmc/host/sdhci.ko` | `730c4639b7d10ad32dba27aa04f5cc50f48d52309c5747006aee1fd286e7b858` |
| `modules/drivers/power/supply/mt6359_battery.ko` | `f097e58cf8ee48c85752972221cb95c92482cb553bd80a71c37da3815c106520` |
| `modules/drivers/tty/serial/8250/8250_of.ko` | `f27f03ce11289a98c693c99b1e9da98d75e160051a714fa72b6da77cc880fb1b` |
| `modules/drivers/usb/gadget/udc/dummy_hcd.ko` | `4763832802712ecebb15dc48aaece2f07305687eb9a07e7ae483f2f6d6238a3e` |
| `modules/kernel/trace/trace_mmstat.ko` | `3f6aa6892e777c86f39a1829c40e6d5fabedcfaabe4a591d7edcd926e775650d` |
| `modules/net/ipv4/tcp_htcp.ko` | `4bd701cbd9e92176b70c7882c3f1c6569a8085103af234cdc1ea0e69e9206f68` |
| `modules/net/ipv4/tcp_westwood.ko` | `25a45dbf89a35abdac5d63868a31628963ca2954bcef9b3c166dae66693fc0f6` |
| `modules/sound/soc/codecs/mt6359-accdet.ko` | `23fed7137957f428d12af340dcf6a3c4f03f878069c5a7ff9a0bc5d879436969` |
- KernelSU source is pinned to `e5f5ec998de88b9fc43c62cff8f7ae12d3f4800a`; run evidence records Stable manager target 3.4.2 / build 33355 / UAPI 5 and C106 manual-hook static checks.

## Device-tree comparison

- CI output `mt8768t_gta7lite_eur_open_00.dtb`: 37,357 bytes, SHA-256 `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`.
- It is an FDT **overlay**, not a standalone stock base DTB. Its strings include `Samsung,Tab-A7-Lite EUR OPEN 00` and `Mediatek,MT8768T`.
- CI overlay audit reports 61 root fragments, 9 nested local-fixup records, symbols and fixups.
- The main AP's `dtbo.img.lz4` passed full frame validation and decompressed to 41,632 bytes (SHA-256 `e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db`). Its Android DT table contains one 37,357-byte entry at offset 64; the extracted FDT entry SHA-256 is exactly `6356171bfcb08e6599e08c67a974a37ecf5f0056acc4519b05e3abe3992b3e31`, byte-identical to the CI overlay. The table total size is 37,421 bytes, leaving 4,211 trailing bytes in the decoded payload unexplained.
- Existing repository audit C8 records prior offline overlay application against a recovered stock MT6765 base FDT and 45/45 external fixup-name resolution. This structural evidence does not prove bootloader selection/order or device behavior.

The exact AP overlay payload and CI overlay are byte-identical, resolving the earlier uncertainty about their file contents. The overlay still must not be treated as a full base DTB; the unexplained DT-table tail, base-tree association, bootloader selection/order, and physical behavior remain open.

## Difference and risk notes

- The CI kernel is a distinct KernelSU-enabled build, not a byte-identical stock kernel.
- The build artifact does not include a complete `boot.img`, ramdisk, full stock base DTB container, or AVB-signed replacement.
- Artifact `duplicate-export-warnings.txt` (SHA-256 `4c634c3f51840cb41ae10922240439f5cd60ecde459428a10590eb5307fee309`) names duplicate exports `tpd_get_boot_mode`, `accdet_read_audio_res`, and `accdet_late_init`; provider/runtime behavior was not established.
- Artifact `vmlinux-program-headers.txt` (SHA-256 `99bfee5806f3b4153a7cb279283c37301190a4b51894340845f349cf48d2016a`) lists a LOAD segment at offset `0x010800` with `RWE` flags. This is a static report finding, not a runtime permission test.
- No kernel boot, KernelSU daemon/manager startup, SELinux behavior, module load, peripheral, suspend, modem, or recovery test has occurred.

**Comparison result:** stock and CI kernels share ARM64 architecture and release string; the actual embedded stock config and CI config differ only in KSU settings after symbol normalization; the AP overlay entry is byte-identical to the CI overlay. Their kernel binaries are distinct, and exact AVB acceptance, bootloader overlay selection, runtime behavior, and recovery remain **BLOCKED**.
