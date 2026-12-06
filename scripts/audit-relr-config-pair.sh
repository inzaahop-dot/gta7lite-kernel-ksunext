#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0
#
# Compare RELR Kconfig capability detection with existing and explicit LLVM
# NM/OBJCOPY tool resolution. This script runs olddefconfig only.
#
# Required environment:
#   SOURCE_DIR STOCK_CONFIG OUT_ROOT CROSS_COMPILE CC HOSTCC HOSTCXX
#   LLVM_NM LLVM_OBJCOPY
#
# Optional:
#   CLANG_TRIPLE (default: aarch64-linux-gnu-)
#   LOCALVERSION (default: -28847731-abT225XXSBEYE4)

set -euo pipefail

: "${SOURCE_DIR:?SOURCE_DIR must point to the exact kernel source tree}"
: "${STOCK_CONFIG:?STOCK_CONFIG must point to the captured stock .config}"
: "${OUT_ROOT:?OUT_ROOT must be a fresh evidence output directory}"
: "${CROSS_COMPILE:?CROSS_COMPILE must be the pinned AArch64 cross prefix}"
: "${CC:?CC must be the pinned Clang executable}"
: "${HOSTCC:?HOSTCC must be the pinned host C compiler}"
: "${HOSTCXX:?HOSTCXX must be the pinned host C++ compiler}"

: "${LLVM_NM:?LLVM_NM must point to the pinned llvm-nm}"
: "${LLVM_OBJCOPY:?LLVM_OBJCOPY must point to the pinned llvm-objcopy}"

CLANG_TRIPLE="${CLANG_TRIPLE:-aarch64-linux-gnu-}"
LOCALVERSION="${LOCALVERSION:--28847731-abT225XXSBEYE4}"

for file in "$SOURCE_DIR/Makefile" "$SOURCE_DIR/init/Kconfig" \
            "$SOURCE_DIR/scripts/tools-support-relr.sh" "$STOCK_CONFIG"; do
    [[ -s "$file" ]] || { echo "Missing required input: $file" >&2; exit 2; }
done
for tool in "$CC" "$HOSTCC" "$HOSTCXX" "$LLVM_NM" "$LLVM_OBJCOPY"; do
    [[ -x "$tool" ]] || { echo "Required executable not found: $tool" >&2; exit 2; }
done
command -v make >/dev/null
command -v sha256sum >/dev/null
command -v python3 >/dev/null

if [[ -e "$OUT_ROOT" ]] && [[ -n "$(find "$OUT_ROOT" -mindepth 1 -maxdepth 1 -print -quit)" ]]; then
    echo "OUT_ROOT must be empty; refusing to reuse or overwrite evidence." >&2
    exit 2
fi
mkdir -p "$OUT_ROOT"

SOURCE_DIR="$(cd "$SOURCE_DIR" && pwd)"
STOCK_CONFIG="$(cd "$(dirname "$STOCK_CONFIG")" && pwd)/$(basename "$STOCK_CONFIG")"
OUT_ROOT="$(cd "$OUT_ROOT" && pwd)"

{
    echo "SOURCE_DIR=$SOURCE_DIR"
    echo "STOCK_CONFIG=$STOCK_CONFIG"
    echo "CROSS_COMPILE=$CROSS_COMPILE"
    echo "CC=$CC"
    echo "HOSTCC=$HOSTCC"
    echo "HOSTCXX=$HOSTCXX"

    echo "LLVM_NM=$LLVM_NM"
    echo "LLVM_OBJCOPY=$LLVM_OBJCOPY"
    echo "CLANG_TRIPLE=$CLANG_TRIPLE"
    echo "LOCALVERSION=$LOCALVERSION"
    echo
    sha256sum "$STOCK_CONFIG" "$SOURCE_DIR/Makefile" "$SOURCE_DIR/init/Kconfig" \
        "$SOURCE_DIR/scripts/tools-support-relr.sh"
    sha256sum "$CC" "$HOSTCC" "$HOSTCXX" "$LLVM_NM" "$LLVM_OBJCOPY"
} > "$OUT_ROOT/inputs-and-tool-hashes.txt"

base_args=(
    "-C" "$SOURCE_DIR"
    "LOCALVERSION=$LOCALVERSION"
    "ARCH=arm64"
    "CROSS_COMPILE=$CROSS_COMPILE"
    "CC=$CC"
    "HOSTCC=$HOSTCC"
    "HOSTCXX=$HOSTCXX"
    "CLANG_TRIPLE=$CLANG_TRIPLE"
)

resolve_tools() {
    local output_dir="$1"
    shift
    make -s "${base_args[@]}" "O=$output_dir" "$@" \
        --eval='relr_audit_dump_8731:;@printf "%s\\n" "CC=$(CC)" "LD=$(LD)" "NM=$(NM)" "OBJCOPY=$(OBJCOPY)"' \
        relr_audit_dump_8731
}

run_arm() {
    local name="$1"
    local output_dir="$OUT_ROOT/$name"
    shift
    mkdir -p "$output_dir"
    cp "$STOCK_CONFIG" "$output_dir/.config"
    sha256sum "$output_dir/.config" > "$OUT_ROOT/$name-input-config.sha256"

    echo "Running olddefconfig for $name"
    make "${base_args[@]}" "O=$output_dir" "$@" olddefconfig \
        > "$OUT_ROOT/$name-olddefconfig.log" 2>&1

    resolve_tools "$output_dir" "$@" > "$OUT_ROOT/$name-resolved-tools.txt"
    local cc ld nm objcopy
    cc="$(sed -n 's/^CC=//p' "$OUT_ROOT/$name-resolved-tools.txt" | head -n1)"
    ld="$(sed -n 's/^LD=//p' "$OUT_ROOT/$name-resolved-tools.txt" | head -n1)"
    nm="$(sed -n 's/^NM=//p' "$OUT_ROOT/$name-resolved-tools.txt" | head -n1)"
    objcopy="$(sed -n 's/^OBJCOPY=//p' "$OUT_ROOT/$name-resolved-tools.txt" | head -n1)"

    set +e
    env CC="$cc" LD="$ld" NM="$nm" OBJCOPY="$objcopy" \
        "$SOURCE_DIR/scripts/tools-support-relr.sh" \
        > "$OUT_ROOT/$name-relr-probe.log" 2>&1
    local probe_status=$?
    set -e
    echo "$probe_status" > "$OUT_ROOT/$name-relr-probe.exit"

    cp "$output_dir/.config" "$OUT_ROOT/$name.config"
    if grep -q '^CONFIG_TOOLS_SUPPORT_RELR=y$' "$output_dir/.config"; then
        echo y > "$OUT_ROOT/$name-relr-config-value.txt"
    elif grep -q '^# CONFIG_TOOLS_SUPPORT_RELR is not set$' "$output_dir/.config"; then
        echo n > "$OUT_ROOT/$name-relr-config-value.txt"
    else
        # A hidden bool with no serialized entry is disabled in this .config.
        echo n > "$OUT_ROOT/$name-relr-config-value.txt"
    fi
}

run_arm arm-a-existing-tools
common_ld="$(sed -n 's/^LD=//p' "$OUT_ROOT/arm-a-existing-tools-resolved-tools.txt" | head -n1)"
[[ -n "$common_ld" ]] || { echo "Could not resolve Arm A LD" >&2; exit 2; }
run_arm arm-b-llvm-nm-objcopy "LD=$common_ld" "NM=$LLVM_NM" "OBJCOPY=$LLVM_OBJCOPY"

python3 - "$OUT_ROOT" <<'PY'
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])

def parse(path):
    values = {}
    for line in path.read_text(errors="strict").splitlines():
        m = re.match(r"^(CONFIG_[A-Za-z0-9_]+)=(.*)$", line)
        if m:
            values[m.group(1)] = m.group(2)
            continue
        m = re.match(r"^# (CONFIG_[A-Za-z0-9_]+) is not set$", line)
        if m:
            values[m.group(1)] = "n"
    return values

a = parse(root / "arm-a-existing-tools.config")
b = parse(root / "arm-b-llvm-nm-objcopy.config")
diffs = [
    (key, a.get(key, "<missing>"), b.get(key, "<missing>"))
    for key in sorted(set(a) | set(b))
    if a.get(key) != b.get(key)
]
expected = [item for item in diffs if item[0] != "CONFIG_TOOLS_SUPPORT_RELR"]

a_relr = (root / "arm-a-existing-tools-relr-config-value.txt").read_text().strip()
b_relr = (root / "arm-b-llvm-nm-objcopy-relr-config-value.txt").read_text().strip()
a_probe = int((root / "arm-a-existing-tools-relr-probe.exit").read_text().strip())
b_probe = int((root / "arm-b-llvm-nm-objcopy-relr-probe.exit").read_text().strip())
input_hashes = []
for name in ("arm-a-existing-tools-input-config.sha256",
             "arm-b-llvm-nm-objcopy-input-config.sha256"):
    input_hashes.append((root / name).read_text().split()[0])

same_input = len(set(input_hashes)) == 1
only_relr_changed = bool(diffs) and not expected
expected_transition = a_relr == "n" and b_relr == "y" and a_probe != 0 and b_probe == 0

lines = [
    "RELR TWO-ARM CONFIGURATION AUDIT",
    f"ARM_A_CONFIG_RELR={a_relr}",
    f"ARM_B_CONFIG_RELR={b_relr}",
    f"ARM_A_PROBE_EXIT={a_probe}",
    f"ARM_B_PROBE_EXIT={b_probe}",
    f"IDENTICAL_STOCK_CONFIG_INPUTS={str(same_input).upper()}",
    f"ONLY_RELR_OPTION_DIFFERS={str(only_relr_changed).upper()}",
    f"EXPECTED_TOOL_CAPABILITY_TRANSITION={str(expected_transition).upper()}",
    f"TOTAL_CONFIG_DIFFERENCES={len(diffs)}",
    "",
    "FULL CONFIG DIFFERENCES:",
]
lines.extend(f"{key}: arm_a={old} | arm_b={new}" for key, old, new in diffs)
if not diffs:
    lines.append("(none)")
status = "PASS" if same_input and only_relr_changed and expected_transition else "INCONCLUSIVE"
lines.extend(["", f"RESULT={status}"])
(root / "comparison-summary.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
PY

sha256sum "$OUT_ROOT"/*.config "$OUT_ROOT"/*.txt "$OUT_ROOT"/*.log \
    > "$OUT_ROOT/evidence-sha256.txt"
echo "Evidence written to: $OUT_ROOT"
