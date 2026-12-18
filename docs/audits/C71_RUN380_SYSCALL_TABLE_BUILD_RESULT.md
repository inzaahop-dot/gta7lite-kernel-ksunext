# C71 — T225 BEYE4 KernelSU Next syscall-table build result

**Date:** 2026-12-18
**Workflow:** https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/50321429822
**Build commit:** c241bd77515d5c4d57e27ce33c9460e433e0e644
**Branch under test:** work/t225-beye4-lld-validation
**Target:** Samsung SM-T225 LTE, Android 14 BEYE4, Linux 4.19.191
**Disposition:** Compile and static artifact gates PASS; project remains HOLD / NO-GO for device use.

## 1. Workflow result

GitHub Actions job compile-ksu-kernel completed with conclusion success. All 39 job steps completed successfully, including repository validation, stock-config ABI control build, KernelSU Next compile, corrected config parity check, matched object/ELF/Module.symvers comparisons, final KernelSU symbol audit, and artifact upload.

## 2. Artifact provenance and integrity

- Artifact: t225-beye4-kernelsu-compile-only
- Artifact ID: 17240960959
- Archive size: 63,006,609 bytes
- GitHub artifact digest and locally verified SHA-256: b1cce01abbd40a588d7584b5fdaac4cb68d7976e0dd45fff5080af654868e976
- ZIP integrity test: PASS.

## 3. Kernel output checks

- Kernel release exactly matches BEYE4: 4.19.191-28847731-abT225XXSBEYE4.
- KernelSU Image.gz decompresses successfully to 32,649,232 bytes; ARM64 Image magic is present at offset 0x38.
- Compatibility-control and stock-config baseline images also pass gzip integrity.
- KernelSU image is 196,608 bytes larger than matched compatibility-control image; compressed delta is 61,499 bytes.
- Nine archived modules are AArch64 and have matching target vermagic.
- modules.order and Module.symvers are archived.
- This is an unwrapped kernel Image output, not a boot image.

## 4. Configuration and ABI comparison

The stock-config control and KernelSU config differ in eight KSU-prefixed options only. The audit reports zero unexpected non-KSU configuration changes.

Stock-config and KernelSU Module.symvers each contain 12,601 exported symbols: zero stock symbols missing from KernelSU, zero shared CRC mismatches, zero KernelSU-only symbols, and zero conflicting duplicate names. module-symtypes.diff is empty.

## 5. KernelSU link evidence

The final linked AArch64 ELF contains 283 defined ksu_* symbols and zero undefined ksu_* references.

Present syscall-table-hook symbols: ksu_syscall_table_hook_init, ksu_syscall_table_hook_exit, ksu_handle_execve_sucompat, ksu_handle_execveat_sucompat_user, ksu_handle_faccessat, and ksu_handle_stat.

Selected mode: CONFIG_KSU_SYSCALL_TABLE_HOOK=y. Manual hook mode and prior C104 manual syscall patches are not enabled.

## 6. Matched ELF and linker evidence

The matched control and KernelSU ELF files each contain 18 PT_LOAD segments. All 18 segment permission flag sets match.

The .text PT_LOAD is RWE in both builds, so this static RWE flag is not unique to KernelSU. This does not establish live page-table permissions. The source-level ARM64 read-only transition audit passes, but runtime memory permissions remain unmeasured.

Four matched core objects have identical sizes: fs/namespace.o, kernel/seccomp.o, security/selinux/hooks.o, and security/selinux/selinuxfs.o.

Three duplicate-export MODPOST warnings remain for tpd_get_boot_mode, accdet_read_audio_res, and accdet_late_init. The same duplicate-export condition was observed in the stock/control baseline; provider/runtime resolution is not established by this build.

## 7. Scope limits and remaining gates

This proves compilation and the listed static artifact properties only. It does not prove runtime KernelSU initialization or manager handshake, runtime syscall interception or 32-bit compat behavior, module loading on the tablet, peripheral/suspend/resume/boot stability, AVB acceptance, a trusted signing path, or a tested recovery route.

The archive manifest confirms no boot image or flashable package was created and no device operation was performed.

**Final status: compile-only PASS. Device-use status remains HOLD / NO-GO. Do not treat this artifact as installable firmware.**
