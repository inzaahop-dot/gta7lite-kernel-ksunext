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
NM="$ROOT/toolchain/bin/llvm-nm"
OBJCOPY="$ROOT/toolchain/bin/llvm-objcopy"
KBUILD_TOOLS=("LD=$LD" "NM=$NM" "OBJCOPY=$OBJCOPY")

export PATH="$ROOT/toolchain/bin:$PATH"
export ANDROID_MAJOR_VERSION=r
for tool in "$LD" "$NM" "$OBJCOPY"; do
  test -x "$tool"
done
"$LD" --version | grep -q '^LLD 11\.0\.1'

test -s "$ROOT/T225-stock-config.txt"
test -x "$SOURCE/scripts/config"
test -x "$CC"
test -x "$HOSTCXX"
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
  "${KBUILD_TOOLS[@]}" CLANG_TRIPLE=aarch64-linux-gnu- olddefconfig

grep -qx '^CONFIG_MODULES=y$' "$OUT/.config"
grep -qx '^CONFIG_MODVERSIONS=y$' "$OUT/.config"
if ! grep -Fxq '# CONFIG_KSU is not set' "$OUT/.config" || ! grep -Fxq '# CONFIG_KSU_MANUAL_HOOK is not set' "$OUT/.config"; then
  echo "::error::KernelSU remains enabled in stock-config control build."
  grep -E '^(CONFIG_KSU|# CONFIG_KSU)' "$OUT/.config" || true
  exit 1
fi

# Match the captured device toolchain configuration in both ABI builds.
for expected in \
  'CONFIG_CC_IS_CLANG=y' \
  'CONFIG_GCC_VERSION=0' \
  'CONFIG_CLANG_VERSION=110001' \
  'CONFIG_LD_IS_LLD=y' \
  'CONFIG_TOOLS_SUPPORT_RELR=y'; do
  if ! grep -Fxq "$expected" "$OUT/.config"; then
    echo "::error::Stock ABI baseline toolchain config mismatch: expected $expected"
    exit 1
  fi
done
if grep -qx 'CONFIG_LTO_CLANG=y' "$OUT/.config"; then
  echo "::error::LTO must remain disabled for the captured BEYE4 config."
  exit 1
fi

actual_release="$(make -s -C "$SOURCE" LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 "${KBUILD_TOOLS[@]}" kernelrelease)"
if [ "$actual_release" != "$EXPECTED_RELEASE" ]; then
  echo "::error::Stock-config control release mismatch: $actual_release"
  exit 1
fi

cp "$OUT/.config" "$EVIDENCE/kernel-config-stock-baseline"
{
  echo "Build type: stock-config ABI control build; KernelSU disabled."
  echo "Source: pinned Samsung OSRC 13155 T220 base + T225 BEYE4 delta."
  echo "Kernel release: $actual_release"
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
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" \
  "${KBUILD_TOOLS[@]}" CLANG_TRIPLE=aarch64-linux-gnu- CONFIG_DEBUG_SECTION_MISMATCH=y CONFIG_SECTION_MISMATCH_WARN_ONLY=y \
  -j2 2>&1 | tee "$EVIDENCE/stock-baseline-build.log"

test -s "$OUT/Module.symvers"
test -s "$OUT/modules.order"
if ! grep -Fq "$LD" "$OUT/.vmlinux.cmd"; then
  echo "::error::Stock ABI baseline did not use the pinned AOSP LLD linker."
  cat "$OUT/.vmlinux.cmd" 2>/dev/null || true
  exit 1
fi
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

# Reconfirm the generated stock config retained the pinned compiler/linker.
for expected in \
  'CONFIG_CC_IS_CLANG=y' \
  'CONFIG_GCC_VERSION=0' \
  'CONFIG_CLANG_VERSION=110001' \
  'CONFIG_LD_IS_LLD=y' \
  'CONFIG_TOOLS_SUPPORT_RELR=y'; do
  if ! grep -Fxq "$expected" "$OUT/.config"; then
    echo "::error::Stock ABI baseline toolchain config mismatch: expected $expected"
    exit 1
  fi
done
if grep -qx 'CONFIG_LTO_CLANG=y' "$OUT/.config"; then
  echo "::error::LTO must remain disabled for the captured BEYE4 config."
  exit 1
fi
if ! grep -Fxq '# CONFIG_KSU is not set' "$OUT/.config" || ! grep -Fxq '# CONFIG_KSU_MANUAL_HOOK is not set' "$OUT/.config"; then
  echo "::error::KernelSU remains enabled in stock-config control build."
  grep -E '^(CONFIG_KSU|# CONFIG_KSU)' "$OUT/.config" || true
  exit 1
fi

actual_release="$(make -s -C "$SOURCE" LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 "${KBUILD_TOOLS[@]}" kernelrelease)"
if [ "$actual_release" != "$EXPECTED_RELEASE" ]; then
  echo "::error::Stock-config control release mismatch: $actual_release"
  exit 1
fi

cp "$OUT/.config" "$EVIDENCE/kernel-config-stock-baseline"
{
  echo "Build type: stock-config ABI control build; KernelSU disabled."
  echo "Source: pinned Samsung OSRC 13155 T220 base + T225 BEYE4 delta."
  echo "Kernel release: $actual_release"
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
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" \
  "${KBUILD_TOOLS[@]}" CLANG_TRIPLE=aarch64-linux-gnu- CONFIG_DEBUG_SECTION_MISMATCH=y CONFIG_SECTION_MISMATCH_WARN_ONLY=y \
  -j2 2>&1 | tee "$EVIDENCE/stock-baseline-build.log"

test -s "$OUT/Module.symvers"
test -s "$OUT/modules.order"
if ! grep -Fq "$LD" "$OUT/.vmlinux.cmd"; then
  echo "::error::Stock ABI baseline did not use the pinned AOSP LLD linker."
  cat "$OUT/.vmlinux.cmd" 2>/dev/null || true
  exit 1
fi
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
 "$OUT/.config"; then
  echo "::error::KernelSU remains enabled in stock-config control build."
  grep -E '^CONFIG_KSU(_MANUAL_HOOK)?=' "$OUT/.config" || true
  exit 1
fi

actual_release="$(make -s -C "$SOURCE" LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 "${KBUILD_TOOLS[@]}" kernelrelease)"
if [ "$actual_release" != "$EXPECTED_RELEASE" ]; then
  echo "::error::Stock-config control release mismatch: $actual_release"
  exit 1
fi

cp "$OUT/.config" "$EVIDENCE/kernel-config-stock-baseline"
{
  echo "Build type: stock-config ABI control build; KernelSU disabled."
  echo "Source: pinned Samsung OSRC 13155 T220 base + T225 BEYE4 delta."
  echo "Kernel release: $actual_release"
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
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" \
  "${KBUILD_TOOLS[@]}" CLANG_TRIPLE=aarch64-linux-gnu- CONFIG_DEBUG_SECTION_MISMATCH=y CONFIG_SECTION_MISMATCH_WARN_ONLY=y \
  -j2 2>&1 | tee "$EVIDENCE/stock-baseline-build.log"

test -s "$OUT/Module.symvers"
test -s "$OUT/modules.order"
if ! grep -Fq "$LD" "$OUT/.vmlinux.cmd"; then
  echo "::error::Stock ABI baseline did not use the pinned AOSP LLD linker."
  cat "$OUT/.vmlinux.cmd" 2>/dev/null || true
  exit 1
fi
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
