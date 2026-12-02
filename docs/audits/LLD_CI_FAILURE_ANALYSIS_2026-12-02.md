# LLD validation CI failure analysis — 2026-12-02

## Run 46882248767 (commit 97b26107)

The run downloaded and verified the pinned AOSP Clang r383902 toolchain (LLD 11.0.1), completed source/configuration and static ABI checks, then failed during the kernel build.

The decisive linker error in `kernel-build.log` was:

```
/bin/sh: .../toolchain/bin/ld.lldnLD=.../toolchain/bin/ld.lldn: not found
```

The generated `MAKEFLAGS` value had two LLD assignments joined by literal backslash-n text. Kbuild therefore attempted to execute a malformed linker path. This was a CI environment-encoding defect, not a kernel source/compiler diagnostic.

The run also emitted a source-relative Clang lookup warning for `../toolchain/clang/host/linux-x86/clang-r383902/bin/clang`. A compatibility symlink `source/toolchain -> $GITHUB_WORKSPACE/toolchain` is now created and checked before configuration/build.

## Run 46882388242 (commit cbc77a1)

This queued run failed earlier while extracting the downloaded Clang archive:

```
gzip: stdin: unexpected end of file
tar: Unexpected EOF in archive
```

The archive had a truncated download but the workflow previously did not enforce the known-good archive SHA-256 before extraction. A complete earlier download was verified as:

`be38a267c556f5dcca2ee2c3cadfc3d2775815c705ee7348207d6980caffceaf`

The download step now:
- rejects any cached archive whose SHA-256 differs from that pin;
- retries download and validates gzip integrity, tar listing, and SHA-256 before accepting it;
- only then extracts the archive.

## Current corrective changes

- Replace escaped multi-line `printf` environment writes with a single-line `MAKEFLAGS=LD=<absolute ld.lld path>` assignment.
- Export the same `MAKEFLAGS` in the current shell and verify a make invocation resolves the exact LLD path.
- Add and validate the source-relative toolchain compatibility symlink.
- Pin and validate the complete Clang archive before extraction.

These fixes are on the dedicated non-release branch `work/t225-beye4-lld-validation`. They do not change the release branch or the Build #263 artifact.

## Safety and scope

The workflow remains compile-only. Even a successful LLD build does not resolve the stock AVB descriptor mismatch for the modified boot image, does not prove bootloader acceptance, and does not constitute device runtime validation. No flashing is authorized by this report.

## Additional validation-scope correction

The first dedicated-branch run also skipped the stock-config ABI control, module_layout comparison, and Module.symvers comparison because those steps were conditionally enabled only on the original compile branch. The dedicated LLD branch has now been added to all of those step conditions. A successful KernelSU-only compile on the first attempt would therefore not have been treated as a completed stock-vs-KernelSU parity test.


## Run #278 — archive layout mismatch (2026-12-02)

- Run: https://github.com/inzaahop-dot/gta7lite-kernel-ksunext/actions/runs/46888851281
- Commit tested: `e38cafc016f9fc8deecbf10bf2dacd1316155651`
- Archive integrity check passed: pinned Clang archive SHA-256 `f598f1ecc1421ecde2195d6164bba200460a3271b45e2144c65639ddfa31c396`.
- Extraction succeeded. The archive layout places the executable tools directly under `toolchain/bin/`; the workflow incorrectly assumed the nested prebuilts checkout path `toolchain/clang/host/linux-x86/clang-r383902/bin/` contained the real binaries.
- Failure occurred at the explicit executable check, before Clang version checks, Kbuild configuration, or compilation. No kernel build was attempted in this run.
- Corrective commit: `bd842f01d5ed6d5bd0373311afa49b957305cf32`. The workflow now treats `toolchain/bin/{clang,clang++,ld.lld}` as canonical and creates compatibility symlinks at the nested Samsung Kbuild probe path. The source-relative probe path is explicitly tested.
- Validation status: workflow source change verified in GitHub. A new CI run has not yet been observed; LLD compilation and ABI parity remain unverified.
