# C9-C — stock vs KernelSU Next kernel configuration

Date: 2026-12-13
Target release: `4.19.191-28847731-abT225XXSBEYE4`
Scope: static comparison of configuration files only; no build, no boot.

## Inputs

| Config | Origin | Size | SHA-256 |
|---|---|---:|---|
| Stock device config | Embedded `IKCFG_ST..IKCFG_ED` gzip inside the stock boot kernel (`kernel.gz` → `Image`) | 158,701 | `f5bd65e8a5afd0aafefcd66923f13ab752c4b531e8a34ad3e57017f735adf984` |
| CI KernelSU build config | `kernel-config` from CI run 49133980306 / `fcc51e78` | 158,909 | `635706796289b723ce5ad748a5024e07ca0078081ba05ca8723cf67399f45009` |
| CI stock-config control build | `kernel-config-stock-baseline` from the same run | — | `f3c1abb890b372979932b3f629e821790f4d7b01438792115107bea9fd70252c` |

Normalization used for comparison:

```sh
grep -E '^(CONFIG_|# CONFIG_)' "$cfg" \
  | sed 's/^# \(CONFIG_[A-Za-z0-9_]*\) is not set$/\1=n/' | sort -u
```

The stock boot kernel's embedded config was recovered from the shipped boot image
(`IKCFG_ST..IKCFG_ED`), not from the source tree.

## Comparison

Line counts after normalization: stock 4,757; CI KernelSU 4,763; CI stock control 4,758.

`diff` of stock vs CI KernelSU contains exactly six added lines and no removed or changed
lines:

```
+CONFIG_KSU=y
+CONFIG_KSU_ALLOWLIST_WORKAROUND=n
+CONFIG_KSU_DEBUG=n
+CONFIG_KSU_DISABLE_MANAGER=n
+CONFIG_KSU_DISABLE_POLICY=n
+CONFIG_KSU_MANUAL_HOOK=y
```

`diff` of the CI stock-config control vs the CI KernelSU build contains exactly the same
six additions plus the removal of `CONFIG_KSU=n`. The CI parity audit independently reports
`Changed options: 6`, `Unexpected non-KSU changes: 0`, `RESULT: PASS`.

Both builds keep `CONFIG_LOCALVERSION` unchanged and set the release string explicitly so
that `uname -r` is exactly `4.19.191-28847731-abT225XXSBEYE4`, as confirmed in
`kernel-release-final-audit.txt` and `kernel-release-config-audit.txt`.

## Interpretation

Within the analysed artifacts, the KernelSU Next build differs from the stock configuration
only by the six `CONFIG_KSU*` options. There is no non-KSU configuration drift. This is a
controlled-baseline result: the source tree is a workflow-prepared Samsung OSRC tree, not a
pristine authenticated Samsung source drop.

## Result

**PASS (configuration parity, zero unexpected non-KSU changes).**
