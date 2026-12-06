# C29 — SM-T225 BEYE4 pre-flash readiness gate

Date: 2026-12-06

Status: **HOLD — compile-only evidence is not a flashable/boot-verified kernel.**

## Scope

This report consolidates existing static audits and CI artifacts for the Samsung Galaxy Tab A7 Lite LTE SM-T225, firmware BEYE4, Android 14, MT6765. It is a gate assessment, not an installation guide.

## Evidence matrix

| Area | Evidence | Result | What remains |
|---|---|---|---|
| Target identity | Stock build, kernel release, MT6765 config and T225 DTS | PASS for source targeting | No runtime confirmation on this tablet |
| Source provenance | Samsung OSRC archives pinned by SHA256; C27/C28 extracted source | PASS for byte identity of retrieved archives | Hashes are not Samsung signatures |
| PMIC DT | Stock FDT has MT6765 PWRAP → MT6357 → MT6357 EFUSE | PASS static compatible chain | Hardware probe and PMIC communication untested |
| PWRAP selection | Makefile selects `mtk-pmic-wrap.o` for `CONFIG_MTK_PLATFORM="mt6765"`; selected driver matches PWRAP and MT6357 compatibles | PASS static selection | No runtime driver probe evidence |
| EFUSE chain | MT6357 MFD obtains parent regmap; EFUSE child uses MFD regmap; generic EFUSE driver supports MT6357 compatible | PASS static source chain | NVMEM reads untested |
| Kernel build | Build #350 CI success; Image.gz/DTB/Module.symvers repeatability and static ELF checks from C22/C17 | PASS compile/static checks | No tablet boot |
| KernelSU integration | KSU symbols defined, no undefined KSU references in prior audit; six intended KSU config deltas, no unexpected non-KSU config deltas | PASS static integration audit | Root functionality on target untested |
| ABI/modules | 12,601 exports; no missing stock exports/shared CRC mismatch/conflicting duplicates; nine modules statically inspected | PASS static ABI review | Vendor module load/runtime compatibility untested; generated modules are not approved for packaging |
| DTBO | 45/45 fixups and offline overlay application | PASS offline structural check | Modem EINT semantics and hardware behaviour unresolved |
| AVB | Stock vbmeta signatures verified; modified boot candidate does not match stock boot descriptor | BLOCKED | No verified Samsung trust/enrollment path or accepted custom boot image |
| Boot/recovery | Tablet has Download Mode, no demonstrated custom recovery/fastboot path | BLOCKED | No proven safe recovery/rollback route for a failed boot |
| Runtime | No successful boot or hardware test on SM-T225 | NOT TESTED | Requires controlled validation outside this static audit |

## Hard blockers before any installation decision

1. **Boot-chain acceptance:** the modified kernel/boot payload has not been shown to satisfy the tablet's Samsung bootloader and AVB trust chain. Do not disable or bypass verification as a workaround.
2. **Recovery and rollback:** no proven, device-specific recovery path has been demonstrated. A bootloader-unlocked state alone does not establish a safe rollback procedure.
3. **Runtime compatibility:** no actual boot, PMIC/EFUSE probe, display, touch, storage, modem/SIM, suspend/resume, charging or thermal validation has been completed.
4. **Artifact identity:** the compile-only CI artifact is not a complete, verified Samsung boot image and is not approved for flashing.
5. **Module policy:** build-generated modules remain build evidence only. Do not copy them into vendor/system or attempt to load them based solely on static ELF checks.

## Gate decision

- Source/configuration preparation: **substantially advanced**.
- Compile and offline structural checks: **PASS within their stated scope**.
- Bootloader/AVB acceptance: **BLOCKED**.
- Recovery/rollback: **BLOCKED**.
- Runtime device validation: **NOT TESTED**.
- Flash readiness: **NO-GO / HOLD**.

No partition-writing commands, flashing payload, AVB bypass, or device modification is part of this report. Reassess only when independently verified boot-chain acceptance and a safe recovery/rollback path are established. Do not infer flash readiness from CI success.
