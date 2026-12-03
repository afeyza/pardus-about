#!/usr/bin/env python3
"""Drive the test VM started by run_vm.sh through QMP and its serial port.

    vmctl.py shot NAME           screenshot -> $PARDUS_VM_DIR/shots/NAME.png
    vmctl.py keys TEXT...        type text (\\n = Enter)
    vmctl.py key QCODE...        press keys, e.g. key ctrl-x esc down ret
    vmctl.py run 'CMD' [SECS]    run a shell command on the serial console
    vmctl.py serial [SECS]       print serial output for SECS seconds
    vmctl.py quit                stop the VM
"""

import json
import os
import socket
import sys
import time

VM = os.path.expanduser(
    os.environ.get("PARDUS_VM_DIR", "~/pardus-vm"))
QMP = os.path.join(VM, "qmp.sock")
SERIAL = os.path.join(VM, "serial.sock")
# The VM directory as QEMU sees it (inside the container it is /vm).
QEMU_VM = VM if os.environ.get("PARDUS_VM_NATIVE") == "1" else "/vm"

KEYMAP = {
    " ": "spc", "\n": "ret", "\t": "tab", "-": "minus", "=": "equal",
    ".": "dot", ",": "comma", "/": "slash", ";": "semicolon",
    "'": "apostrophe", "[": "bracket_left", "]": "bracket_right",
    "\\": "backslash", "`": "grave_accent",
}
SHIFTED = {
    "_": "minus", "+": "equal", ">": "dot", "<": "comma", "?": "slash",
    ":": "semicolon", '"': "apostrophe", "{": "bracket_left",
    "}": "bracket_right", "|": "backslash", "~": "grave_accent",
    "!": "1", "@": "2", "#": "3", "$": "4", "%": "5", "^": "6", "&": "7",
    "*": "8", "(": "9", ")": "0",
}


def qmp(*commands):
    s = socket.socket(socket.AF_UNIX)
    s.connect(QMP)
    f = s.makefile("rw")
    json.loads(f.readline())
    replies = []
    for cmd in ({"execute": "qmp_capabilities"},) + commands:
        f.write(json.dumps(cmd) + "\n")
        f.flush()
        while True:
            msg = json.loads(f.readline())
            if "return" in msg or "error" in msg:
                replies.append(msg)
                break
    s.close()
    return replies[1:]


def send_combo(names):
    keys = [{"type": "qcode", "data": n} for n in names]
    return qmp({"execute": "send-key", "arguments": {"keys": keys}})


# Turkish Q keyboard: qcode combos that produce these characters.
TR_Q = {
    "i": ["apostrophe"], "ı": ["i"], "-": ["equal"], ".": ["slash"],
    "@": ["alt_r", "q"], ",": ["backslash"], ":": ["shift", "slash"],
    "/": ["shift", "7"], "_": ["shift", "equal"], "'": ["shift", "2"],
    "=": ["shift", "0"], '"': ["grave_accent"],
}


def type_text(text, layout="us"):
    for ch in text:
        if layout == "tr" and ch in TR_Q:
            send_combo(TR_Q[ch])
            time.sleep(0.03)
            continue
        if ch.isalpha() and ch.isupper():
            send_combo(["shift", ch.lower()])
        elif ch.isalnum():
            send_combo([ch])
        elif ch in KEYMAP:
            send_combo([KEYMAP[ch]])
        elif ch in SHIFTED:
            send_combo(["shift", SHIFTED[ch]])
        else:
            raise SystemExit("no key for %r" % ch)
        time.sleep(0.03)


def screendump(name):
    """Save the screen as $PARDUS_VM_DIR/shots/NAME.png; QMP reply."""
    os.makedirs(os.path.join(VM, "shots"), exist_ok=True)
    reply = qmp({"execute": "screendump", "arguments": {
        "filename": "%s/shots/%s.png" % (QEMU_VM, name), "format": "png"}})
    if "error" in reply[0]:
        # QEMU < 7.1 has no "format" and writes PPM only.
        reply = qmp({"execute": "screendump", "arguments": {
            "filename": "%s/shots/%s.ppm" % (QEMU_VM, name)}})
        if "error" not in reply[0]:
            from PIL import Image
            ppm = os.path.join(VM, "shots", name + ".ppm")
            with Image.open(ppm) as im:
                im.save(os.path.join(VM, "shots", name + ".png"))
            os.remove(ppm)
    return reply


def shot(name):
    print(screendump(name))
    print(os.path.join(VM, "shots", name + ".png"))


def serial_read(sock, seconds):
    sock.settimeout(0.5)
    out = b""
    end = time.time() + seconds
    while time.time() < end:
        try:
            chunk = sock.recv(65536)
            if not chunk:
                break
            out += chunk
        except socket.timeout:
            pass
    return out


def run(cmd, seconds):
    s = socket.socket(socket.AF_UNIX)
    s.connect(SERIAL)
    serial_read(s, 0.5)  # drop pending output
    tag = "%d" % (time.time() * 1000)
    begin, end_marker = "__BEGIN_%s__" % tag, "__END_%s__" % tag
    # The quotes keep the markers out of the echoed command line.
    s.sendall(('echo __BEGIN_""%s__; %s; echo __END_""%s__\n'
               % (tag, cmd, tag)).encode())
    out = b""
    end = time.time() + seconds
    while time.time() < end and end_marker.encode() not in out:
        out += serial_read(s, 1)
    s.close()
    text = out.decode("utf-8", "replace").replace("\r", "")
    if begin in text:
        text = text.split(begin, 1)[1].lstrip("\n")
    if end_marker in text:
        text = text.split(end_marker, 1)[0]
    else:
        text += "\n[timeout after %ss]" % seconds
    print(text.rstrip("\n"))


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    op, args = argv[0], argv[1:]
    if op == "shot":
        shot(args[0])
    elif op == "keys":
        type_text(" ".join(args).encode().decode("unicode_escape"))
    elif op == "key":
        for combo in args:
            send_combo(combo.split("-"))
            time.sleep(0.1)
    elif op == "run":
        run(args[0], float(args[1]) if len(args) > 1 else 30)
    elif op == "serial":
        s = socket.socket(socket.AF_UNIX)
        s.connect(SERIAL)
        print(serial_read(s, float(args[0]) if args else 5)
              .decode("utf-8", "replace"))
    elif op == "quit":
        print(qmp({"execute": "quit"}))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
