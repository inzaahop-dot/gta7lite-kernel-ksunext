#!/usr/bin/env bash
set -euo pipefail

export PATH="$GITHUB_WORKSPACE/toolchain/bin:$PATH"
export ANDROID_MAJOR_VERSION=r
CROSS_COMPILE="$GITHUB_WORKSPACE/toolchain/bin/aarch64-linux-gnu-"
CC="$GITHUB_WORKSPACE/toolchain/bin/clang"
HOSTCC="$GITHUB_WORKSPACE/toolchain/bin/clang"
HOSTCXX="$GITHUB_WORKSPACE/toolchain/bin/clang++"
OUT="$GITHUB_WORKSPACE/source/out-stock"

mkdir -p "$OUT"
cp T225-stock-config.txt "$OUT/.config"
# The shared CI source tree has KernelSU Kconfig entries injected for the main build.
# Explicitly disable them so Kconfig defaults cannot silently turn KSU back on.
printf '%s\n' '# CONFIG_KSU is not set' '# CONFIG_KSU_MANUAL_HOOK is not set' >> "$OUT/.config"
make -C source LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 \
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" \
  CLANG_TRIPLE=aarch64-linux-gnu- olddefconfig

grep -q '^CONFIG_MODVERSIONS=y$' "$OUT/.config"
grep -q '^CONFIG_MODULES=y$' "$OUT/.config"
if ! grep -q '^# CONFIG_KSU is not set

expected_release="4.19.191-28847731-abT225XXSBEYE4"
actual_release="$(make -s -C source LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 kernelrelease)"
if [ "$actual_release" != "$expected_release" ]; then
  echo "::error::Stock baseline release mismatch: $actual_release"
  exit 1
fi

cp "$OUT/.config" evidence/kernel-config-stock-baseline
{
  echo "Baseline: captured Samsung T225 BEYE4 stock config"
  echo "Source: pinned Samsung OSRC 13155 base + T225 BEYE4 delta"
  echo "Kernel release: $actual_release"
  echo "CONFIG_MODULES=y"
  echo "CONFIG_MODVERSIONS=y"
  echo "CONFIG_KSU is not set"
  sha256sum T225-stock-config.txt "$OUT/.config"
} > evidence/stock-baseline-config-audit.txt

make -C source LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 \
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" \
  CLANG_TRIPLE=aarch64-linux-gnu- -j2 2>&1 | tee evidence/stock-baseline-build.log

test -s "$OUT/Module.symvers"
test -s "$OUT/modules.order"
cp "$OUT/Module.symvers" evidence/Module.symvers-stock-baseline
cp "$OUT/modules.order" evidence/modules.order-stock-baseline

python3 - <<'PY'
from pathlib import Path
import hashlib

p = Path("evidence/Module.symvers-stock-baseline")
rows = [line.split() for line in p.read_text().splitlines() if line.strip()]
if not rows or any(len(row) < 4 for row in rows):
    raise SystemExit("FAIL: malformed or empty stock Module.symvers")
names = {row[1] for row in rows}
if "module_layout" not in names:
    raise SystemExit("FAIL: module_layout missing from stock Module.symvers")
providers = {}
for row in rows:
    providers[row[2]] = providers.get(row[2], 0) + 1
report = [
    "PASS: full stock-config kernel build completed",
    "PASS: CONFIG_MODVERSIONS=y and CONFIG_MODULES=y",
    "PASS: KernelSU disabled in baseline config",
    f"Module.symvers rows: {len(rows)}",
    f"Unique exported symbol names: {len(names)}",
    f"module_layout row(s): {sum(1 for row in rows if row[1] == 'module_layout')}",
    f"Providers: {len(providers)}",
    f"Module.symvers bytes: {p.stat().st_size}",
    f"Module.symvers SHA-256: {hashlib.sha256(p.read_bytes()).hexdigest()}",
]
Path("evidence/stock-baseline-symvers-audit.txt").write_text("\n".join(report) + "\n")
print("\n".join(report))
PY
 "$OUT/.config"; then
  echo "::error::Stock baseline did not preserve the explicit CONFIG_KSU=n request."
  exit 1
fi
if grep -q '^CONFIG_KSU=y

expected_release="4.19.191-28847731-abT225XXSBEYE4"
actual_release="$(make -s -C source LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 kernelrelease)"
if [ "$actual_release" != "$expected_release" ]; then
  echo "::error::Stock baseline release mismatch: $actual_release"
  exit 1
fi

cp "$OUT/.config" evidence/kernel-config-stock-baseline
{
  echo "Baseline: captured Samsung T225 BEYE4 stock config"
  echo "Source: pinned Samsung OSRC 13155 base + T225 BEYE4 delta"
  echo "Kernel release: $actual_release"
  echo "CONFIG_MODULES=y"
  echo "CONFIG_MODVERSIONS=y"
  echo "CONFIG_KSU is not set"
  sha256sum T225-stock-config.txt "$OUT/.config"
} > evidence/stock-baseline-config-audit.txt

make -C source LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 \
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" \
  CLANG_TRIPLE=aarch64-linux-gnu- -j2 2>&1 | tee evidence/stock-baseline-build.log

test -s "$OUT/Module.symvers"
test -s "$OUT/modules.order"
cp "$OUT/Module.symvers" evidence/Module.symvers-stock-baseline
cp "$OUT/modules.order" evidence/modules.order-stock-baseline

python3 - <<'PY'
from pathlib import Path
import hashlib

p = Path("evidence/Module.symvers-stock-baseline")
rows = [line.split() for line in p.read_text().splitlines() if line.strip()]
if not rows or any(len(row) < 4 for row in rows):
    raise SystemExit("FAIL: malformed or empty stock Module.symvers")
names = {row[1] for row in rows}
if "module_layout" not in names:
    raise SystemExit("FAIL: module_layout missing from stock Module.symvers")
providers = {}
for row in rows:
    providers[row[2]] = providers.get(row[2], 0) + 1
report = [
    "PASS: full stock-config kernel build completed",
    "PASS: CONFIG_MODVERSIONS=y and CONFIG_MODULES=y",
    "PASS: KernelSU disabled in baseline config",
    f"Module.symvers rows: {len(rows)}",
    f"Unique exported symbol names: {len(names)}",
    f"module_layout row(s): {sum(1 for row in rows if row[1] == 'module_layout')}",
    f"Providers: {len(providers)}",
    f"Module.symvers bytes: {p.stat().st_size}",
    f"Module.symvers SHA-256: {hashlib.sha256(p.read_bytes()).hexdigest()}",
]
Path("evidence/stock-baseline-symvers-audit.txt").write_text("\n".join(report) + "\n")
print("\n".join(report))
PY
 "$OUT/.config"; then
  echo "::error::Stock baseline unexpectedly enables KernelSU."
  exit 1
fi

expected_release="4.19.191-28847731-abT225XXSBEYE4"
actual_release="$(make -s -C source LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 kernelrelease)"
if [ "$actual_release" != "$expected_release" ]; then
  echo "::error::Stock baseline release mismatch: $actual_release"
  exit 1
fi

cp "$OUT/.config" evidence/kernel-config-stock-baseline
{
  echo "Baseline: captured Samsung T225 BEYE4 stock config"
  echo "Source: pinned Samsung OSRC 13155 base + T225 BEYE4 delta"
  echo "Kernel release: $actual_release"
  echo "CONFIG_MODULES=y"
  echo "CONFIG_MODVERSIONS=y"
  echo "CONFIG_KSU is not set"
  sha256sum T225-stock-config.txt "$OUT/.config"
} > evidence/stock-baseline-config-audit.txt

make -C source LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 \
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" \
  CLANG_TRIPLE=aarch64-linux-gnu- -j2 2>&1 | tee evidence/stock-baseline-build.log

test -s "$OUT/Module.symvers"
test -s "$OUT/modules.order"
cp "$OUT/Module.symvers" evidence/Module.symvers-stock-baseline
cp "$OUT/modules.order" evidence/modules.order-stock-baseline

python3 - <<'PY'
from pathlib import Path
import hashlib

p = Path("evidence/Module.symvers-stock-baseline")
rows = [line.split() for line in p.read_text().splitlines() if line.strip()]
if not rows or any(len(row) < 4 for row in rows):
    raise SystemExit("FAIL: malformed or empty stock Module.symvers")
names = {row[1] for row in rows}
if "module_layout" not in names:
    raise SystemExit("FAIL: module_layout missing from stock Module.symvers")
providers = {}
for row in rows:
    providers[row[2]] = providers.get(row[2], 0) + 1
report = [
    "PASS: full stock-config kernel build completed",
    "PASS: CONFIG_MODVERSIONS=y and CONFIG_MODULES=y",
    "PASS: KernelSU disabled in baseline config",
    f"Module.symvers rows: {len(rows)}",
    f"Unique exported symbol names: {len(names)}",
    f"module_layout row(s): {sum(1 for row in rows if row[1] == 'module_layout')}",
    f"Providers: {len(providers)}",
    f"Module.symvers bytes: {p.stat().st_size}",
    f"Module.symvers SHA-256: {hashlib.sha256(p.read_bytes()).hexdigest()}",
]
Path("evidence/stock-baseline-symvers-audit.txt").write_text("\n".join(report) + "\n")
print("\n".join(report))
PY
