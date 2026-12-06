#!/usr/bin/env python3
"""Boot the installed disk and run one command on its serial console.

    installed_run.py [--overlay] [--timeout SECS] NAME 'COMMAND'

Boots pardus_17g.qcow2 in sb_off_keys with the variable store of its
install (vars-pardus_17g-sb_off_keys.fd), logs in like
installed_check.py and writes the output of COMMAND, run as the user
"pardus", to $PARDUS_VM_OUT/NAME.txt (default $PARDUS_VM_DIR/out).
"{sudo}" in COMMAND becomes a sudo prefix that sends the password.

--overlay boots a throwaway qcow2 overlay in $PARDUS_VM_OUT instead, so
COMMAND may change the system (install packages) while the installed
disk stays as it is.
"""

import argparse
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import live_check as lc  # noqa: E402
from live_check import vmctl  # noqa: E402

PASSWORD = "pardus"
SUDO = lc.sudo(PASSWORD)
MODE = "sb_off_keys"
DISK = "pardus_17g.qcow2"
VARS = "vars-pardus_17g-%s.fd" % MODE
OUT = os.path.expanduser(os.environ.get(
    "PARDUS_VM_OUT", os.path.join(lc.VM, "out")))


def make_overlay(name):
    """Overlay of the installed disk in OUT, linked into PARDUS_VM_DIR.

    Returns (disk, vars) file names to pass to lc.start.
    """
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".qcow2")
    if os.path.exists(path):
        os.remove(path)
    subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", "-b",
                    os.path.join(lc.VM, DISK), "-F", "qcow2", path],
                   check=True)
    link = os.path.join(lc.VM, name + ".qcow2")
    if os.path.lexists(link):
        os.remove(link)
    os.symlink(path, link)
    vars_file = "vars-%s-%s.fd" % (name, MODE)
    shutil.copy(os.path.join(lc.VM, VARS), os.path.join(lc.VM, vars_file))
    return name + ".qcow2", vars_file


def start(overlay=None):
    """Start the installed system; returns the VM process."""
    disk, vars_file = make_overlay(overlay) if overlay else (DISK, VARS)
    return lc.start(MODE, iso=None, disk=disk, fresh_vars=False,
                    vars_file=vars_file)


def serial_login(leave_tty2=False):
    """Log in on tty2, start a serial getty for this boot, log in there.

    With leave_tty2 the tty2 shell is closed again, so the graphical
    greeter can be used afterwards.
    """
    time.sleep(45)                     # firmware, GRUB timeout, greeter
    vmctl.send_combo(["ctrl", "alt", "f2"])
    time.sleep(3)
    vmctl.type_text("pardus\n")
    time.sleep(2)
    vmctl.type_text(PASSWORD + "\n")
    time.sleep(4)
    # The installed system has a Turkish Q keyboard (chosen at install).
    vmctl.type_text("sudo systemctl start serial-getty@ttyS0.service\n",
                    layout="tr")
    time.sleep(2)
    vmctl.type_text(PASSWORD + "\n")
    time.sleep(3)
    if leave_tty2:
        vmctl.type_text("exit\n", layout="tr")
    lc.login_and_mount(user="pardus", password=PASSWORD, timeout=60,
                       nudge=5)


def run(name, command, timeout=120):
    """Run command on the serial console, output to OUT/name.txt."""
    target = os.path.join(OUT, name + ".txt")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    out = lc.run_to_file(command.replace("{sudo}", SUDO),
                         "_run_%s.txt" % name.replace("/", "_"),
                         timeout=timeout)
    shutil.move(out, target)
    with open(target) as f:
        return f.read()


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--overlay", action="store_true")
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("name")
    parser.add_argument("command")
    args = parser.parse_args()
    vm = start(overlay=args.name + "_overlay" if args.overlay else None)
    try:
        serial_login()
        print(run(args.name, args.command, args.timeout))
    finally:
        lc.stop(vm)


if __name__ == "__main__":
    main()
