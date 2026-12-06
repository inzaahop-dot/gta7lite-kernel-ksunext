# C70 — Upstream Kconfig cross-check for MT6359 ACCDET

Date: 2026-12-06  
Target under audit: Samsung SM-T225 LTE / T225XXSBEYE4 / MT6765  
Scope: compare the unresolved Samsung-source Kconfig question against a public upstream Linux Kconfig reference. This is corroborating background only, not a substitute for the exact Samsung source revision.

## Evidence checked

Public upstream Linux `sound/soc/codecs/Kconfig`:
- Gitiles source: https://kernel.googlesource.com/pub/scm/linux/kernel/git/lftan/linux/+/refs/heads/master/sound/soc/codecs/Kconfig
- Blob shown by Gitiles: `0f9d71490075f7cdd330367db5f8a8d7be2291e1`
- Relevant lines in the retrieved source: `SND_SOC_MT6359` and `SND_SOC_MT6359_ACCDET`.

The upstream entries declare both symbols as tristates and give `depends on MTK_PMIC_WRAP`. The ACCDET help text describes it as an MT6359 accessory-detection driver. In this upstream file, the symbol entries do not contain a `default` or `select` clause.

## What this tells us

1. In this upstream Kconfig snapshot, enabling `MTK_PMIC_WRAP` makes the MT6359 ACCDET option available; it does not, by itself, force the option to `m`.
2. Therefore a config value of `CONFIG_SND_SOC_MT6359_ACCDET=m` cannot be explained solely by that `depends on` line. It must come from an explicit configuration choice, a default/selection elsewhere, or a downstream Samsung/MediaTek Kconfig difference.
3. This is consistent with the C66 observation that the option was already present in both stock-baseline and KSU-generated config files, but it does not establish how the exact target source tree selected it.
4. The public upstream Kconfig is not authenticated as the exact Samsung OSRC release-13155 source used for the target build. It must not be used to change the target config.
5. The corresponding exact-source provenance for `CONFIG_BATTERY_MT6359` remains unresolved. The current public search did not return a reliable exact Kconfig entry for that symbol.

## Combined disposition

- C66 remains PARTIAL / BLOCKED for exact Samsung Kconfig provenance.
- C67 confirms that the MT6359-named EFUSE driver also supports the MT6357 EFUSE compatible; that option must be treated separately.
- C68/C69 strengthen the static evidence that the target PMIC/ACCDET path is MT6357, and that the generated MT6359-named ACCDET module is not proven to be part of the target stock module set.
- C70 narrows the generic upstream explanation but does not close the Samsung downstream source gap.

No configuration changes or new builds are made or recommended from this cross-check.

## Result

**C70: BACKGROUND PASS / TARGET PROVENANCE STILL BLOCKED.** The upstream Kconfig entry has a dependency, not an automatic selection, but exact Samsung/MediaTek downstream Kconfig must be inspected before assigning the actual selection mechanism.

**Overall project status remains HOLD / NO-GO.** AVB acceptance, verified recovery/rollback, and runtime validation on the exact tablet remain unproven. All current artifacts are static audit or compile-only evidence. No device-write operation was performed.
