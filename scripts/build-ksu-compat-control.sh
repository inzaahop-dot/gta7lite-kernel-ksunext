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
READELF="$ROOT/toolchain/bin/aarch64-linux-gnu-readelf"

export PATH="$ROOT/toolchain/bin:$PATH"
export ANDROID_MAJOR_VERSION=r

test -s "$EVIDENCE/kernel-config-ksu"
test -x "$SOURCE/scripts/config"
test -x "$CC"
test -x "$LD"
test -x "$SIZE"
test -x "$READELF"

rm -rf "$OUT"
mkdir -p "$OUT"
cp "$EVIDENCE/kernel-config-ksu" "$OUT/.config"
for option in KSU KSU_ALLOWLIST_WORKAROUND KSU_DEBUG KSU_DISABLE_MANAGER KSU_DISABLE_POLICY KSU_MANUAL_HOOK KSU_KPROBES_HOOK KSU_SYSCALL_TABLE_HOOK; do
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
import sys
def parse(path):
    out = {}
    for line in Path(path).read_text().splitlines():
        if line.startswith("CONFIG_") and "=" in line:
            k, v = line.split("=", 1); out[k] = v
        elif line.startswith("# CONFIG_") and line.endswith(" is not set"):
            out[line[2:-11]] = "n"
    return out
ksu, control = map(parse, sys.argv[1:])
# A CONFIG_KSU=n control legitimately omits all KSU-prefixed symbols,
# including hook-mode selectors introduced by newer KernelSU Next revisions.
allow = {k for k in set(ksu) | set(control) if k.startswith("CONFIG_KSU")}
diffs = {k: (ksu.get(k), control.get(k)) for k in set(ksu) | set(control)
         if k not in allow and ksu.get(k) != control.get(k)}
if diffs:
    for key, pair in sorted(diffs.items()):
        print(f"{key}: KSU={pair[0]} compat-control={pair[1]}")
    raise SystemExit("FAIL: non-KSU configuration drift")
Path("evidence/compat-control-config-diff.txt").write_text(
    "PASS: only CONFIG_KSU* options differ; KSU-disabled control omits KSU symbols.\\n" +
    "\\n".join(f"{k}: KSU={ksu.get(k)} compat-control={control.get(k)}" for k in sorted(allow)) + "\\n")
PY

actual_release="$(make -s -C "$SOURCE" LOCALVERSION=-28847731-abT225XXSBEYE4 O="$OUT" ARCH=arm64 kernelrelease)"
test "$actual_release" = "$EXPECTED_RELEASE"
{
  echo "Matched compatibility-only control; KernelSU disabled."
  echo "Source tree retains the same compatibility backports as the KernelSU build."
  echo "Kernel release: $actual_release"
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

python3 - "$EVIDENCE/vmlinux-compat-control-program-headers.txt" "$EVIDENCE/vmlinux-program-headers.txt" > "$EVIDENCE/matched-pt-load-comparison.txt" <<'PY'
from pathlib import Path
import sys
def loads(path):
    rows = []
    for line in Path(path).read_text(errors="replace").splitlines():
        fields = line.split()
        if fields and fields[0] == "LOAD":
            rows.append(fields[1:])
    return rows
control, ksu = map(loads, sys.argv[1:])
print("Matched compatibility-only control vs KernelSU PT_LOAD comparison")
print(f"control PT_LOAD count: {len(control)}")
print(f"KernelSU PT_LOAD count: {len(ksu)}")
if not control or not ksu:
    print("RESULT: INCOMPLETE — no PT_LOAD rows found")
    raise SystemExit(2)
for i in range(max(len(control), len(ksu))):
    a = control[i] if i < len(control) else None
    b = ksu[i] if i < len(ksu) else None
    print(f"segment {i}:")
    print(f"  control: {a}")
    print(f"  KernelSU: {b}")
    if a is None or b is None:
        print("  comparison: segment count differs")
    elif len(a) < 7 or len(b) < 7:
        print("  comparison: unrecognized readelf row format")
    else:
        flags_a, flags_b = "".join(a[5:-1]), "".join(b[5:-1])
        print(f"  flags: control={flags_a} KernelSU={flags_b}")
        print(f"  flags_equal: {flags_a == flags_b}")
        print(f"  full_row_equal: {a == b}")
same_flags = len(control) == len(ksu) and all(
    len(a) >= 7 and len(b) >= 7 and "".join(a[5:-1]) == "".join(b[5:-1])
    for a, b in zip(control, ksu)
)
print(f"ALL_PT_LOAD_FLAGS_EQUAL: {same_flags}")
print("Note: ELF PT_LOAD flags are static ELF metadata; they do not measure live page-table permissions.")
PY

{
  echo "=== Compatibility-control and KernelSU core object sizes ==="
  for rel in fs/namespace.o kernel/seccomp.o security/selinux/hooks.o security/selinux/selinuxfs.o security/selinux/xfrm.o; do
    echo "### $rel"
    if [ -f "$OUT/$rel" ]; then "$SIZE" -B "$OUT/$rel"; else echo "MISSING compat-control object"; fi
    if [ -f "$SOURCE/out/$rel" ]; then "$SIZE" -B "$SOURCE/out/$rel"; else echo "MISSING KernelSU object"; fi
  done
  echo "=== KernelSU built-in archive ==="
  "$SIZE" -B "$SOURCE/out/drivers/kernelsu/built-in.a"
} > "$EVIDENCE/matched-core-object-size-comparison.txt"

{
  echo "=== Image sizes and hashes ==="
  stat -c '%n %s bytes' "$OUT/arch/arm64/boot/Image" "$OUT/arch/arm64/boot/Image.gz" \
    "$SOURCE/out/arch/arm64/boot/Image" "$SOURCE/out/arch/arm64/boot/Image.gz"
  sha256sum "$OUT/arch/arm64/boot/Image" "$OUT/arch/arm64/boot/Image.gz" \
    "$SOURCE/out/arch/arm64/boot/Image" "$SOURCE/out/arch/arm64/boot/Image.gz"
  echo "=== vmlinux file sizes ==="
  stat -c '%n %s bytes' "$OUT/vmlinux" "$SOURCE/out/vmlinux"
} > "$EVIDENCE/matched-image-size-comparison.txt"

echo "PASS: matched compatibility-only control build completed."
