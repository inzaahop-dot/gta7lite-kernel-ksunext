#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0
# Mock-only integration test for audit-relr-config-pair.sh.
# No real Kbuild, compiler, kernel source, or device operation is performed.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$TMP/source/init" "$TMP/source/scripts" "$TMP/fake-bin"
printf 'mock Makefile\n' > "$TMP/source/Makefile"
printf 'mock Kconfig\n' > "$TMP/source/init/Kconfig"
cat > "$TMP/source/scripts/tools-support-relr.sh" <<'PROBE'
#!/usr/bin/env bash
[[ "$NM" == */llvm-nm && "$OBJCOPY" == */llvm-objcopy ]]
PROBE
chmod +x "$TMP/source/scripts/tools-support-relr.sh"
printf 'CONFIG_MOCK=y\nCONFIG_TOOLS_SUPPORT_RELR=y\n' > "$TMP/stock.config"

for tool in clang hostcc hostcxx llvm-nm llvm-objcopy ld gnu-nm gnu-objcopy; do
    printf '#!/bin/sh\nexit 0\n' > "$TMP/fake-bin/$tool"
    chmod +x "$TMP/fake-bin/$tool"
done

cat > "$TMP/fake-bin/make" <<'MOCK_MAKE'
#!/usr/bin/env bash
set -euo pipefail
out=""
cc="clang"
ld="/mock/ld"
nm="/mock/gnu-nm"
objcopy="/mock/gnu-objcopy"
olddefconfig=0
dump=0
for arg in "$@"; do
    case "$arg" in
        O=*) out="${arg#O=}" ;;
        CC=*) cc="${arg#CC=}" ;;
        LD=*) ld="${arg#LD=}" ;;
        NM=*) nm="${arg#NM=}" ;;
        OBJCOPY=*) objcopy="${arg#OBJCOPY=}" ;;
        olddefconfig) olddefconfig=1 ;;
        relr_audit_dump_8731) dump=1 ;;
    esac
done
if [[ "$dump" == 1 ]]; then
    printf 'CC=%s\nLD=%s\nNM=%s\nOBJCOPY=%s\n' "$cc" "$ld" "$nm" "$objcopy"
    exit 0
fi
if [[ "$olddefconfig" == 1 ]]; then
    [[ -n "$out" && -s "$out/.config" ]]
    tmp="$out/.config.mock"
    grep -v -E '^(CONFIG_TOOLS_SUPPORT_RELR=|# CONFIG_TOOLS_SUPPORT_RELR is not set$)' "$out/.config" > "$tmp" || true
    if [[ "$nm" == */llvm-nm && "$objcopy" == */llvm-objcopy ]]; then
        printf 'CONFIG_TOOLS_SUPPORT_RELR=y\n' >> "$tmp"
    else
        printf '# CONFIG_TOOLS_SUPPORT_RELR is not set\n' >> "$tmp"
    fi
    mv "$tmp" "$out/.config"
    exit 0
fi
echo "Unexpected make invocation: $*" >&2
exit 90
MOCK_MAKE
chmod +x "$TMP/fake-bin/make"

export PATH="$TMP/fake-bin:$PATH"
export SOURCE_DIR="$TMP/source"
export STOCK_CONFIG="$TMP/stock.config"
export OUT_ROOT="$TMP/evidence"
export CROSS_COMPILE="aarch64-linux-gnu-"
export CC="$TMP/fake-bin/clang"
export HOSTCC="$TMP/fake-bin/hostcc"
export HOSTCXX="$TMP/fake-bin/hostcxx"
export LLVM_NM="$TMP/fake-bin/llvm-nm"
export LLVM_OBJCOPY="$TMP/fake-bin/llvm-objcopy"

bash -n "$ROOT/scripts/audit-relr-config-pair.sh"
bash "$ROOT/scripts/audit-relr-config-pair.sh"

summary="$OUT_ROOT/comparison-summary.txt"
grep -q '^ARM_A_CONFIG_RELR=n$' "$summary"
grep -q '^ARM_B_CONFIG_RELR=y$' "$summary"
grep -q '^ARM_A_PROBE_EXIT=1$' "$summary"
grep -q '^ARM_B_PROBE_EXIT=0$' "$summary"
grep -q '^IDENTICAL_STOCK_CONFIG_INPUTS=TRUE$' "$summary"
grep -q '^ONLY_RELR_OPTION_DIFFERS=TRUE$' "$summary"
grep -q '^EXPECTED_TOOL_CAPABILITY_TRANSITION=TRUE$' "$summary"
grep -q '^TOTAL_CONFIG_DIFFERENCES=1$' "$summary"
grep -q '^RESULT=PASS$' "$summary"

# Reusing non-empty evidence must fail closed rather than overwrite it.
set +e
bash "$ROOT/scripts/audit-relr-config-pair.sh" >/dev/null 2>&1
reuse_status=$?
set -e
[[ "$reuse_status" -eq 2 ]]

echo "PASS: mock harness exercised both arms, evidence comparison, and overwrite refusal."
echo "LIMIT: this validates script control flow only; it is not a real Kbuild/RELR result."
