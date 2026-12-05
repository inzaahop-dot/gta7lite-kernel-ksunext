#!/system/bin/sh
# Read-only evidence collector for Samsung SM-T225 / T225XXSBEYE4.
# It does not write partitions, change properties, reboot, or invoke flash tools.

set -u

BY_NAME_ROOT="${T225_BY_NAME_ROOT:-}"
SYS_BLOCK_ROOT="${T225_SYS_BLOCK_ROOT:-/sys/class/block}"

echo "=== SM-T225 read-only boot / AVB evidence ==="
echo "Collection time: $(date 2>/dev/null || echo unavailable)"
echo "Kernel release: $(uname -r 2>/dev/null || echo unavailable)"
echo

echo "=== Selected boot properties ==="
if command -v getprop >/dev/null 2>&1; then
  for key in \
    ro.product.model \
    ro.build.fingerprint \
    ro.build.version.release \
    ro.bootloader \
    ro.boot.slot_suffix \
    ro.boot.slot \
    ro.boot.verifiedbootstate \
    ro.boot.flash.locked \
    ro.boot.vbmeta.device_state \
    ro.boot.vbmeta.avb_version \
    ro.boot.avb_version \
    ro.boot.veritymode \
    ro.boot.bootdevice \
    ro.boot.boot_devices; do
    value="$(getprop "$key" 2>/dev/null)"
    [ -n "$value" ] && printf '%s=%s\n' "$key" "$value" || printf '%s=<empty or unavailable>\n' "$key"
  done
else
  echo "getprop unavailable"
fi
echo

# Samsung devices expose by-name links at different locations. Prefer an
# explicit test override, otherwise check common read-only lookup locations.
if [ -z "$BY_NAME_ROOT" ]; then
  for candidate in \
    /dev/block/by-name \
    /dev/block/bootdevice/by-name \
    /dev/block/platform/*/by-name; do
    if [ -d "$candidate" ]; then
      BY_NAME_ROOT="$candidate"
      break
    fi
  done
fi

echo "=== Partition metadata (no partition contents are read) ==="
if [ -z "$BY_NAME_ROOT" ] || [ ! -d "$BY_NAME_ROOT" ]; then
  echo "Partition by-name directory unavailable to this shell."
  echo "Checked /dev/block/by-name, /dev/block/bootdevice/by-name, and /dev/block/platform/*/by-name."
  echo "No partition metadata was collected."
else
  echo "Using by-name directory: $BY_NAME_ROOT"
  found=0
  for name in \
    boot boot_a boot_b vbmeta vbmeta_a vbmeta_b \
    vbmeta_system vbmeta_system_a vbmeta_system_b \
    vbmeta_vendor vbmeta_vendor_a vbmeta_vendor_b \
    recovery dtbo super system vendor product odm system_ext \
    metadata userdata; do
    node="$BY_NAME_ROOT/$name"
    [ -e "$node" ] || [ -L "$node" ] || continue
    found=1

    target=""
    if command -v readlink >/dev/null 2>&1; then
      target="$(readlink -f "$node" 2>/dev/null || readlink "$node" 2>/dev/null || true)"
    fi
    [ -n "$target" ] || target="$node"
    block="${target##*/}"
    sys_size="$SYS_BLOCK_ROOT/$block/size"
    sectors=""

    if [ -r "$sys_size" ]; then
      sectors="$(cat "$sys_size" 2>/dev/null || true)"
    fi

    case "$sectors" in
      ''|*[!0-9]*) sectors="" ;;
    esac

    if [ -n "$sectors" ]; then
      bytes="$(awk -v s="$sectors" 'BEGIN { printf "%.0f", s * 512 }')"
      printf '%s -> %s; source=sysfs; sectors=%s; bytes=%s\\n' "$name" "$target" "$sectors" "$bytes"
    elif command -v blockdev >/dev/null 2>&1; then
      # --getsize64 requests block-device size metadata; it does not read data
      # from the partition and does not modify the device.
      bytes="$(blockdev --getsize64 "$node" 2>/dev/null || true)"
      case "$bytes" in
        ''|*[!0-9]*) printf '%s -> %s; size unavailable (sysfs=%s; blockdev denied/unavailable)\\n' "$name" "$target" "$sys_size" ;;
        *) printf '%s -> %s; source=blockdev-metadata; bytes=%s\\n' "$name" "$target" "$bytes" ;;
      esac
    else
      printf '%s -> %s; size unavailable (sysfs=%s; blockdev command unavailable)\\n' "$name" "$target" "$sys_size"
    fi
  done
  [ "$found" -eq 1 ] || echo "No selected partition names found in $BY_NAME_ROOT."
fi

echo
echo "=== End ==="
echo "Read-only report only. No AVB state, partition, boot image, or device setting was changed."
