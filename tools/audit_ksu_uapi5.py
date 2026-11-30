#!/usr/bin/env python3
"""Compare the pinned KernelSU Next driver against the official v3.4.2 UAPI-5 reference."""
from pathlib import Path
import re
import sys

ROOT = Path("work/KernelSU-Next")
REF = Path("tools/uapi5-reference")

def fail(message):
    raise SystemExit("UAPI-5 audit failed: " + message)

def strip_comments(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)

def normalize(text):
    return re.sub(r"\s+", " ", strip_comments(text)).strip()

def structs(text):
    text = strip_comments(text)
    found = {}
    for match in re.finditer(r"\bstruct\s+([A-Za-z_]\w*)\s*\{(.*?)\}\s*;", text, re.S):
        found[match.group(1)] = normalize(match.group(2))
    return found

def constants(text):
    found = {}
    for line in strip_comments(text).splitlines():
        m = re.match(r"\s*#define\s+([A-Z][A-Z0-9_]*)\s+(.+?)\s*$", line)
        if m:
            found[m.group(1)] = normalize(m.group(2))
            continue
        m = re.match(r"\s*static\s+const\s+__u(?:8|16|32|64)\s+([A-Z][A-Z0-9_]*)\s*=\s*(.+?)\s*;\s*$", line)
        if m:
            found[m.group(1)] = normalize(m.group(2))
    return found

def compare_structs(reference, candidate, label):
    ref = structs(reference)
    cur = structs(candidate)
    missing = sorted(set(ref) - set(cur))
    if missing:
        fail(f"{label}: stable UAPI structs missing: {missing}")
    changed = [name for name in ref if ref[name] != cur[name]]
    if changed:
        fail(f"{label}: stable UAPI struct layout changed: {changed}")
    return len(ref)

def compare_constants(reference, candidate, prefixes, label):
    ref = constants(reference)
    cur = constants(candidate)
    names = [name for name in ref if name.startswith(prefixes)]
    missing = [name for name in names if name not in cur]
    changed = [name for name in names if name in cur and ref[name] != cur[name]]
    if missing or changed:
        fail(f"{label}: missing={missing}, changed={changed}")
    return len(names)

def main():
    stable_super = (REF / "supercall.h").read_text()
    stable_profile = (REF / "app_profile.h").read_text()
    stable_feature = (REF / "feature.h").read_text()
    cur_super = (ROOT / "uapi/supercall.h").read_text()
    cur_profile = (ROOT / "uapi/app_profile.h").read_text()
    cur_feature = (ROOT / "uapi/feature.h").read_text()

    if not re.search(r"#define\s+KERNEL_SU_UAPI_VERSION\s+5\b", cur_super):
        fail("driver does not report UAPI version 5")
    super_structs = compare_structs(stable_super, cur_super, "supercall.h")
    profile_structs = compare_structs(stable_profile, cur_profile, "app_profile.h")
    ioctl_count = compare_constants(stable_super, cur_super, ("KSU_IOCTL_",), "ioctl constants")
    flag_count = compare_constants(stable_super, cur_super,
                                   ("KSU_GET_INFO_FLAG_", "EVENT_", "KSU_MARK_", "KSU_UMOUNT_",
                                    "KSU_INSTALL_MAGIC", "CHANGE_MANAGER_UID", "GET_SULOG_DUMP_V2",
                                    "CHANGE_KSUVER", "CHANGE_SPOOF_UNAME"),
                                   "UAPI constants")
    feature_enums = re.findall(r"\b(KSU_FEATURE_[A-Z0-9_]+)\s*=\s*(\d+)", strip_comments(stable_feature))
    current_enums = re.findall(r"\b(KSU_FEATURE_[A-Z0-9_]+)\s*=\s*(\d+)", strip_comments(cur_feature))
    if feature_enums != current_enums:
        fail("public feature IDs differ from the stable manager reference")

    dispatch = (ROOT / "kernel/supercall/dispatch.c").read_text()
    table_start = dispatch.find("static const struct ksu_ioctl_cmd_map ksu_ioctl_handlers[]")
    if table_start < 0:
        fail("ioctl dispatch table not found")
    table = dispatch[table_start:]
    if "KSU_IOCTL_LOOKUP_SYMBOLS" in table:
        fail("UAPI-6 LOOKUP_SYMBOLS is registered in the active ioctl table")
    info_start = dispatch.find("static int do_get_info(void")
    info_end = dispatch.find("static int do_get_info_legacy", info_start)
    info = dispatch[info_start:info_end] if info_start >= 0 and info_end > info_start else ""
    if not info or "KSU_GET_INFO_FLAG_BUNDLED" not in info:
        fail("stable UAPI-5 BUNDLED flag behavior is missing")
    if "KSU_GET_INFO_FLAG_PREINIT" in info:
        fail("UAPI-6 PREINIT flag is advertised by GET_INFO")
    event_start = dispatch.find("case EVENT_SERVICES")
    event_end = dispatch.find("default:", event_start)
    event = dispatch[event_start:event_end] if event_start >= 0 and event_end > event_start else ""
    if not event or "services_started" not in event or "return 1;" not in event or "return 0;" not in event:
        fail("stable UAPI-5 EVENT_SERVICES one-shot semantics are missing")

    kbuild = (ROOT / "kernel/Kbuild").read_text()
    if "ifeq ($(KSU_ENABLE_PREINIT),y)" not in kbuild:
        fail("PREINIT is not guarded by the explicit opt-in build flag")
    if "ccflags-y += -DKSU_NO_PREINIT" not in kbuild:
        fail("KSU_NO_PREINIT fallback is missing")

    print(f"PASS: {super_structs} stable supercall structs match v3.4.2 UAPI-5 reference.")
    print(f"PASS: {profile_structs} app-profile structs match v3.4.2 UAPI-5 reference.")
    print(f"PASS: {ioctl_count} stable ioctl constants and {flag_count} UAPI constants match.")
    print(f"PASS: {len(feature_enums)} public feature IDs match exactly.")
    print("PASS: UAPI-5 BUNDLED and EVENT_SERVICES semantics are present.")
    print("PASS: UAPI-6 LOOKUP_SYMBOLS is not registered; PREINIT is not advertised and is compile-gated.")
    print("NOTE: UAPI-6-only declarations remain private in the pinned source header but are not exposed through active UAPI dispatch.")
if __name__ == "__main__":
    main()
