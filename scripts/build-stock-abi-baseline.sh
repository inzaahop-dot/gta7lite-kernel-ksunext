#!/usr/bin/env bash
set -Eeuo pipefail

: "${GITHUB_WORKSPACE:?GITHUB_WORKSPACE is required}"
ROOT="$GITHUB_WORKSPACE"
SOURCE="$ROOT/source"
OUT="$SOURCE/out-stock"
EVIDENCE="$ROOT/evidence"
EXPECTED_RELEASE="4.19.191-28847731-abT225XXSBEYE4"
CROSS_COMPILE="$ROOT/toolchain/bin/aarch64-linux-gnu-"
CC="$ROOT/toolchain/bin/clang"
HOSTCC="$CC"
HOSTCXX="$ROOT/toolchain/bin/clang++"
LD="$ROOT/toolchain/bin/ld.lld"

export PATH="$ROOT/toolchain/bin:$PATH"
export ANDROID_MAJOR_VERSION=r

test -s "$ROOT/T225-stock-config.txt"
test -x "$SOURCE/scripts/config"
test -x "$CC"
test -x "$HOSTCXX"
test -x "$LD"
mkdir -p "$EVIDENCE"

# Use a clean, separate output directory. Never reuse Module.symvers from
# the KernelSU-enabled output tree or from an earlier attempt.
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$ROOT/T225-stock-config.txt" "$OUT/.config"

# KSU is integrated into the shared CI source tree, but this control build
# must use the captured stock configuration with every KSU option disabled.
"$SOURCE/scripts/config" --file "$OUT/.config" --disable KSU
"$SOURCE/scripts/config" --file "$OUT/.config" --disable KSU_MANUAL_HOOK

make -C "$SOURCE" LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 \
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" \
  CLANG_TRIPLE=aarch64-linux-gnu- olddefconfig

grep -qx '^CONFIG_MODULES=y$' "$OUT/.config"
grep -qx '^CONFIG_MODVERSIONS=y$' "$OUT/.config"
grep -qx '^# CONFIG_KSU is not set$' "$OUT/.config"
if grep -Eq '^CONFIG_KSU=(y|m)$|^CONFIG_KSU_MANUAL_HOOK=(y|m)$' "$OUT/.config"; then
  echo "::error::KernelSU remains enabled in stock-config control build."
  grep -E '^CONFIG_KSU(_MANUAL_HOOK)?=' "$OUT/.config" || true
  exit 1
fi

actual_release="$(make -s -C "$SOURCE" LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 kernelrelease)"
if [ "$actual_release" != "$EXPECTED_RELEASE" ]; then
  echo "::error::Stock-config control release mismatch: $actual_release"
  exit 1
fi

cp "$OUT/.config" "$EVIDENCE/kernel-config-stock-baseline"
{
  echo "Build type: stock-config ABI control build; KernelSU disabled."
  echo "Source: pinned Samsung OSRC 13155 T220 base + T225 BEYE4 delta."
  echo "Kernel release: $actual_release"
  echo "Linker: $LD (pinned LLD)"
  echo "CONFIG_MODULES=y"
  echo "CONFIG_MODVERSIONS=y"
  echo "CONFIG_KSU is not set"
  echo "Source-scope limitation: this uses the workflow-prepared source tree."
  echo "The source tree includes workflow-only Kconfig namespace normalization and"
  echo "the MediaTek clock-table lifetime adjustment. KernelSU compatibility backports"
  echo "have NOT yet been materialized in this control build; CONFIG_KSU=n."
  echo "This is not a byte-for-byte pristine Samsung build."
  sha256sum "$ROOT/T225-stock-config.txt" "$OUT/.config"
} > "$EVIDENCE/stock-baseline-config-audit.txt"

make -C "$SOURCE" LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 \
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" LD="$LD" \
  CLANG_TRIPLE=aarch64-linux-gnu- CONFIG_DEBUG_SECTION_MISMATCH=y CONFIG_SECTION_MISMATCH_WARN_ONLY=y \
  -j2 2>&1 | tee "$EVIDENCE/stock-baseline-build.log"

# Preserve stock-config image and size evidence for a controlled LLD size comparison.
test -s "$OUT/arch/arm64/boot/Image.gz"
test -s "$OUT/arch/arm64/boot/Image"
test -s "$OUT/vmlinux"
cp "$OUT/arch/arm64/boot/Image.gz" "$EVIDENCE/Image-stock-baseline.gz"
"$ROOT/toolchain/bin/aarch64-linux-gnu-readelf" -SW "$OUT/vmlinux" > "$EVIDENCE/vmlinux-stock-baseline-section-headers.txt"
# Preserve stock section bytes for direct comparison with the KernelSU-enabled vmlinux.
"$ROOT/toolchain/bin/llvm-objcopy" --dump-section __modver="$EVIDENCE/vmlinux-stock-baseline-modver.bin" "$OUT/vmlinux"
"$ROOT/toolchain/bin/llvm-objcopy" --dump-section .rodata="$EVIDENCE/vmlinux-stock-baseline-rodata.bin" "$OUT/vmlinux"
{
  stat -c '%n %s bytes' \
    "$EVIDENCE/vmlinux-stock-baseline-modver.bin" \
    "$EVIDENCE/vmlinux-stock-baseline-rodata.bin"
  sha256sum \
    "$EVIDENCE/vmlinux-stock-baseline-modver.bin" \
    "$EVIDENCE/vmlinux-stock-baseline-rodata.bin"
} > "$EVIDENCE/vmlinux-stock-baseline-section-content-sha256.txt"
test -s "$EVIDENCE/vmlinux-stock-baseline-modver.bin"
test -s "$EVIDENCE/vmlinux-stock-baseline-rodata.bin"
{
  echo "=== Stock-config control output sizes ==="
  stat -c '%n %s bytes' "$OUT/vmlinux" "$OUT/arch/arm64/boot/Image" "$OUT/arch/arm64/boot/Image.gz"
  echo
  echo "=== Largest defined stock-config vmlinux symbols (last 120 by size) ==="
  "$ROOT/toolchain/bin/aarch64-linux-gnu-nm" -S --size-sort --defined-only "$OUT/vmlinux" | tail -n 120
  echo
  echo "=== Stock-config Image.gz compression ==="
  gzip -lv "$OUT/arch/arm64/boot/Image.gz"
} > "$EVIDENCE/stock-kernel-size-breakdown.txt"

test -s "$OUT/Module.symvers"
test -s "$OUT/modules.order"
cp "$OUT/Module.symvers" "$EVIDENCE/Module.symvers-stock-baseline"
cp "$OUT/modules.order" "$EVIDENCE/modules.order-stock-baseline"

python3 - <<'PY'
from pathlib import Path
import hashlib
import re

path = Path("evidence/Module.symvers-stock-baseline")
rows = [line.split() for line in path.read_text().splitlines() if line.strip()]
if not rows:
    raise SystemExit("FAIL: stock-config Module.symvers is empty")
for number, row in enumerate(rows, 1):
    if len(row) < 4:
        raise SystemExit(f"FAIL: malformed Module.symvers row {number}: {row!r}")
    if not re.fullmatch(r"0x[0-9a-fA-F]+", row[0]):
        raise SystemExit(f"FAIL: invalid CRC in Module.symvers row {number}: {row[0]!r}")
names = {row[1] for row in rows}
if "module_layout" not in names:
    raise SystemExit("FAIL: module_layout is missing from stock-config Module.symvers")

providers = {}
for row in rows:
    providers[row[2]] = providers.get(row[2], 0) + 1
module_layout_rows = [row for row in rows if row[1] == "module_layout"]
report = [
    "PASS: stock-config ABI control build completed",
    "PASS: CONFIG_MODVERSIONS=y and CONFIG_MODULES=y",
    "PASS: CONFIG_KSU=n and CONFIG_KSU_MANUAL_HOOK is not enabled",
    "Scope: workflow-prepared Samsung OSRC source tree; not pristine source",
    f"Module.symvers rows: {len(rows)}",
    f"Unique exported symbol names: {len(names)}",
    f"module_layout row(s): {len(module_layout_rows)}",
    f"module_layout row(s) detail: {module_layout_rows}",
    f"Providers: {len(providers)}",
    f"Module.symvers bytes: {path.stat().st_size}",
    f"Module.symvers SHA-256: {hashlib.sha256(path.read_bytes()).hexdigest()}",
]
Path("evidence/stock-baseline-symvers-audit.txt").write_text("\n".join(report) + "\n")
print("\n".join(report))
PY
