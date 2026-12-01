#!/usr/bin/python3
"""Build the course submission zip (#26) with one command.

Layout (Aşama 2, §3):

    <name>.zip
    ├── source_code/        tracked files of the given git revision
    ├── README.md
    ├── technical_report.pdf
    └── VIDEO_LINK.txt

Run from anywhere inside the repository:

    python3 scripts/teslim.py                 # final: all files required
    python3 scripts/teslim.py --draft         # allow missing report/video

source_code/ comes from "git archive", so only committed files go in:
.git, __pycache__, build output and editor files never do. Files
matching EXCLUDE are dropped as well, in case one was committed by
mistake. Timestamps come from the commit, so the same revision always
gives a byte-identical zip. Works on Linux and Windows (needs git and
Python 3 only).
"""

import argparse
import fnmatch
import io
import os
import subprocess
import sys
import tarfile
import time
import zipfile

DEFAULT_NAME = "OnyuklemeSagligi"

# Patterns matched against every path component and the full path.
EXCLUDE = (
    ".git", "__pycache__", "*.pyc", "*.pyo", "*.mo", "build",
    "dist", "*.egg-info", ".pytest_cache", "*.swp", "*~", "*.glade~",
    ".DS_Store", "Thumbs.db",
)


def git(*args, cwd=None):
    return subprocess.run(("git",) + args, cwd=cwd, check=True,
                          capture_output=True).stdout


def excluded(path):
    parts = path.split("/")
    return any(fnmatch.fnmatch(part, pattern)
               for part in parts for pattern in EXCLUDE)


def source_files(top, revision):
    """(path, mode, bytes) for every tracked file of revision."""
    data = git("archive", "--format=tar", revision, cwd=top)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for member in tar.getmembers():
            if member.isfile() and not excluded(member.name):
                yield (member.name, member.mode,
                       tar.extractfile(member).read())


def add(zf, name, data, date_time, mode=0o644):
    info = zipfile.ZipInfo(name, date_time=date_time)
    info.external_attr = (0o100000 | mode) << 16  # regular file + mode
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3  # Unix, so the mode is honoured on extract
    zf.writestr(info, data)


def build(top, revision, name, out_dir, extras, draft):
    """Write the zip; return its path and a list of warnings."""
    stamp = int(git("log", "-1", "--format=%ct", revision, cwd=top))
    date_time = time.gmtime(stamp)[:6]
    warnings = []

    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name + ".zip")
    with zipfile.ZipFile(path, "w") as zf:
        files = sorted(source_files(top, revision))
        for member, mode, data in files:
            add(zf, "source_code/" + member, data, date_time,
                0o755 if mode & 0o111 else 0o644)
        for target, source in extras:
            if source and os.path.isfile(source):
                with open(source, "rb") as f:
                    add(zf, target, f.read(), date_time)
            elif draft:
                warnings.append("{} eksik ({})".format(target, source))
            else:
                raise SystemExit(
                    "hata: {} bulunamadı: {} (taslak için --draft)".format(
                        target, source))
    return path, len(files), warnings


def main(argv):
    top = git("rev-parse", "--show-toplevel").decode().strip()
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--revision", default="HEAD",
                        help="git revision to package (default: HEAD)")
    parser.add_argument("--name", default=DEFAULT_NAME,
                        help="zip name without .zip (default: %(default)s)")
    parser.add_argument("--out", default=os.path.join(top, "dist"),
                        help="output directory (default: dist/)")
    parser.add_argument("--readme",
                        default=os.path.join(top, "docs", "README.md"),
                        help="file to ship as README.md")
    parser.add_argument("--report",
                        default=os.path.join(top, "technical_report.pdf"))
    parser.add_argument("--video", default=os.path.join(top, "VIDEO_LINK.txt"))
    parser.add_argument("--draft", action="store_true",
                        help="allow missing report and video link")
    args = parser.parse_args(argv)

    extras = [("README.md", args.readme),
              ("technical_report.pdf", args.report),
              ("VIDEO_LINK.txt", args.video)]
    path, count, warnings = build(top, args.revision, args.name, args.out,
                                  extras, args.draft)
    for warning in warnings:
        print("uyarı:", warning)
    print("{}: {} kaynak dosya, {:.1f} MB".format(
        path, count, os.path.getsize(path) / 1e6))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
