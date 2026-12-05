# SM-T225 PMIC module and duplicate-export resolution audit

Date: 2026-12-06  
Target: Samsung SM-T225 LTE, firmware T225XXSBEYE4, Linux 4.19.191  
Evidence baseline: Build #314, Actions run `47566408548`; source audit branch `work/t225-beye4-lld-validation`  
Audit branch: `audit/t225-pmic-export-resolution`

## Scope and safety boundary

This is a documentation-only, static audit. It does not modify kernel source, Kconfig, the active Build #319 workflow, device partitions, boot images, or firmware. No flashable package is created.

The two MT6359 modules are retained as requested:
- `mt6359_battery.ko`
- `mt6359-accdet.ko`

This report does not recommend deleting either driver or changing the captured stock configuration.

## 1. Build #314 evidence

The Build #314 artifact reports:
- Kernel release: `4.19.191-28847731-abT225XXSBEYE4`
- Both MT6359 modules are ARM64 ELF modules.
- Both modules carry matching target `vermagic`.
- MODPOST completed, and module ABI checks passed.
- The stock-control and KernelSU configurations reproduce the same three duplicate-export warnings.

The module metadata and compile checks establish that the modules were built for the target kernel ABI. They do not establish that Samsung's runtime module loader will accept them or that their drivers bind to the live hardware.

## 2. Exact duplicate providers

The archived provider audit identifies these duplicate export pairs:

| Export | Built-in provider | Module provider | CRC |
|---|---|---|---|
| `tpd_get_boot_mode` | `vmlinux` | `mt6359_battery.ko` | `0x9a80b8a9` |
| `accdet_read_audio_res` | `vmlinux` | `mt6359-accdet.ko` | `0x3746acd8` |
| `accdet_late_init` | `vmlinux` | `mt6359-accdet.ko` | `0x80c9cb7b` |

CRC equality indicates matching MODVERSIONS type information. It is not proof of loader acceptance or runtime equivalence.

The warnings occur in both the stock-config control and KernelSU build. They are therefore not shown to be caused by KernelSU.

## 3. Source-level root cause

### Battery

The captured Makefile builds the same common object list into both PMIC aggregates:

```make
mt6357_battery-objs := ... mtk_battery.o ...
mt6359_battery-objs := ... mtk_battery.o ...
```

The common `mtk_battery.o` implementation provides `tpd_get_boot_mode`. Because the object is included in both aggregates while MT6357 is built-in and MT6359 is a module, the same exported name appears in both providers.

**Implication:** simply removing the MT6359 driver or changing its hardware match is not an appropriate resolution. The common-object/export ownership needs a source-level design that preserves the required MT6359 driver while providing the shared exported API only once.

### ACCDET

The MT6357 and MT6359 ACCDET source files independently define and export:
- `accdet_read_audio_res(unsigned int)`
- `accdet_late_init(unsigned long)`

The earlier source comparison records byte-identical function bodies, and Build #314 records matching CRCs. The mixed configuration builds MT6357 ACCDET into the kernel and MT6359 ACCDET as a module.

**Implication:** the MT6359 driver can remain present while its duplicate export ownership is reviewed separately. A conditional export or common implementation is only a candidate design; it must not be applied until all in-tree and out-of-tree consumers and the exact source call sites are traced.

## 4. Device-tree evidence and limits

The source audit records the SM-T225 LTE board path as using the MT6357 PMIC description:
- target base DTS includes `mediatek/mt6357.dtsi`;
- the PMIC node is compatible with `mediatek,mt6357`;
- target codec configuration is `mt6357`.

This identifies the primary PMIC path in the audited target DTS. It does **not** prove that the MT6359 compatibility modules are unnecessary, nor does it disprove an alternate platform, firmware service, or vendor compatibility requirement. Per the project decision, both MT6359 drivers remain enabled and retained.

The available vendor `modules.load` inventory did not list these two files. That inventory alone is not a complete runtime dependency map.

## 5. Samsung loader constraint

The previously archived review of Samsung's matching `source/kernel/module.c` reports that `verify_export_symbols()` checks a candidate module's exported names against the existing kernel export namespace and returns `-ENOEXEC` on a duplicate before module state becomes `COMING`.

This is a source-derived loader constraint, not a live device test. The next safe step is to re-open the exact source revision and confirm the code path against the exact Build #314 source archive before making any proposed source change.

## 6. Remediation candidates — not applied

1. **Battery common object:** inspect every caller and export consumer of `tpd_get_boot_mode`; design one canonical provider for the common implementation while retaining the MT6359 battery driver. Avoid linking the same exporting object into both aggregate modules.
2. **ACCDET exports:** inspect all consumers of the two ACCDET interfaces. If the built-in MT6357 implementation is the canonical provider for this configuration, evaluate suppressing only the duplicate MT6359 exports while retaining the MT6359 driver and its internal functions.
3. **Alternative shared implementation:** if both variants need the same public functions, move the common API into one dedicated common object/provider and ensure the two variant drivers consume it without re-exporting duplicate names.
4. For each candidate, require a clean stock-control and KernelSU compile, zero duplicate exports, unchanged required module presence, complete `Module.symvers`/CRC review, module dependency inspection, and a fresh static package audit.

No candidate is approved yet. The exact source files and complete consumer graph are not included in the repository evidence snapshot, so a safe source patch cannot be authored from the current evidence alone.

## 7. Build #319 isolation

Build #319 is a separate workflow run at commit `384af15e3df031132f41141eef4b7700d7017b2f`. This report is committed only on `audit/t225-pmic-export-resolution`, created from that commit. No workflow was dispatched, rerun, cancelled, or edited.

## Verdict

- MT6359 driver files retained: **YES**
- Target ARM64/vermagic compile checks: **PASS**
- Duplicate export pairs: **CONFIRMED**
- Samsung loader duplicate rejection: **SOURCE-AUDIT EVIDENCE; runtime untested**
- Safe source-level fix selected: **NOT YET**
- Device runtime module load: **NOT TESTED**
- Flash/release readiness: **HOLD**

The immediate engineering task is a source-complete consumer and export-ownership trace, not disabling the PMIC modules or suppressing MODPOST warnings.
