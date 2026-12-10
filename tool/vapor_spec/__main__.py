# Copyright (c) 2026 XTE Industries LLC
# SPDX-License-Identifier: MIT

"""Entry point for `python3 -m vapor_spec` and `python3 tool/vapor_spec`."""

import os
import sys

if not __package__:
    # Run as a directory: put the package's parent on the path in place of the
    # package directory, so module names here never shadow the standard library.
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.path and os.path.abspath(sys.path[0] or ".") == here:
        sys.path.pop(0)
    sys.path.insert(0, os.path.dirname(here))

from vapor_spec.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
