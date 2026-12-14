# C19 — RELR Kconfig capability detection root-cause audit

Date: 2026-12-06  
Target: SM-T225 LTE / gta7lite / T225XXSBEYE4 / Linux 4.19.191  
Evidence baseline: Build #346 (run `47662096402`) and repeat Run #349 (`47666649017`)  
Branch: `audit/c19-relr-root-cause`  
Scope: explain the observed stock/build `CONFIG_TOOLS_SUPPORT_RELR` delta using the committed CI diagnostic and the Linux Kconfig/probe implementation. No kernel source, device, or partition changes.

## Executive result

**LIKELY ROOT CAUSE IDENTIFIED; FINAL KCONFIG A/B CONFIRMATION STILL OPEN.**

The stock captured configuration has `CONFIG_TOOLS_SUPPORT_RELR=y`, while the generated CI configuration has the symbol absent. The workflow's dedicated diagnostic reports:

- Default Kbuild tool set: probe exit 1
- Pinned LLVM `nm` + LLVM `objcopy`: probe exit 0
- Result: `LLVM_TOOLS_PASS_DEFAULT_TOOLS_FAIL`

The RELR probe does more than check compiler and linker support. It also runs the selected `NM` on a tiny linked ELF and requires that the tool emit no diagnostic on stderr. GNU `nm` versions that warn about RELR sections can therefore fail the probe even when the compiler and linker produced the RELR ELF successfully. The LLVM `nm` path passes the same probe.

The workflow's Kconfig `olddefconfig` commands pass `CC`, `CROSS_COMPILE`, and host compiler variables, but do not explicitly pass `NM` and `OBJCOPY` as the pinned LLVM tools. The separate diagnostic explicitly tests both the resolved default tool set and the pinned LLVM pair. This makes the default-tool false negative the strongest explanation for the missing config symbol.

## Evidence

### 1. Stock versus generated config

The committed stock-vs-build config comparison records:

- Stock: `CONFIG_TOOLS_SUPPORT_RELR=y`
- Build: `CONFIG_TOOLS_SUPPORT_RELR` absent

This is a single tool-capability config delta outside the five KSU-specific config additions/changes.

### 2. Actual workflow probe

The Build #346 evidence file `relr-toolchain-diagnostic.txt` records:

```
DEFAULT_PROBE_EXIT=1
LLVM_PROBE_EXIT=0
RESULT=LLVM_TOOLS_PASS_DEFAULT_TOOLS_FAIL
```

The diagnostic resolves Kbuild's default `CC`, `LD`, `NM`, and `OBJCOPY`; then it reruns the same script with the pinned LLVM `nm` and `objcopy`. The compiler and linker are held constant between those two runs.

### 3. Kconfig semantics

The Linux 4.19 Kconfig definition uses:

```
config TOOLS_SUPPORT_RELR
    def_bool $(success,env "CC=$(CC)" "LD=$(LD)" "NM=$(NM)" "OBJCOPY=$(OBJCOPY)" $(srctree)/scripts/tools-support-relr.sh)
```

This is a dynamically evaluated capability test. The symbol's value is the success/failure result of the script under the tools passed into Kconfig; it is not simply copied from the original `.config`.

### 4. Probe semantics

The RELR probe:

1. Compiles a small object with the selected `CC`.
2. Links it as a shared object using `LD` and `--pack-dyn-relocs=relr`.
3. Runs `NM` on the linked file and requires no stderr diagnostic.
4. Converts the file using `OBJCOPY`.

Thus the observed default-vs-LLVM result is consistent with a GNU `nm` diagnostic causing the Kconfig capability expression to evaluate false, while the LLVM pair succeeds.

## Root-cause assessment

| Hypothesis | Assessment |
|---|---|
| Clang cannot compile RELR test object | Not supported by evidence; both probes use the same compiler and the LLVM-tool probe passes |
| Linker cannot emit RELR | Not supported by evidence; both probes use the same resolved linker and the LLVM-tool probe passes |
| GNU/default `nm` causes probe failure | Strongly supported by the probe design and the default-vs-LLVM result |
| `CONFIG_TOOLS_SUPPORT_RELR` was manually removed | Not established; Kconfig dynamically recomputes it |
| RELR is actually emitted in the final kernel image | Not established by this audit |
| Missing symbol changes kernel runtime behavior | Not established; requires checking all source references and the final build path |

The exact resolved default `NM` and `OBJCOPY` paths were subsequently confirmed in Build #346's archived diagnostic. See [C21 — Kbuild RELR tool-selection trace](C21-KBUILD-RELR-TOOL-SELECTION-TRACE.md). The root cause is confirmed at the tool-selection layer; the Kconfig A/B result remains open.

## What is required to close C19

A narrowly scoped, non-device Kconfig A/B check is still needed:

- Start from the same captured stock config and exact source tree.
- Run Kconfig `olddefconfig` once with the currently resolved default tools.
- Run it again in a separate output directory with the pinned LLVM `nm` and `objcopy` explicitly supplied, keeping compiler and linker identical.
- Record the resolved tool paths and resulting value of `CONFIG_TOOLS_SUPPORT_RELR`.
- Compare the complete resulting configurations and verify whether this is the only changed symbol.
- Inspect source references to `CONFIG_TOOLS_SUPPORT_RELR` and the final link command before deciding whether to alter the normal build environment.

Do not force the symbol to `y` with `scripts/config` and do not infer safety from the standalone probe alone. The intended outcome is to make Kconfig detect the same actual tool capability as the stock config, not to bypass the capability check.

## Gate update

| Gate | Result |
|---|---|
| Stock RELR config value | `y` |
| Current CI generated RELR config value | absent |
| Default tool RELR probe | FAIL |
| Pinned LLVM `nm`/`objcopy` RELR probe | PASS |
| Likely cause | default GNU `nm` diagnostic makes probe fail |
| Kconfig A/B confirmation | OPEN |
| Actual final-image RELR use | NOT ESTABLISHED |
| Device runtime / boot acceptance | NOT TESTED / BLOCKED |
| Overall project readiness | HOLD |

**Conclusion: the RELR delta is most likely a Kconfig tool-detection false negative caused by the default `nm`, not a demonstrated compiler or linker limitation. Keep it documented as likely until the isolated Kconfig A/B test confirms the exact generated config difference.**
