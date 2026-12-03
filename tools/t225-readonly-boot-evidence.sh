#!/system/bin/sh
# Read-only evidence collector for Samsung SM-T225 / T225XXSBEYE4.
# It does not write partitions, change properties, reboot, or invoke flash tools.

set -u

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

echo "=== Partition metadata (no partition contents are read) ==="
BY_NAME="/dev/block/by-name"
if [ ! -d "$BY_NAME" ]; then
  echo "$BY_NAME unavailable to this shell"
  echo "Trying common Samsung by-name locations is intentionally omitted; no device nodes are modified."
  exit 0
fi

for name in \
  boot boot_a boot_b vbmeta vbmeta_a vbmeta_b \
  vbmeta_system vbmeta_system_a vbmeta_system_b \
  recovery dtbo super system vendor product odm system_ext \
  metadata userdata; do
  node="$BY_NAME/$name"
  [ -e "$node" ] || [ -L "$node" ] || continue

  target=""
  if command -v readlink >/dev/null 2>&1; then
    target="$(readlink -f "$node" 2>/dev/null || readlink "$node" 2>/dev/null || true)"
  fi
  [ -n "$target" ] || target="$node"
  block="${target##*/}"
  sys_size="/sys/class/block/$block/size"

  if [ -r "$sys_size" ]; then
    sectors="$(cat "$sys_size" 2>/dev/null)"
    case "$sectors" in
      ''|*[!0-9]*) printf '%s -> %s; sectors=<unreadable>\n' "$name" "$target" ;;
      *)
        bytes="$(awk -v s="$sectors" 'BEGIN { printf "%.0f", s * 512 }')"
        printf '%s -> %s; sectors=%s; bytes=%s\n' "$name" "$target" "$sectors" "$bytes"
        ;;
    esac
  else
    printf '%s -> %s; sysfs size unavailable to this shell\n' "$name" "$target"
  fi
done

echo
echo "=== End ==="
echo "Read-only report only. No AVB state, partition, boot image, or device setting was changed."
