#!/bin/bash
# Start a Pardus test VM inside the rootless Pardus container.
# Usage: run_vm.sh MODE [extra qemu args...]
#   sb_on        OVMF + Microsoft keys, Secure Boot on
#   sb_off_keys  OVMF + Microsoft keys, Secure Boot disabled
#   setup_mode   OVMF with Secure Boot support, no keys (Setup Mode)
#   no_sb        OVMF built without Secure Boot support
#   legacy       SeaBIOS (no UEFI)
# Media are chosen with VM_ISO / VM_DISK (file names in $PARDUS_VM_DIR).
# Control: QMP at $PARDUS_VM_DIR/qmp.sock, serial at .../serial.sock.
# Settings: PARDUS_VM_DIR (default ~/pardus-vm), UDOCKER (default
# udocker), PARDUS_CONTAINER (default pardus252), UDOCKER_DIR as usual.
# The container needs qemu-system-x86, qemu-utils and ovmf installed.
set -eu
MODE=$1; shift
VM=${PARDUS_VM_DIR:-$HOME/pardus-vm}
O=/usr/share/OVMF
case $MODE in
  sb_on)       CODE=$O/OVMF_CODE_4M.ms.fd;      VARS_SRC=$O/OVMF_VARS_4M.ms.fd ;;
  sb_off_keys) CODE=$O/OVMF_CODE_4M.ms.fd;      VARS_SRC=/vm/vars_sb_off_keys.fd ;;
  setup_mode)  CODE=$O/OVMF_CODE_4M.secboot.fd; VARS_SRC=$O/OVMF_VARS_4M.fd ;;
  no_sb)       CODE=$O/OVMF_CODE_4M.fd;         VARS_SRC=$O/OVMF_VARS_4M.fd ;;
  legacy)      CODE=; VARS_SRC= ;;
  *) echo "unknown mode $MODE" >&2; exit 2 ;;
esac
# Variable store per mode (or VM_VARS=<file name>), kept between runs
# unless VM_FRESH_VARS=1.
VARS=/vm/${VM_VARS:-vars-$MODE.fd}
FW=""
if [ -n "$CODE" ]; then
  FW="-global driver=cfi.pflash01,property=secure,value=on \
      -drive if=pflash,format=raw,unit=0,readonly=on,file=$CODE \
      -drive if=pflash,format=raw,unit=1,file=$VARS"
fi
MEDIA=""
[ -n "${VM_ISO:-}" ]  && MEDIA="$MEDIA -drive file=/vm/${VM_ISO},media=cdrom,readonly=on,if=none,id=cd0 -device ide-cd,drive=cd0,bootindex=2"
[ -n "${VM_DISK:-}" ] && MEDIA="$MEDIA -drive file=/vm/${VM_DISK},if=none,id=hd0 -device virtio-blk-pci,drive=hd0,bootindex=1"
rm -f $VM/qmp.sock $VM/serial.sock
exec ${UDOCKER:-udocker} run --nobanner -v $VM:/vm -v /dev/kvm:/dev/kvm \
  ${PARDUS_CONTAINER:-pardus252} /bin/bash -c "
  if [ -n '$CODE' ] && { [ ! -f $VARS ] || [ '${VM_FRESH_VARS:-0}' = 1 ]; }; then cp $VARS_SRC $VARS; fi
  exec qemu-system-x86_64 -name pardus-$MODE -accel kvm -cpu host -smp 4 -m 4096 \
    -machine q35,smm=on $FW $MEDIA \
    -drive file=fat:/vm/share,format=raw,if=none,id=share,readonly=on -device virtio-blk-pci,drive=share \
    -vga std -display none -nic user,model=virtio-net-pci \
    -qmp unix:/vm/qmp.sock,server,nowait \
    -serial unix:/vm/serial.sock,server,nowait $*
"
