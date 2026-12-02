# SM-T225 BEYE4 uploaded firmware archive inventory

Date: 2026-12-01  
Target firmware: `T225XXSBEYE4`  
Purpose: determine whether the user-provided archives contain the stock vendor partition or module-load metadata.

## Input files

Both files were already attached to the conversation and were re-materialized for offline inspection.

- `Ap.7z`
  - Size: 50,304,346 bytes
  - SHA-256: `54311facc2e30f6dc08414d507e9cb73bc12f011b750f4ac0fcdbc9360d791d8`
- `Download.7z`
  - Size: 350,847,597 bytes
  - SHA-256: `e7faa0898e3c7612a2fc4c9323d5cd56d81f39b80927cd3d2440a93c29f87399`

## Ap.7z inventory

The archive contains 11 entries:

- `boot.img.lz4`
- `dtbo.img.lz4`
- `gz-verified.img.lz4`
- `recovery.img.lz4`
- `scp-verified.img.lz4`
- `spmfw-verified.img.lz4`
- `sspm-verified.img.lz4`
- `tee-verified.img.lz4`
- `tzar.img.lz4`
- `vbmeta.img.lz4`
- `vbmeta_system.img.lz4`

No `super.img`, `vendor.img`, `vendor_boot.img`, `system.img`, `product.img`, or `odm.img` is present.

## Download.7z inventory

The archive contains four nested TAR.MD5 packages:

- `BL_T225XXSBEYE4_...tar.md5`
- `CP_T225XXSBEYE4_...tar.md5`
- `CSC_OXM_T225OXMBEYE4_...tar.md5`
- `HOME_CSC_OXM_T225OXMBEYE4_...tar.md5`

Their nested member inventories were also inspected:

- BL: `preloader.img.lz4`, `lk-verified.img.lz4`, `param.bin.lz4`, `up_param.bin.lz4`, `efuse.img.lz4`, `vbmeta.img.lz4`, `grd_fw.img.lz4`.
- CP: `md1img.img.lz4`.
- CSC: `GTA7LITE_EUR_OPEN.pit`, `cache.img.lz4`, `omr.img.lz4`, `prism.img.lz4`, `optics.img.lz4`, and FOTA metadata.
- HOME_CSC: `cache.img.lz4`, `prism.img.lz4`, `optics.img.lz4`, and download metadata.

Neither CSC package contains the dynamic `super` partition or a vendor image. No nested package contains `modules.load`, `modules.dep`, or `modules.alias`.

## Conclusion

The supplied `Ap.7z` is an AP image subset that omits the super partition. `Download.7z` supplies BL, CP, CSC, and HOME_CSC, but no AP TAR.MD5 containing `super.img.lz4`. Together, these two archives do not contain the stock vendor partition or its module metadata.

Therefore the stock module-load policy cannot be established from the available uploads. This is a confirmed evidence gap, not evidence that the MT6359 modules are unused. The duplicate-export loader risk established in the separate Samsung source audit remains conditional on whether the vendor image requests those modules.

To close this gate, the missing source is the stock `super.img.lz4` (or an extracted `vendor.img`) from the matching BEYE4 AP package. No source/config changes or device operations were performed during this inventory.
