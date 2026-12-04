#!/usr/bin/env python3
"""pkexec exit codes of the Boot Health helper in a real desktop session.

    pkexec_test.py

Runs on a throwaway overlay of the installed disk (installed_run.py
--overlay). Installs this checkout's src/ and the boot-health polkit
action from the share (prepare_share.sh), logs in on the LightDM
greeter, and from the XFCE session (Alt+F2) runs /tmp/pk.sh N:

  1     dialog cancelled (Escape)            -> 126 "Request dismissed"
  2     correct password                     -> 0, esp JSON on stdout
  3     new process right after              -> asks again: polkit keeps
                                                auth_admin_keep per caller
  5, 6  one process, pkexec twice            -> one dialog, both 0

A process outside the graphical session (serial console, ssh) has no
authentication agent and gets 127 instead, so the session matters.
Output and screenshots: $PARDUS_VM_OUT/pkexec/.
"""

import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import installed_run as ir  # noqa: E402
from live_check import vmctl  # noqa: E402

HELPER = "/usr/share/pardus/pardus-about/src/BootHealthHelper.py"
POLICY = ("/usr/share/polkit-1/actions/"
          "tr.org.pardus.pkexec.pardus-about.boot-health.policy")
OUT = os.path.join(ir.OUT, "pkexec")

# /tmp/pk.sh N: pkexec the helper, keep stdout, stderr and exit code;
# N=5 calls pkexec a second time from the same shell (result 6).
PK_SH = ("pkexec %(h)s > /tmp/pk$1.out 2> /tmp/pk$1.err; "
         "echo $? > /tmp/pk$1.rc; "
         "[ $1 = 5 ] && { pkexec %(h)s > /tmp/pk6.out 2> /tmp/pk6.err; "
         "echo $? > /tmp/pk6.rc; }; true" % {"h": HELPER})


def shot(name):
    vmctl.screendump("pkexec_" + name)
    os.makedirs(OUT, exist_ok=True)
    shutil.copy(os.path.join(ir.lc.VM, "shots", "pkexec_%s.png" % name),
                OUT)


def run_in_session(n):
    """Start /tmp/pk.sh N from the XFCE run dialog (Alt+F2)."""
    vmctl.send_combo(["alt", "f2"])
    time.sleep(3)
    vmctl.type_text("sh /tmp/pk.sh %d\n" % n, layout="tr")


def main():
    vm = ir.start(overlay="pkexec_overlay")
    try:
        ir.serial_login(leave_tty2=True)
        print(ir.run("pkexec/1_install",
                     "{sudo} cp -r /mnt/share/repo/src/. "
                     "/usr/share/pardus/pardus-about/src/ && "
                     "{sudo} cp /mnt/share/boot-health.policy %s && "
                     "{sudo} chmod 755 %s && pkaction --verbose --action-id "
                     "tr.org.pardus.pkexec.pardus-about.boot-health"
                     % (POLICY, HELPER)))
        ir.run("pkexec/2_script",
               "printf '%%s\\n' '%s' > /tmp/pk.sh; cat /tmp/pk.sh" % PK_SH)

        # Graphical login on the greeter.
        vmctl.send_combo(["ctrl", "alt", "f7"])
        time.sleep(3)
        vmctl.type_text(ir.PASSWORD + "\n")
        time.sleep(25)
        shot("1_desktop")

        run_in_session(1)
        time.sleep(6)
        shot("2_dialog")
        vmctl.send_combo(["esc"])
        time.sleep(4)

        for n, name in ((2, "3_password"), (3, "4_new_process_asks"),
                        (5, "5_same_process_first")):
            run_in_session(n)
            time.sleep(6)
            shot(name)
            vmctl.type_text(ir.PASSWORD + "\n")
            time.sleep(8)
        shot("6_same_process_second")

        print(ir.run("pkexec/3_results",
                     "for i in 1 2 3 5 6; do "
                     "echo \"## run $i rc=$(cat /tmp/pk$i.rc 2>&1)\"; "
                     "echo '-- stderr'; cat /tmp/pk$i.err 2>&1; "
                     "echo '-- stdout'; cat /tmp/pk$i.out 2>&1; echo; done"))
    finally:
        ir.lc.stop(vm)


if __name__ == "__main__":
    main()
