# C7 — blockers and safe next gate

## Final status: BLOCKED

No confirmed incompatibility was established by this C7 read-only work. Compatibility and install readiness are nevertheless **not proven**.

## Confirmed static results

- Main AP internal TAR.MD5 consistency, AP/member hashes, full `super.img.lz4` and `dtbo.img.lz4` decoding.
- Android sparse-super structure and CRC-checked conversion; LP geometry, metadata-table checksums, five unsuffixed linear partition entries, and extent/group/device bounds.
- Ext4 magic at each of the five AP logical partition extent starts.
- Single AP DTBO entry and exact SHA-256 identity with the recorded CI EUR OPEN overlay.
- AP stock base FDT hash is identical to the C8/C9 stock/CI MT6765 base; prior C8 evidence records 45/45 external fixup names resolved and offline `fdtoverlay` exit 0.

## Open blockers

1. **Logical partition contents/properties — BLOCKED.** The available phone tools lacked a usable ext4 reader (`debugfs`, `tune2fs`, and working `e2fsck`). Ext4 magic is not a filesystem integrity check and does not provide Android properties. Do not infer firmware release, product SKU, or vendor ABI from partition names.
2. **DTBO tail — BLOCKED.** The 4,211 bytes after Android DT table `total_size` are nonzero and contain `cert1`/`cert2` and Mediatek/certificate-like strings, but the vendor format and cryptographic validation are unknown.
3. **SKZ versus EUR OPEN — WARNING/BLOCKED.** The firmware AP basename is SKZ; the sole DTBO entry's compatible includes `Samsung,Tab-A7-Lite EUR OPEN 00`. Exact payload identity to the CI EUR overlay does not prove that the SKZ bootloader selects or accepts it.
4. **AVB trust and custom boot acceptance — BLOCKED.** C12 reports local root/system signature checks and five logical hashtrees passing against the exact same decoded sparse-super digest. It does not establish a Samsung trust anchor or acceptance of a modified boot image. `prism`/`optics` hashtrees remain inconclusive because sparse `DONT_CARE` data is absent.
5. **Exact-device validation — BLOCKED.** All Android commands ran on TECNO LH7n, not the Samsung SM-T225. Bootloader selection, boot, recovery, KernelSU runtime, module loading, radio, display, touch, and other hardware behavior are untested.
6. **Recovery readiness — BLOCKED.** No tested restoration path for a modified boot has been established.

## Safe decision

Continue only with read-only evidence collection: obtain a trustworthy ext4 inspection tool for properties, and a documented parser/validator for the DTBO trailer and Samsung's region/overlay selection. Keep the physical SM-T225 unmodified. No boot image, flash package, partition write, or install attempt is authorized by these results.

Excluded inputs: `AVB-HEX-DUMP.txt` and `no recavery/AP.tar`. All C7 firmware extraction used the named main AP only.
