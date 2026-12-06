# C25 — Exact stock FDT EFUSE compatible reconciliation

## Scope

Resolve the open C24 question: whether the recovered SM-T225 stock base FDT contains a PMIC EFUSE node matching the built-in MT6359 EFUSE driver's compatible strings.

This is a read-only binary inspection. No kernel configuration, DTS, DTBO, image, partition, or device state was changed.

## Exact input identity

The Build #350 artifact contains `mt6765-base.dtb` (407,313 bytes). Its SHA-256 is:

`9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`

This exactly matches the recovered stock base FDT hash recorded in C8. The artifact's merged LTE tree `mt6765-plus-gta7lite-lte.dtb` is 433,193 bytes and has SHA-256:

`ce36fdc9102c9359a567efd9114f787a502a42f0adfa693454574a3b4f896933`

The first file is the stock base FDT, not the merged overlay result. The two are kept distinct in this audit.

## Method

Parsed the FDT header and structure block directly from the exact-hash base DTB. Walked BEGIN_NODE / END_NODE / PROP tokens, decoded property names from the strings block, and recorded every node with an EFUSE-related path or compatible value.

This is a structural property inspection only. It does not execute the Linux driver or prove runtime probe success.

## Findings

The exact recovered stock base FDT contains:

- Node path: `/pwrap@1000d000/main_pmic/pmic_efuse`
- `compatible = "mediatek,mt6357-efuse"`
- `#address-cells = <1>`
- `#size-cells = <1>`
- `phandle = <0x28>`
- No explicit `status` property was present on this node; under normal OF conventions, absence does not mark the node disabled.

The exact stock base FDT does **not** contain the string `mediatek,mt6359-efuse` in its FDT strings/structure data, and no node with that compatible was found.

Other EFUSE-related nodes are unrelated to the PMIC driver match:
- `/efuse_dbg@10004000`, compatible `mediatek,efuse_dbg`
- `/efuse@11c50000`, compatible `mediatek,devinfo`

The merged LTE tree retains the MT6357 EFUSE compatible and likewise has no MT6359 EFUSE compatible.

## Reconciliation with C24

C24 established that the Build #350 kernel contains the built-in NVMEM driver object `kernel/drivers/nvmem/nvmem-mt6359-efuse.ko`, and that its OF match table includes both `mediatek,mt6359-efuse` and `mediatek,mt6357-efuse`.

C25 now supplies the missing exact target-FDT evidence: the recovered SM-T225 stock tree advertises the **MT6357** EFUSE compatible, not the MT6359 compatible. Therefore the built-in driver's MT6357 match entry is the one relevant to this FDT; the presence of the driver's MT6359 match string in the kernel is generic driver capability, not evidence that the tablet has an MT6359 EFUSE node.

This also means the generic MT6359 driver name and the MT6357 compatible must not be conflated. The exact binding match is determined by the driver's OF match table and the DT compatible string, not by the C source filename alone.

## What this proves / does not prove

**Proven by exact-hash static evidence**
1. The inspected base DTB is byte-identical by SHA-256 to the recovered stock base FDT recorded in C8.
2. The stock PMIC EFUSE node advertises `mediatek,mt6357-efuse`.
3. No `mediatek,mt6359-efuse` compatible exists in that stock base FDT.
4. The merged LTE FDT retains the MT6357 compatible and has no MT6359 EFUSE compatible.

**Not proven**
1. Whether the MT6357 EFUSE driver successfully probes on the tablet at runtime.
2. Whether the EFUSE node's parent/regmap/clock dependencies are all satisfied on the running firmware.
3. Whether NVMEM cells are consumed successfully by all dependent drivers.
4. Whether KernelSU Next boots or operates on the tablet.

## Decision

- Keep the stock `CONFIG_MT6359_EFUSE`-related build behavior unchanged for now: C24 showed this is built into the kernel and C25 shows the generic driver's MT6357 match is applicable to the stock FDT. Do not remove the driver solely because its object filename contains `mt6359`.
- Do not add or package separate MT6359 battery or ACCDET modules; the duplicate-export and stock-module evidence from C23 remains unchanged.
- No DTS/Kconfig/source changes are justified by this audit.
- Device and release readiness remain **HOLD**. This is static FDT binding evidence, not a boot test.

## Reproducibility

Input: Build #350 artifact `t225-build350.zip`, entry `mt6765-base.dtb`.

Expected SHA-256:
`9ac06b5fe9af0360edc146519b618fdddd0bb204fed6ccc74188a0a9caf5db52`

The inspection can be reproduced with any standards-compliant FDT parser by walking the structure block and listing node paths and `compatible` properties. The parser used here checked the FDT header's total size and structure/string block offsets before traversal.
