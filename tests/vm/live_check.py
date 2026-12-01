#!/usr/bin/env python3
"""Boot the Pardus ISO live in a firmware MODE and run check.sh in it.

    live_check.py MODE      (sb_off_keys, setup_mode, no_sb)

Starts run_vm.sh, picks English -> Pardus Live in GRUB, adds a serial
console to the kernel line, logs in on ttyS0, runs check.sh as root and
writes results_live_<MODE>.txt plus a screenshot, then stops the VM.
"""

import os
import re
import socket
import subprocess
import sys
import time

VM = os.path.expanduser(
    os.environ.get("PARDUS_VM_DIR", "~/pardus-vm"))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vmctl  # noqa: E402

ISO = "Pardus-25.2-XFCE-amd64.iso"
EXTRA = " console=tty0 console=ttyS0,115200"


def wait_qmp(timeout=60):
    end = time.time() + timeout
    while time.time() < end:
        try:
            vmctl.qmp({"execute": "query-status"})
            return
        except OSError:
            time.sleep(0.5)
    raise SystemExit("QMP did not come up")


def serial_until(pattern, timeout, nudge=0):
    """Wait for pattern on the serial port; press Enter every nudge s."""
    s = socket.socket(socket.AF_UNIX)
    s.connect(vmctl.SERIAL)
    out = b""
    end = time.time() + timeout
    last = 0
    while time.time() < end:
        if nudge and time.time() - last > nudge:
            s.sendall(b"\n")
            last = time.time()
        out += vmctl.serial_read(s, 1)
        if re.search(pattern, out):
            s.close()
            return out
    s.close()
    raise SystemExit("serial: %r not seen in %ss" % (pattern, timeout))


def send_line(line, wait=2):
    s = socket.socket(socket.AF_UNIX)
    s.connect(vmctl.SERIAL)
    s.sendall((line + "\n").encode())
    out = vmctl.serial_read(s, wait)
    s.close()
    return out


def start(mode, iso=ISO, disk=None, fresh_vars=True, vars_file=None):
    """Start the VM in the background and wait for QMP."""
    log = open(os.path.join(VM, "vm_%s.log" % mode), "w")
    env = dict(os.environ, VM_FRESH_VARS="1" if fresh_vars else "0")
    for name in ("VM_ISO", "VM_DISK", "VM_VARS"):
        env.pop(name, None)
    if vars_file:
        env["VM_VARS"] = vars_file
    if iso:
        env["VM_ISO"] = iso
    if disk:
        env["VM_DISK"] = disk
    vm = subprocess.Popen([os.path.join(HERE, "run_vm.sh"), mode],
                          stdout=log, stderr=subprocess.STDOUT, env=env)
    wait_qmp()
    return vm


def stop(vm):
    try:
        vmctl.qmp({"execute": "quit"})
    except OSError:
        pass
    vm.wait(timeout=60)


def screen_pixel(xy):
    """(size, RGB at xy) of the current screen."""
    from PIL import Image
    path = os.path.join(VM, "shots", "_poll.png")
    vmctl.qmp({"execute": "screendump", "arguments": {
        "filename": "/vm/shots/_poll.png", "format": "png"}})
    with Image.open(path) as im:
        im = im.convert("RGB")
        return im.size, im.getpixel(xy)


def wait_screen(test, what, timeout=120):
    end = time.time() + timeout
    while time.time() < end:
        try:
            size, pixel = screen_pixel((512, 249))
            if test(size, pixel):
                return
        except (OSError, ValueError):
            pass
        time.sleep(0.3)
    raise SystemExit("screen: %s not seen in %ss" % (what, timeout))


def grub_menu(size, pixel):
    # highlighted entry bar of the Pardus GRUB theme
    return size == (1024, 768) and all(
        abs(a - b) < 12 for a, b in zip(pixel, (17, 125, 138)))


def grub_editor(size, pixel):
    return size == (1024, 768) and pixel == (0, 0, 0)


def boot_live_serial(mode):
    """From the ISO's GRUB menu, boot Pardus Live with a serial console."""
    wait_screen(grub_menu, "GRUB language menu")
    vmctl.shot("%s_grub" % mode)
    vmctl.send_combo(["down"])
    vmctl.send_combo(["ret"])          # English
    time.sleep(1.5)
    wait_screen(grub_menu, "GRUB main menu")
    vmctl.send_combo(["e"])            # edit "Pardus Live"
    wait_screen(grub_editor, "GRUB editor", 10)
    for key in ("down", "down", "ctrl-e", "left", "left", "left"):
        vmctl.send_combo(key.split("-"))
        time.sleep(0.1)
    vmctl.type_text(EXTRA)
    vmctl.send_combo(["ctrl", "x"])


def sudo(password):
    """sudo prefix that works with or without a sudo password."""
    if password is None:
        return "sudo"
    return "echo %s | sudo -S -p ''" % password


def login_and_mount(user="pardus", password=None, timeout=240, nudge=0):
    serial_until(rb"login: ", timeout, nudge)
    send_line(user, 3)
    if password is not None:
        send_line(password, 8)
    else:
        time.sleep(5)
    s = sudo(password)
    send_line("%s mkdir -p /mnt/share; %s mount -o ro /dev/$(lsblk "
              "-rno NAME,RO,FSTYPE | awk '$2==1 && $3==\"vfat\" "
              "{print $1; exit}') /mnt/share" % (s, s), 4)


def run_to_file(cmd, name, timeout=120):
    out = os.path.join(VM, name)
    with open(out, "w") as f:
        sys.stdout = f
        try:
            vmctl.run(cmd, timeout)
        finally:
            sys.stdout = sys.__stdout__
    return out


def main(mode):
    vm = start(mode)
    try:
        boot_live_serial(mode)
        login_and_mount()
        out = run_to_file("sudo sh /mnt/share/check.sh 2>&1 | cat",
                          "results_live_%s.txt" % mode)
        print(open(out).read())
        vmctl.shot("%s_desktop" % mode)
    finally:
        stop(vm)


if __name__ == "__main__":
    main(sys.argv[1])
