# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Write dist/vapor-spec.pyz, a single-file zipapp of the tool.

The archive is reproducible: entries are sorted, every timestamp is
1980-01-01 00:00:00, permissions are fixed, and entries are stored without
compression so the bytes do not depend on the zlib version.

Usage: python3 tool/package.py [--output PATH]
"""

import argparse
import hashlib
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.join(HERE, "vapor_spec")
SHEBANG = b"#!/usr/bin/env python3\n"
EPOCH = (1980, 1, 1, 0, 0, 0)
MAIN = b"import sys\nfrom vapor_spec.cli import main\nsys.exit(main())\n"


def entries():
    yield "__main__.py", MAIN
    for name in sorted(os.listdir(PACKAGE)):
        if name.endswith(".py"):
            with open(os.path.join(PACKAGE, name), "rb") as f:
                yield "vapor_spec/" + name, f.read()


def build(output):
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    tmp = output + ".tmp"
    with open(tmp, "wb") as raw:
        raw.write(SHEBANG)
        with zipfile.ZipFile(raw, "w", compression=zipfile.ZIP_STORED) as zf:
            for name, data in sorted(entries()):
                info = zipfile.ZipInfo(name, date_time=EPOCH)
                info.compress_type = zipfile.ZIP_STORED
                info.external_attr = (0o100644 << 16)
                info.create_system = 3
                zf.writestr(info, data)
    os.chmod(tmp, 0o755)
    os.replace(tmp, output)
    with open(output, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main(argv=None):
    p = argparse.ArgumentParser(description="Write the vapor-spec zipapp.")
    p.add_argument("--output", default=os.path.join(os.path.dirname(HERE), "dist", "vapor-spec.pyz"))
    args = p.parse_args(argv)
    digest = build(args.output)
    sys.stdout.write("wrote %s (sha256 %s)\n" % (os.path.relpath(args.output), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
