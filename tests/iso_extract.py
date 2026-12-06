#!/usr/bin/python3
"""Copy files out of a remote ISO image without downloading all of it.

Used for #7 and #19: the Pardus ISO is about 3 GB, but checking its EFI
files and live kernel needs a few megabytes. The image is read with
HTTP range requests; pycdlib (pip install pycdlib) parses ISO 9660.

    python3 tests/iso_extract.py URL OUTDIR /EFI/boot/grubx64.efi ...

Each file is written to OUTDIR with "/" replaced by "__".
"""

import io
import os
import sys
import urllib.request

import pycdlib


class RangeFile(io.RawIOBase):
    """Read-only, seekable file object backed by HTTP range requests."""

    def __init__(self, url):
        super().__init__()
        request = urllib.request.Request(url, method="HEAD")
        with urllib.request.urlopen(request) as response:
            self.url = response.url  # follow the mirror redirect once
            self.size = int(response.headers["Content-Length"])
        self.pos = 0

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, offset, whence=io.SEEK_SET):
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self.pos,
                io.SEEK_END: self.size}[whence]
        self.pos = base + offset
        return self.pos

    def readinto(self, buffer):
        count = min(len(buffer), self.size - self.pos)
        if count <= 0:
            return 0
        byte_range = "bytes={}-{}".format(self.pos, self.pos + count - 1)
        request = urllib.request.Request(self.url,
                                         headers={"Range": byte_range})
        with urllib.request.urlopen(request) as response:
            data = response.read()
        buffer[:len(data)] = data
        self.pos += len(data)
        return len(data)


def main(argv):
    if len(argv) < 3:
        print(__doc__, file=sys.stderr)
        return 2
    url, outdir, paths = argv[0], argv[1], argv[2:]
    image = pycdlib.PyCdlib()
    image.open_fp(io.BufferedReader(RangeFile(url), buffer_size=1 << 20))
    failures = 0
    for path in paths:
        target = os.path.join(outdir, path.strip("/").replace("/", "__"))
        if image.has_rock_ridge():
            where = {"rr_path": path}
        else:
            where = {"iso_path": path}
        try:
            image.get_file_from_iso(target, **where)
            print("ok", path)
        except pycdlib.pycdlibexception.PyCdlibException as error:
            print("failed", path, error)
            failures += 1
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
