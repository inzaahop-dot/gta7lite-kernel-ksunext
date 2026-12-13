#!/usr/bin/env python3
from pathlib import Path

ROOT = Path("source")
KSU_KBUILD = Path("work/KernelSU-Next/kernel/Kbuild")


def read(rel):
    return (ROOT / rel).read_text()


def write(rel, text):
    (ROOT / rel).write_text(text)


def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected exactly one anchor, found {count}")
    return text.replace(old, new, 1)


def patch_function(rel, marker, old, new, label):
    text = read(rel)
    start = text.find(marker)
    if start < 0 or text.find(marker, start + 1) >= 0:
        raise SystemExit(f"{label}: function marker missing or ambiguous")
    end = text.find("\n}", start)
    if end < 0:
        raise SystemExit(f"{label}: function closing brace not found")
    body = text[start:end]
    body = replace_once(body, old, new, label)
    write(rel, text[:start] + body + text[end:])


def patch_after_open(rel, marker, new, label):
    text = read(rel)
    start = text.find(marker)
    if start < 0 or text.find(marker, start + 1) >= 0:
        raise SystemExit(f"{label}: function marker missing or ambiguous")
    brace = text.find("{", start)
    if brace < 0:
        raise SystemExit(f"{label}: opening brace not found")
    text = text[:brace + 1] + new + text[brace + 1:]
    write(rel, text)


# Validate the pinned helper implementations before modifying the kernel tree.
ksu_root = Path("work/KernelSU-Next/kernel")
required_symbols = {
    "ksu_handle_sys_reboot": "supercall/supercall.c",
    "ksu_handle_sys_read": "runtime/ksud_integration.c",
    "ksu_handle_newfstat_ret": "runtime/ksud_integration.c",
    "ksu_handle_fstat64_ret": "runtime/ksud_integration.c",
    "ksu_input_hook": "runtime/ksud_integration.c",
    "ksu_handle_input_handle_event": "runtime/ksud_integration.c",
    "ksu_handle_execveat": "core/init.c",
    "ksu_handle_stat": "feature/sucompat.c",
    "ksu_handle_faccessat": "feature/sucompat.c",
}
for symbol, relative in required_symbols.items():
    source = (ksu_root / relative).read_text(errors="replace")
    if symbol not in source:
        raise SystemExit(f"Pinned KernelSU source missing {symbol} in {relative}")


# fs/stat.c: native and compat path rewrite plus native/compat return hooks.
rel = "fs/stat.c"
text = read(rel)
anchor = "#include <asm/unistd.h>\n"
decls = """#include <asm/unistd.h>

#ifdef CONFIG_KSU
extern int ksu_handle_stat(int *dfd, const char __user **filename_user,
        int *flags);
extern void ksu_handle_newfstat_ret(unsigned int *fd,
        struct stat __user **statbuf_ptr);
#endif
"""
text = replace_once(text, anchor, decls, "stat prototypes")
write(rel, text)

patch_function(rel, "\nSYSCALL_DEFINE4(newfstatat",
    "\tint error;\n\n\terror = vfs_fstatat",
    "\tint error;\n#ifdef CONFIG_KSU\n\tksu_handle_stat(&dfd, &filename, &flag);\n#endif\n\n\terror = vfs_fstatat",
    "native newfstatat path hook")

patch_function(rel, "\nSYSCALL_DEFINE2(newfstat,",
    "\tif (!error)\n\t\terror = cp_new_stat(&stat, statbuf);",
    "\tif (!error)\n\t\terror = cp_new_stat(&stat, statbuf);\n#ifdef CONFIG_KSU\n\tif (!error)\n\t\tksu_handle_newfstat_ret(&fd, &statbuf);\n#endif",
    "native newfstat return hook")

text = read(rel)
fstat64_decl = """#ifdef CONFIG_KSU
extern void ksu_handle_fstat64_ret(unsigned long *fd,
        struct stat64 __user **statbuf_ptr);
#endif

"""
text = replace_once(text, "\nSYSCALL_DEFINE2(fstat64,", "\n" + fstat64_decl + "SYSCALL_DEFINE2(fstat64,", "fstat64 prototype")
write(rel, text)

patch_function(rel, "\nSYSCALL_DEFINE2(fstat64,",
    "\tif (!error)\n\t\terror = cp_new_stat64(&stat, statbuf);",
    "\tif (!error)\n\t\terror = cp_new_stat64(&stat, statbuf);\n#ifdef CONFIG_KSU\n\tif (!error)\n\t\tksu_handle_fstat64_ret(&fd, &statbuf);\n#endif",
    "compat fstat64 return hook")

patch_function(rel, "\nSYSCALL_DEFINE4(fstatat64",
    "\tint error;\n\n\terror = vfs_fstatat",
    "\tint error;\n#ifdef CONFIG_KSU\n\tksu_handle_stat(&dfd, &filename, &flag);\n#endif\n\n\terror = vfs_fstatat",
    "compat fstatat64 path hook")


# fs/exec.c: follow the pinned KSU manual-call-site comment and guard NULL.
rel = "fs/exec.c"
text = read(rel)
exec_decl = """#ifdef CONFIG_KSU
extern int ksu_handle_execveat(int *fd, struct filename **filename_ptr,
        void *argv, void *envp, int *flags);
#endif

"""
text = replace_once(text, "static int __do_execve_file(", exec_decl + "static int __do_execve_file(", "exec prototype")
write(rel, text)
patch_function(rel, "static int __do_execve_file(",
    "\tif (IS_ERR(filename))\n\t\treturn PTR_ERR(filename);",
    "\tif (IS_ERR(filename))\n\t\treturn PTR_ERR(filename);\n#ifdef CONFIG_KSU\n\tif (filename)\n\t\tksu_handle_execveat(&fd, &filename, &argv, &envp, &flags);\n#endif",
    "exec hook at __do_execve_file")


# kernel/reboot.c: declaration on its own line; call after local declarations.
rel = "kernel/reboot.c"
text = read(rel)
reboot_decl = """#ifdef CONFIG_KSU
extern int ksu_handle_sys_reboot(int magic1, int magic2,
        unsigned int cmd, void __user **arg);
#endif

"""
text = replace_once(text, "\nSYSCALL_DEFINE4(reboot", "\n" + reboot_decl + "SYSCALL_DEFINE4(reboot", "reboot prototype")
write(rel, text)
patch_function(rel, "\nSYSCALL_DEFINE4(reboot",
    "\tint ret = 0;",
    "\tint ret = 0;\n#ifdef CONFIG_KSU\n\tksu_handle_sys_reboot(magic1, magic2, cmd, &arg);\n#endif",
    "reboot hook after local declarations")


# fs/open.c: faccessat wrapper.
rel = "fs/open.c"
text = read(rel)
faccess_decl = """#ifdef CONFIG_KSU
extern int ksu_handle_faccessat(int *dfd, const char __user **filename_user,
        int *mode, int *flags);
#endif

"""
text = replace_once(text, "long do_faccessat(", faccess_decl + "long do_faccessat(", "faccessat prototype")
write(rel, text)
patch_after_open(rel, "\nSYSCALL_DEFINE3(faccessat",
    "\n#ifdef CONFIG_KSU\n\tksu_handle_faccessat(&dfd, &filename, &mode, NULL);\n#endif",
    "faccessat hook")


# fs/read_write.c: shared sys_read path used by native and compat table.
rel = "fs/read_write.c"
text = read(rel)
read_decl = """#ifdef CONFIG_KSU
extern void ksu_handle_sys_read(unsigned int fd);
#endif

"""
text = replace_once(text, "\nSYSCALL_DEFINE3(read,", "\n" + read_decl + "SYSCALL_DEFINE3(read,", "read prototype")
write(rel, text)
patch_after_open(rel, "\nSYSCALL_DEFINE3(read,",
    "\n#ifdef CONFIG_KSU\n\tksu_handle_sys_read(fd);\n#endif",
    "read hook")


# drivers/input/input.c: guard both declarations and call.
rel = "drivers/input/input.c"
text = read(rel)
input_decl = """#ifdef CONFIG_KSU
extern bool ksu_input_hook;
extern int ksu_handle_input_handle_event(unsigned int *type,
        unsigned int *code, int *value);
#endif

"""
text = replace_once(text, "void input_event(struct input_dev *dev,", input_decl + "void input_event(struct input_dev *dev,", "input prototypes")
write(rel, text)
patch_function(rel, "void input_event(struct input_dev *dev,",
    "\tunsigned long flags;",
    "\tunsigned long flags;\n#ifdef CONFIG_KSU\n\tif (unlikely(ksu_input_hook))\n\t\tksu_handle_input_handle_event(&type, &code, &value);\n#endif",
    "input hook")


# Kbuild integration.
rel = "drivers/Makefile"
text = read(rel)
if "obj-$(CONFIG_KSU) += kernelsu/" not in text:
    write(rel, text.rstrip() + "\n\nobj-$(CONFIG_KSU) += kernelsu/\n")

rel = "drivers/Kconfig"
text = read(rel)
source_line = 'source "drivers/kernelsu/Kconfig"'
if source_line not in text:
    pos = text.rfind("endmenu")
    if pos < 0:
        raise SystemExit("drivers/Kconfig: endmenu not found")
    text = text[:pos] + source_line + "\n\n" + text[pos:]
    write(rel, text)

rel = "arch/arm64/configs/gta7lite_defconfig"
text = read(rel)
if "CONFIG_KSU=y" not in text:
    text += "\n# KernelSU Next\nCONFIG_KSU=y\nCONFIG_KSU_MANUAL_HOOK=y\n"
elif "CONFIG_KSU_MANUAL_HOOK=y" not in text:
    text += "\nCONFIG_KSU_MANUAL_HOOK=y\n"
write(rel, text)


# Strengthen the pinned Kbuild manual-hook gate to require both native and compat stat paths.
kbuild_text = KSU_KBUILD.read_text()
gate_start = kbuild_text.find("ifeq ($(CONFIG_KSU_MANUAL_HOOK), y)")
gate_end_marker = "endif\nendif"
gate_end = kbuild_text.find(gate_end_marker, gate_start)
if gate_start < 0 or gate_end < 0:
    raise SystemExit("Pinned KernelSU Kbuild manual-hook gate changed; refusing blind patch")
gate_end += len(gate_end_marker)
new_gate = """ifeq ($(CONFIG_KSU_MANUAL_HOOK), y)
HAVE_KSU_HOOK := $(shell grep -q "ksu_handle_sys_reboot" $(srctree)/kernel/reboot.c && grep -q "ksu_handle_execveat(&fd, &filename, &argv, &envp, &flags)" $(srctree)/fs/exec.c && grep -q "ksu_handle_faccessat" $(srctree)/fs/open.c && grep -q "ksu_handle_sys_read" $(srctree)/fs/read_write.c && grep -q "ksu_handle_newfstat_ret" $(srctree)/fs/stat.c && grep -q "ksu_handle_fstat64_ret" $(srctree)/fs/stat.c && grep -q "ksu_handle_input_handle_event" $(srctree)/drivers/input/input.c && grep -c "ksu_handle_stat(&dfd, &filename, &flag)" $(srctree)/fs/stat.c | grep -q '^2$' && echo 0 || echo 1)
ifeq ($(HAVE_KSU_HOOK),0)
$(info -- KernelSU-Next: Hook mode: Manual (native/compat stat, exec, access, read, reboot, input))
endif
endif"""
KSU_KBUILD.write_text(kbuild_text[:gate_start] + new_gate + kbuild_text[gate_end:])


# Machine-check the exact disposable integration before the kernel configuration/build steps.
def body(rel, marker):
    text = read(rel)
    start = text.find(marker)
    if start < 0 or text.find(marker, start + 1) >= 0:
        raise SystemExit(f"validation: ambiguous/missing function marker {rel}: {marker}")
    end = text.find("\n}", start)
    if end < 0:
        raise SystemExit(f"validation: closing brace missing {rel}: {marker}")
    return text[start:end]

checks = {
    "native newfstatat": "ksu_handle_stat(&dfd, &filename, &flag);" in body("fs/stat.c", "\nSYSCALL_DEFINE4(newfstatat"),
    "compat fstatat64": "ksu_handle_stat(&dfd, &filename, &flag);" in body("fs/stat.c", "\nSYSCALL_DEFINE4(fstatat64"),
    "native newfstat return": "ksu_handle_newfstat_ret(&fd, &statbuf);" in body("fs/stat.c", "\nSYSCALL_DEFINE2(newfstat,"),
    "compat fstat64 return": "ksu_handle_fstat64_ret(&fd, &statbuf);" in body("fs/stat.c", "\nSYSCALL_DEFINE2(fstat64,"),
    "exec documented site": "ksu_handle_execveat(&fd, &filename, &argv, &envp, &flags);" in body("fs/exec.c", "static int __do_execve_file("),
    "exec NULL guard": "if (filename)" in body("fs/exec.c", "static int __do_execve_file("),
    "no exec duplicate": "ksu_handle_execveat(" not in body("fs/exec.c", "static int do_execveat_common("),
    "faccessat": "ksu_handle_faccessat(&dfd, &filename, &mode, NULL);" in body("fs/open.c", "SYSCALL_DEFINE3(faccessat"),
    "read": "ksu_handle_sys_read(fd);" in body("fs/read_write.c", "SYSCALL_DEFINE3(read,"),
    "reboot": "ksu_handle_sys_reboot(magic1, magic2, cmd, &arg);" in body("kernel/reboot.c", "\nSYSCALL_DEFINE4(reboot"),
    "input": "ksu_handle_input_handle_event(&type, &code, &value);" in body("drivers/input/input.c", "void input_event(struct input_dev *dev,"),
}
failed = [name for name, passed in checks.items() if not passed]
if failed:
    raise SystemExit("C106 integration checks failed: " + ", ".join(failed))
if 'source "drivers/kernelsu/Kconfig"' not in read("drivers/Kconfig"):
    raise SystemExit("drivers/Kconfig is missing the KernelSU Kconfig source")
if "obj-$(CONFIG_KSU) += kernelsu/" not in read("drivers/Makefile"):
    raise SystemExit("drivers/Makefile is missing the KernelSU object directory")
if "*/\n#ifdef CONFIG_KSU\nextern int ksu_handle_sys_reboot" not in read("kernel/reboot.c"):
    raise SystemExit("reboot prototype is not on its own preprocessor line")
Path("evidence/c106-manual-hook-validation.txt").write_text(
    "\n".join(f"PASS: {name}" for name in checks) +
    "\nPASS: Kconfig/Makefile wiring\nPASS: reboot prototype formatting\n"
)
print("C106 corrected manual-hook integration passed all source assertions.")
