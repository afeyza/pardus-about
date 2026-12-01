#!/usr/bin/python3
"""Run Pardus's own installer engine (pardus-installer / 17g) unattended.

Run as root in the Pardus live session:
    python3 /mnt/share/install_17g.py /dev/vda

Does what the GUI's "automated install" path does (gtk_interface.py:
automated_install_button_event + do_install) with the GUI defaults:
whole disk, ext4, no swap, no LVM/LUKS. Only the form values are
filled in here; partitioning, copying, fstab and grub-install are the
installer's own code.
"""

import os
import sys

DISK = sys.argv[1]

os.chdir("/lib/live-installer")
sys.path.insert(0, "/lib/live-installer")

import config  # noqa: E402
from installer import InstallerEngine, Setup  # noqa: E402

config.set("automated", True)

setup = Setup()
setup.automated = True
setup.expert_mode = False
setup.replace_windows = False
setup.disk = DISK
setup.diskname = DISK
setup.grub_device = DISK
setup.fstype = "ext4"
setup.lvm = False
setup.luks = False
setup.badblocks = False
setup.create_swap = False
setup.swap_size = 0
setup.install_updates = False
setup.minimal_installation = False
setup.language = "tr_TR"
setup.timezone = "Europe/Istanbul"
setup.keyboard_model = "pc105"
setup.keyboard_layout = "tr"
setup.keyboard_variant = ""
setup.username = "pardus"
setup.real_name = "Pardus"
setup.password1 = setup.password2 = "pardus"
setup.hostname = "pardus-vm"
setup.autologin = False
print("gptonefi:", setup.gptonefi, flush=True)

engine = InstallerEngine(setup)


def progress(current, total, pulse, done, message, nolog=False):
    print("[progress] {}".format(message), flush=True)


def error(message, *args):
    print("[ERROR] {}".format(message), flush=True)


engine.set_progress_hook(progress)
engine.set_error_hook(error)
engine.start_installation()
engine.finish_installation()
print("INSTALL_DONE", flush=True)
