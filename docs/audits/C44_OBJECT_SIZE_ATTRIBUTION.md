# C44 — Object-size evidence and attribution limits

**Target:** Samsung SM-T225 / gta7lite / T225XXSBEYE4 / SKZ / Android 14 / MT6765 / ARM64 / Linux 4.19.191  
**Scope:** Re-analysis of preserved CI object-size, image-size, and config-diff reports. Read-only; no rebuild or device operation.  
**Disposition:** Existing object-level evidence found; KernelSU contribution is measurable, but it does not fully explain the final section deltas.

## 1. Evidence source

Primary archive: GitHub Actions artifact `16000666249` (one of four repeated snapshots already compared in C42/C43). The four archives are not independent builds.

Relevant files and SHA-256:
- `kernel-size-object-audit.txt`: `319de09988af8226b5d199af97a1459464cb835db685d05e804c68f429912eaf`
- `kernel-size-breakdown.txt`: `29c1184cde663070a4b29637aefc1bcbd3443fecf2f9f6b827fff941b13e774e`
- `stock-kernel-size-breakdown.txt`: `4829107160c3da468f2e829deb1bc33a6c818d594e457f433f46d15e28d56ca2`
- `stock-vs-build-config-diff.txt`: `59aac3c541044cf8c51e89d99d432cfdde565a91d236edd0682ca460d104dfd3`
- `image-size-comparison.txt`: `9f41609e339ba20e873dee35aeda570815bbeed72ff24910d6a40ca4e9546fe4`

## 2. KernelSU built-in object totals

The retained object audit lists 34 members in `drivers/kernelsu/built-in.a`. Summing the recorded `size` columns gives:

| Metric | Total |
|---|---:|
| Text | 191,037 B |
| Data | 1,051 B |
| BSS | 168,327 B |
| Text + data + BSS | 360,415 B |

Largest object:
- `policy/feature.o`: text 83,457 B, data 72 B, BSS 162,576 B.
- `preinit/blob.o`: text 15,160 B.
- `supercall/dispatch.o`: text 12,516 B.
- `selinux/sepolicy.o`: text 9,353 B.
- `runtime/ksud_integration.o`: text 8,599 B.

These are object section sizes, not a direct additive prediction of final `.text` or `.rodata`: archive members may contain sections placed into multiple output sections, and final linking can discard, fold, or transform inputs. The BSS total is not stored in the compressed Image as ordinary file bytes.

## 3. Other modified core objects reported

The audit separately records these core objects in the KernelSU build:

| Object | Text | Data | BSS | Total |
|---|---:|---:|---:|---:|
| `fs/namespace.o` | 25,990 | 597 | 45 | 26,632 |
| `kernel/seccomp.o` | 5,197 | 388 | 0 | 5,585 |
| `security/selinux/hooks.o` | 48,244 | 7,920 | 72 | 56,236 |
| `security/selinux/selinuxfs.o` | 21,586 | 240 | 25 | 21,851 |

These are KernelSU-build object sizes only. The report does not include paired stock object sizes or a source/object delta for these four objects. Therefore these figures must not be added to the KSU archive totals and called the net KernelSU overhead.

## 4. Final image and ELF deltas

The preserved image comparison reports:

| Output | Stock-config control | KernelSU-config build | Difference |
|---|---:|---:|---:|
| Decompressed ARM64 Image | 32,452,624 B | 32,649,232 B | +196,608 B |
| Image.gz | 15,810,506 B | 15,869,532 B | +59,026 B |

C43's section comparison measured:
- `.text`: +65,600 B.
- `.rodata`: +108,672 B.
- `.bss`: +168,384 B.
- `.init.data`: +17,472 B.
- `.init.text`: +1,800 B.
- `.exit.text`: +1,088 B.

The 191,037-byte sum of KSU archive-member text is of the same broad order as the 196,608-byte final Image increase, but the values are not interchangeable. The build also changes existing core objects and configuration, and output sections are assembled by the linker. The available evidence does not establish a one-to-one mapping.

## 5. Configuration confounder

The preserved stock-vs-build config diff reports seven differences:
- Six KernelSU-related options are enabled/set in the build relative to stock.
- `CONFIG_TOOLS_SUPPORT_RELR`: stock `y`, KernelSU build missing.

C16 previously traced this RELR discrepancy to the tool selection in a controlled `olddefconfig` experiment. A full RELR-enabled KernelSU build was not preserved. Therefore the size comparison is not a perfectly isolated “KSU code only” experiment; the RELR config/toolchain discrepancy remains a confounder.

## 6. What this closes and what remains open

**Closed:**
1. An object-size audit already existed in the retained artifact; a new linker map is not the only available route to attribution.
2. The KSU archive's 34 built-in objects have measurable aggregate text/data/BSS sizes.
3. Four additional modified core objects have recorded sizes.
4. Final Image and ELF section deltas are independently recorded.

**Still open:**
1. Paired stock-vs-KernelSU size deltas for the four modified core objects.
2. Exact input-section-to-output-section mapping (linker map or equivalent).
3. A controlled rebuild with identical config/toolchain except the intended KSU changes, including resolved RELR behavior.
4. Direct stock-control ELF program-header comparison and runtime page permissions.

## 7. C44 decision

**PASS** — existing object-size evidence located and quantified.  
**PARTIAL** — source/object attribution; no paired object deltas or linker map.  
**OPEN** — RWE `PT_LOAD` parity and runtime permissions.

No linker flags or source code should be changed on the basis of these totals alone. No device action is required.

**Overall project remains HOLD / NO-GO for installation.** This report does not authorize or recommend flashing, boot-image installation, partition changes, or verification bypass.

## 8. Next safe audit target

C45 should inspect the exact KernelSU build integration and source diffs for the four modified core objects, then check whether the CI archive preserves their stock counterparts or compiler dependency metadata. If paired object files are absent, record that limitation instead of estimating a net overhead.
