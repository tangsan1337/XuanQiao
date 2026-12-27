# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: __main__."""

from __future__ import annotations

import platform
import sys
from pathlib import Path

import xuanqiao
from xuanqiao import command

if sys.platform == "win32":
    import colorama

    colorama.init()
TEAL = "\x1b[38;5;79m"
WHITE = "\x1b[37m"
uname = platform.uname()
system_details = f"{uname.system} {uname.machine} ({uname.node}) - {uname.release}"
python_details = f"{platform.python_implementation()} {platform.python_version()} ({platform.python_compiler()})"
framework_path = Path(command.__file__).resolve().parent
package_path = Path(xuanqiao.__file__).resolve().parent
sys.stderr.write(
    f"{TEAL}XuanQiao Command Framework\n{WHITE}--------------------------------\n"
    f"{TEAL}Command version: {WHITE}{command.__version__}\n"
    f"{TEAL}Install path: {WHITE}{framework_path}\n"
    f"{TEAL}XuanQiao version: {WHITE}{xuanqiao.__version__}\n"
    f"{TEAL}Install path: {WHITE}{package_path}\n"
    f"{TEAL}Maintainer: {WHITE}{xuanqiao.__maintainer__} - {xuanqiao.__url__}\n"
    f"{TEAL}Python: {WHITE}{python_details}\n"
    f"{TEAL}System: {WHITE}{system_details}\n\n"
)
