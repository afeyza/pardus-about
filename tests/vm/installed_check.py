#!/usr/bin/env python3
"""Boot the installed disk and run check.sh as the user and as root.

    installed_check.py MODE DISK TAG

Boots DISK only (no ISO), keeping the variable store from the install
run. Logs in on tty2 with key presses (pardus/pardus), starts a serial
getty for this boot only (nothing is written to the installed system),
then works over the serial console. Writes results_installed_<TAG>_*.
"""

import sys
import time

import live_check as lc
from live_check import vmctl

mode, disk, tag = sys.argv[1], sys.argv[2], sys.argv[3]
PASSWORD = "pardus"
# Each installed disk keeps its own variable store (its boot entry).
VARS = "vars-%s-%s.fd" % (disk.rsplit(".", 1)[0], mode)

vm = lc.start(mode, iso=None, disk=disk, fresh_vars=False, vars_file=VARS)
try:
    time.sleep(45)                         # firmware, GRUB timeout, desktop
    vmctl.shot("installed_%s_boot" % tag)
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
    vmctl.shot("installed_%s_tty2" % tag)
    lc.login_and_mount(user="pardus", password=PASSWORD, timeout=60,
                       nudge=5)
    lc.run_to_file("sh /mnt/share/check.sh 2>&1 | cat",
                   "results_installed_%s_user.txt" % tag)
    S = lc.sudo(PASSWORD)
    lc.run_to_file("%s sh /mnt/share/check.sh 2>&1 | cat" % S,
                   "results_installed_%s_root.txt" % tag)
    lc.run_to_file("cat /etc/fstab; echo; %s efibootmgr -v; echo; "
                   "ls -la /boot/efi/EFI/*; echo; "
                   "%s env PATH=/mnt/share/bin:$PATH "
                   "LD_LIBRARY_PATH=/mnt/share/lib "
                   "sh -c 'for f in /boot/efi/EFI/*/*.efi "
                   "/boot/efi/EFI/*/*.EFI;"
                   " do echo \"## $f\"; sbverify --list \"$f\" 2>&1 | head -3;"
                   " sha256sum \"$f\"; done'" % (S, S),
                   "results_installed_%s_extra.txt" % tag)
finally:
    lc.stop(vm)
