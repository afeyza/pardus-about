#!/usr/bin/env python3
"""Install Pardus 25.2 into pardus_17g.qcow2 with pardus-installer (17g).

Boots the live ISO with the disk attached (firmware MODE, default
sb_off_keys), runs share/install_17g.py as root on the serial console
and keeps the variable store, so the NVRAM boot entry that grub-install
creates survives for the first boot of the installed system
(vars-pardus_17g-MODE.fd, used again by installed_check.py).
"""
import sys
import live_check as lc

mode = sys.argv[1] if len(sys.argv) > 1 else "sb_off_keys"
vm = lc.start(mode, disk="pardus_17g.qcow2", fresh_vars=True,
              vars_file="vars-pardus_17g-%s.fd" % mode)
try:
    lc.boot_live_serial(mode)
    lc.login_and_mount()
    lc.run_to_file("sudo python3 /mnt/share/install_17g.py /dev/vda "
                   "> /tmp/install.log 2>&1; tail -40 /tmp/install.log; "
                   "grep -c INSTALL_DONE /tmp/install.log",
                   "install_17g_%s.txt" % mode, timeout=3600)
    lc.run_to_file("sudo cat /var/log/pardus-installer.log | tail -150",
                   "install_17g_%s_installerlog.txt" % mode, timeout=60)
finally:
    lc.stop(vm)
print(open(lc.os.path.join(lc.VM, "install_17g_%s.txt" % mode)).read())
