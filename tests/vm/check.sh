#!/bin/sh
# Run inside the test VM as root: sh /mnt/share/check.sh
# Prints everything #7 and #14 need; writes nothing outside /tmp.
S=$(dirname "$0")
# The share's libraries are only for the share's own tools; the guest's
# programs (efibootmgr) must keep using the guest's libraries.
MOKUTIL="env LD_LIBRARY_PATH=$S/lib $S/bin/mokutil"
section() { echo; echo "===== $1"; }
section "os-release";   grep -E "^(PRETTY_NAME|VERSION_ID)" /etc/os-release
section "cmdline";      cat /proc/cmdline
section "uname";        uname -r
section "efi";          ls -d /sys/firmware/efi 2>&1; ls /sys/firmware/efi/efivars 2>/dev/null | grep -E "^(SecureBoot|SetupMode|Mok|Sbat)" 
section "mokutil --sb-state";             $MOKUTIL --sb-state 2>&1
section "mokutil --list-enrolled (subjects)"; $MOKUTIL --list-enrolled 2>&1 | grep -E "^\[key|Subject:" 
section "mokutil --list-sbat-revocations"; $MOKUTIL --list-sbat-revocations 2>&1
section "/boot/efi mount"; findmnt -no SOURCE,FSTYPE,OPTIONS /boot/efi 2>&1; grep -E "/boot/efi" /etc/fstab 2>&1
section "/boot/efi tree"; find /boot/efi -maxdepth 3 -exec ls -ld {} \; 2>&1
section "kernel files";   ls -l /boot/vmlinuz-* /run/live/medium/live/vmlinuz* 2>&1
section "dpkg signed";    dpkg -l 2>/dev/null | grep -E "shim|grub-efi|signed" | awk '{print $1, $2, $3}'
section "efibootmgr";     efibootmgr -v 2>&1 | head -15
section "collect.py (as $(id -un))"
cd $S/repo && python3 -B -c "
import json, sys; sys.path.insert(0, 'src')
from util.boothealth import collect
print(json.dumps(collect.collect('/'), indent=1))"
section "helper (as $(id -un))"; python3 -B src/BootHealthHelper.py
section "rules (as $(id -un)): state = collect.py + helper esp, and esp null"
python3 -B -c "
import json, subprocess, sys; sys.path.insert(0, 'src')
from util.boothealth import collect, rules
state = collect.collect('/')
try:
    esp = json.loads(subprocess.run([sys.executable, '-B', 'src/BootHealthHelper.py'],
                                    capture_output=True, text=True).stdout)
except ValueError:
    esp = None
for label, value in (('with_esp', esp), ('esp_null', None)):
    state['esp'] = value
    result = rules.evaluate(state)
    print('##', label, 'overall=' + result['overall'])
    for f in result['findings']:
        print('  ', f['level'], f['id'], f.get('subject') or f.get('variant') or '')
state['esp'] = esp
print('## state', json.dumps(state, sort_keys=True))
"
section "compare_tools efivars"; PATH=$S/bin:$PATH LD_LIBRARY_PATH=$S/lib python3 -B tests/compare_tools.py efivars 2>&1
for f in /boot/efi/EFI/pardus/*.efi /boot/efi/EFI/BOOT/*.EFI /run/live/medium/EFI/boot/*.efi; do
  [ -f "$f" ] && { section "sha256 $f"; sha256sum "$f"; }
done
section "done"
