#!/usr/bin/env bash
set -Eeuo pipefail

: "${GITHUB_WORKSPACE:?GITHUB_WORKSPACE is required}"
ROOT="$GITHUB_WORKSPACE"
SOURCE="$ROOT/source"
OUT="$SOURCE/out-compat-control"
EVIDENCE="$ROOT/evidence"
EXPECTED_RELEASE="4.19.191-28847731-abT225XXSBEYE4"
CROSS_COMPILE="$ROOT/toolchain/bin/aarch64-linux-gnu-"
CC="$ROOT/toolchain/bin/clang"
HOSTCC="$CC"
HOSTCXX="$ROOT/toolchain/bin/clang++"
LD="$ROOT/toolchain/bin/ld.lld"
SIZE="$ROOT/toolchain/bin/llvm-size"
NM="$ROOT/toolchain/bin/llvm-nm"
READELF="$ROOT/toolchain/bin/aarch64-linux-gnu-readelf"

export PATH="$ROOT/toolchain/bin:$PATH"
export ANDROID_MAJOR_VERSION=r

test -s "$EVIDENCE/kernel-config-ksu"
test -x "$SOURCE/scripts/config"
test -x "$CC"
test -x "$LD"
test -x "$SIZE"
test -x "$NM"
test -x "$READELF"

# This control is deliberately built AFTER KernelSU's parse-time compatibility
# backports have been materialized in the shared source tree. It disables KSU
# while retaining the same source edits and all non-KSU config values.
rm -rf "$OUT"
mkdir -p "$OUT"
cp "$EVIDENCE/kernel-config-ksu" "$OUT/.config"
for option in KSU KSU_ALLOWLIST_WORKAROUND KSU_DEBUG KSU_DISABLE_MANAGER KSU_DISABLE_POLICY KSU_MANUAL_HOOK; do
  "$SOURCE/scripts/config" --file "$OUT/.config" --disable "$option"
done

make -C "$SOURCE" LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 \
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" \
  LD="$LD" CLANG_TRIPLE=aarch64-linux-gnu- olddefconfig

grep -qx '^# CONFIG_KSU is not set$' "$OUT/.config"
if grep -Eq '^CONFIG_KSU(_[A-Z0-9_]+)?=(y|m)$' "$OUT/.config"; then
  echo "::error::KernelSU remains enabled in compatibility-only control."
  grep -E '^CONFIG_KSU' "$OUT/.config" || true
  exit 1
fi

python3 - "$EVIDENCE/kernel-config-ksu" "$OUT/.config" <<'PY'
from pathlib import Path
import re, sys
def parse(path):
    out = {}
    for line in Path(path).read_text().splitlines():
        if line.startswith("CONFIG_") and "=" in line:
            k, v = line.split("=", 1); out[k] = v
        elif line.startswith("# CONFIG_") and line.endswith(" is not set"):
            out[line[2:-11]] = "n"
    return out
ksu, control = map(parse, sys.argv[1:])
allow = {
    "CONFIG_KSU", "CONFIG_KSU_ALLOWLIST_WORKAROUND", "CONFIG_KSU_DEBUG",
    "CONFIG_KSU_DISABLE_MANAGER", "CONFIG_KSU_DISABLE_POLICY", "CONFIG_KSU_MANUAL_HOOK"
}
diffs = {k: (ksu.get(k), control.get(k)) for k in set(ksu) | set(control)
         if k not in allow and ksu.get(k) != control.get(k)}
if diffs:
    for key, pair in sorted(diffs.items()):
        print(f"{key}: KSU={pair[0]} compat-control={pair[1]}")
    raise SystemExit("FAIL: non-KSU configuration drift in matched control")
Path("evidence/compat-control-config-diff.txt").write_text(
    "PASS: matched compatibility-only control differs only in the six KSU config options.\n"
    + "\n".join(f"{k}: KSU={ksu.get(k)} compat-control={control.get(k)}"
                 for k in sorted(allow)) + "\n"
)
PY

actual_release="$(make -s -C "$SOURCE" LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 kernelrelease)"
test "$actual_release" = "$EXPECTED_RELEASE"

{
  echo "Build type: matched compatibility-only control; KernelSU disabled."
  echo "Source: same workflow-prepared source tree AFTER KernelSU compatibility backports."
  echo "Kernel release: $actual_release"
  echo "Linker: $LD"
  echo "Only six KSU configuration options differ from the KSU build."
  sha256sum "$EVIDENCE/kernel-config-ksu" "$OUT/.config"
} > "$EVIDENCE/compat-control-manifest.txt"

make -C "$SOURCE" LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 \
  CROSS_COMPILE="$CROSS_COMPILE" CC="$CC" HOSTCC="$HOSTCC" HOSTCXX="$HOSTCXX" \
  LD="$LD" CLANG_TRIPLE=aarch64-linux-gnu- \
  CONFIG_DEBUG_SECTION_MISMATCH=y CONFIG_SECTION_MISMATCH_WARN_ONLY=y \
  -j2 2>&1 | tee "$EVIDENCE/compat-control-build.log"

test -s "$OUT/vmlinux"
test -s "$OUT/arch/arm64/boot/Image"
test -s "$OUT/arch/arm64/boot/Image.gz"
cp "$OUT/arch/arm64/boot/Image.gz" "$EVIDENCE/Image-compat-control.gz"
cp "$OUT/.config" "$EVIDENCE/kernel-config-compat-control"
"$READELF" -lW "$OUT/vmlinux" > "$EVIDENCE/vmlinux-compat-control-program-headers.txt"
"$READELF" -SW "$OUT/vmlinux" > "$EVIDENCE/vmlinux-compat-control-section-headers.txt"

{
  echo "=== Compatibility-control and KernelSU core object sizes ==="
  for rel in fs/namespace.o kernel/seccomp.o security/selinux/hooks.o security/selinux/selinuxfs.o security/selinux/xfrm.o; do
    echo "### $rel"
    if [ -f "$OUT/$rel" ]; then "$SIZE" -B "$OUT/$rel"; else echo "MISSING compat-control object"; fi
    if [ -f "$SOURCE/out/$rel" ]; then "$SIZE" -B "$SOURCE/out/$rel"; else echo "MISSING KernelSU object"; fi
  done
  echo
  echo "=== KernelSU built-in archive size ==="
  if [ -f "$SOURCE/out/drivers/kernelsu/built-in.a" ]; then
    "$SIZE" -B "$SOURCE/out/drivers/kernelsu/built-in.a"
  else
    echo "MISSING KernelSU built-in archive"
  fi
} > "$EVIDENCE/matched-core-object-size-comparison.txt"

{
  echo "=== Image sizes and hashes ==="
  stat -c '%n %s bytes' "$OUT/arch/arm64/boot/Image" "$OUT/arch/arm64/boot/Image.gz" \
    "$SOURCE/out/arch/arm64/boot/Image" "$SOURCE/out/arch/arm64/boot/Image.gz"
  sha256sum "$OUT/arch/arm64/boot/Image" "$OUT/arch/arm64/boot/Image.gz" \
    "$SOURCE/out/arch/arm64/boot/Image" "$SOURCE/out/arch/arm64/boot/Image.gz"
  echo
  echo "=== Vmlinux file sizes ==="
  stat -c '%n %s bytes' "$OUT/vmlinux" "$SOURCE/out/vmlinux"
} > "$EVIDENCE/matched-image-size-comparison.txt"

echo "PASS: matched compatibility-only control build completed."
