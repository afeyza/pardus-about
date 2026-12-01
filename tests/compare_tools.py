#!/usr/bin/python3
"""Compare the boot health module with independent tools (#14).

Not a unit test: it needs sbverify (sbsigntool), pesign and mokutil,
which the module itself deliberately does not use. Run it on Pardus
or in a Pardus container, from the repository root:

    python3 tests/compare_tools.py files FILE...   # pe.py vs sbverify/pesign
    python3 tests/compare_tools.py efivars [ROOT]  # efivars.py vs mokutil

Each mode prints one Markdown table row per input and a last line
"mismatches: N". The exit code is 1 if any row disagrees. A file that
pe.py rejects as malformed while another tool still reads it is marked
"pe.py daha katı" and is not counted as a mismatch. Nothing is written
to disk.
"""

import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from util.boothealth import collect, efivars, pe  # noqa: E402

try:
    import lief
except ImportError:
    lief = None


def run(command):
    """(exit code, stdout + stderr) of command; (None, reason) if absent."""
    try:
        done = subprocess.run(command, capture_output=True, text=True,
                              timeout=60)
    except FileNotFoundError:
        return None, "not installed"
    return done.returncode, done.stdout + done.stderr


def sbverify_signatures(path):
    """Number of signatures sbverify lists, or None if it failed."""
    code, out = run(["sbverify", "--list", path])
    if "No signature table present" in out:
        return 0
    if code != 0:
        return None
    return len(re.findall(r"^signature \d+$", out, re.MULTILINE))


def pesign_hash(path):
    """Authenticode SHA-256 according to pesign, or None if it failed."""
    code, out = run(["pesign", "--hash", "--in", path])
    match = re.match(r"([0-9a-f]{64})\s", out)
    return match.group(1) if code == 0 and match else None


def lief_hash(path):
    if lief is None:
        return None
    binary = lief.PE.parse(path)
    if binary is None:
        return None
    return binary.authentihash(lief.PE.ALGORITHMS.SHA_256).hex()


def short(value):
    if value is None:
        return "–"
    return value[:12] if isinstance(value, str) else str(value)


def compare_file(path):
    """One table row and whether all tools agree on path."""
    result = pe.inspect_file(path)
    info = result["pe"] or {}
    ours_count = info.get("signature_count")
    ours_hash = info.get("authenticode_sha256")
    sb_count = sbverify_signatures(path)
    ps_hash = pesign_hash(path)
    lf_hash = lief_hash(path)

    if result["status"] != pe.STATUS_OK:
        # The module refused the file. If another tool still produced an
        # answer, the module is stricter: it reports "cannot tell"
        # instead of a possibly wrong result. That is not a mismatch.
        agree = True
        accepted = (sb_count is not None or ps_hash is not None
                    or lf_hash is not None)
        verdict = "pe.py daha katı" if accepted else "evet"
    else:
        agree = (ours_count == sb_count and ours_hash == ps_hash
                 and lf_hash in (None, ours_hash))
        verdict = "evet" if agree else "**HAYIR**"

    sbat = info.get("sbat")
    sbat_text = ", ".join("{} {}".format(e["component"], e["generation"])
                          for e in sbat) if sbat else "–"
    row = "| `{}` | {} | {} | {} | {} | {} | {} | {} | {} |".format(
        os.path.basename(path), result["status"], short(ours_count),
        short(sb_count), short(ours_hash), short(ps_hash), short(lf_hash),
        sbat_text, verdict)
    return row, agree


def compare_files(paths):
    print("| Dosya | pe.py durum | pe.py imza | sbverify imza "
          "| pe.py özet | pesign özet | LIEF özet | SBAT | Uyumlu |")
    print("|---|---|---|---|---|---|---|---|---|")
    mismatches = 0
    for path in paths:
        row, agree = compare_file(path)
        print(row)
        mismatches += not agree
    return mismatches


def mokutil_state():
    """What mokutil says about the running system.

    On firmware without Secure Boot support mokutil refuses to list
    keys or SBAT revocations; those values are then None ("not
    reported"), not empty.
    """
    _, sb = run(["mokutil", "--sb-state"])
    _, enrolled = run(["mokutil", "--list-enrolled"])
    _, sbat = run(["mokutil", "--list-sbat-revocations"])
    if "SbatLevelRT is empty" in sbat:
        sbat = ""
    supported = "doesn't support Secure Boot" not in sb
    sbat_lines = [line for line in sbat.splitlines()
                  if line and not line.startswith("sbat,")]
    return {
        "secure_boot": "SecureBoot enabled" in sb,
        "setup_mode": "Setup Mode" in sb,
        "validation_disabled": "validation disabled" in sb.lower(),
        "x509_count": (len(re.findall(r"^\[key \d+\]", enrolled,
                                      re.MULTILINE))
                       or enrolled.count("SHA1 Fingerprint"))
        if supported else None,
        "sbat_components": {
            line.split(",")[0]: int(line.split(",")[1])
            for line in sbat_lines if line.count(",") >= 1
        } if supported else None,
    }


def compare_efivars(root):
    """Compare what the module concludes (collect.py) with mokutil."""
    variables = efivars.read_all(root)
    firmware = collect.collect_firmware(root, variables)
    shim = collect.collect_shim(variables)
    theirs = mokutil_state()
    rows = [
        ("Secure Boot açık", firmware["secure_boot"],
         theirs["secure_boot"]),
        ("Setup Mode", firmware["setup_mode"], theirs["setup_mode"]),
        ("shim doğrulaması kapalı", shim["validation_disabled"] is True,
         theirs["validation_disabled"]),
        ("MokListRT X.509 sayısı", variables["MokListRT"]["x509_count"],
         theirs["x509_count"]),
        ("SbatLevelRT bileşenleri", shim["sbat_level"],
         theirs["sbat_components"]),
    ]
    print("| Değer | modül | mokutil | Uyumlu |")
    print("|---|---|---|---|")
    mismatches = 0
    for name, mine, other in rows:
        if other is None:
            verdict = "mokutil bildirmiyor"
        elif mine is None and other in (0, {}):
            # The variable does not exist (shim did not boot the system):
            # the module says "unknown", mokutil prints an empty list.
            verdict = "değişken yok"
        elif mine == other:
            verdict = "evet"
        else:
            verdict = "**HAYIR**"
            mismatches += 1
        print("| {} | `{}` | `{}` | {} |".format(
            name, mine, "–" if other is None else other, verdict))
    return mismatches


def main(argv):
    if len(argv) >= 2 and argv[0] == "files":
        mismatches = compare_files(argv[1:])
    elif argv and argv[0] == "efivars" and len(argv) <= 2:
        mismatches = compare_efivars(argv[1] if len(argv) == 2 else "/")
    else:
        print(__doc__, file=sys.stderr)
        return 2
    print("\nmismatches: {}".format(mismatches))
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
