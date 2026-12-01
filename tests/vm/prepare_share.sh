#!/bin/bash
# Fill $PARDUS_VM_DIR/share, the read-only FAT disk every test VM gets:
# the module from this checkout, the guest scripts, and mokutil/sbverify
# (with the two libraries the Pardus live system lacks) copied from the
# Pardus container. Also makes the "Secure Boot off, keys enrolled"
# variable store (needs virt-fw-vars: pip install virt-firmware).
set -eu
HERE=$(cd "$(dirname "$0")" && pwd)
REPO=$(cd "$HERE/../.." && pwd)
VM=${PARDUS_VM_DIR:-$HOME/pardus-vm}
U="${UDOCKER:-udocker} run --nobanner -v $VM:/vm ${PARDUS_CONTAINER:-pardus252}"
mkdir -p "$VM/share/bin" "$VM/share/lib" "$VM/share/repo/tests" "$VM/shots"
cp -r "$REPO/src" "$VM/share/repo/"
cp "$REPO/tests/compare_tools.py" "$VM/share/repo/tests/"
cp "$HERE/check.sh" "$HERE/install_17g.py" "$VM/share/"
$U /bin/bash -c '
  cp /usr/bin/mokutil /usr/bin/sbverify /vm/share/bin/
  cp -L /lib/x86_64-linux-gnu/libefivar.so.1 \
        /lib/x86_64-linux-gnu/libkeyutils.so.1 /vm/share/lib/
  cp /usr/share/OVMF/OVMF_VARS_4M.ms.fd /vm/ms_vars.fd'
virt-fw-vars -i "$VM/ms_vars.fd" --set-false SecureBootEnable \
  -o "$VM/vars_sb_off_keys.fd"
echo "share ready in $VM/share"
