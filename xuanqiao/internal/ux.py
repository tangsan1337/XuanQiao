# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Logging, startup banner, terminal detection and version-check helpers."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "XuanQiaoVersion",
    "check_for_updates",
    "init_logging",
    "print_banner",
    "supports_color",
    "warn_if_not_optimized",
)

import importlib.resources
import logging
import logging.config
import os
import pathlib
import platform
import re
import string
import sys
import typing
import warnings

import colorlog.escape_codes
import colorlog.formatter
import typing_extensions

from xuanqiao import _about as about
from xuanqiao.internal import data_binding
from xuanqiao.internal import net

if typing.TYPE_CHECKING:
    import io

    from xuanqiao._typing_facade import config_impl

    _CmpTuple = tuple[int, int, int, int | float]

TRACE: typing.Final[int] = logging.DEBUG - 5
logging.addLevelName(TRACE, "TRACE_XUANQIAO")

_LOGGER: typing.Final[logging.Logger] = logging.getLogger("xuanqiao.ux")

_UNCONDITIONAL_ANSI_FLAGS: typing.Final[frozenset[str]] = frozenset(("PYCHARM_HOSTED", "WT_SESSION"))
_VERSION_REGEX: typing.Final[typing.Pattern[str]] = re.compile(r"^(\d+)\.(\d+)\.(\d+)(\.[a-z]+)?(\d+)?$", re.IGNORECASE)


def init_logging(  # noqa: PLR0912
    flavor: str | int | dict[str, object] | os.PathLike[str] | None, *, allow_color: bool, force_color: bool
) -> None:
    """Configure logging using a level, mapping config, config path or ``None``."""
    if flavor is None:
        return

    logging.logThreads = False
    logging.logProcesses = False
    logging.logMultiprocessing = False

    warnings.simplefilter("always", DeprecationWarning)
    logging.captureWarnings(True)

    if logging.root.handlers:
        return

    if isinstance(flavor, str):
        candidate = pathlib.Path(flavor)
        if candidate.expanduser().exists():
            flavor = candidate

    if isinstance(flavor, os.PathLike):
        try:
            logging.config.fileConfig(flavor)
        except Exception as exc:
            msg = "A problem occurred while trying to setup logging through file configuration"
            raise RuntimeError(msg) from exc
        return

    level: str | int | None
    if isinstance(flavor, dict):
        try:
            logging.config.dictConfig(flavor)
        except Exception as exc:
            msg = "A problem occurred while trying to setup logging through dict configuration"
            raise RuntimeError(msg) from exc

        if not flavor.get("incremental"):
            return
        level = None
    else:
        level = flavor

    try:
        if supports_color(allow_color=allow_color, force_color=force_color):
            logging.basicConfig(level=level, stream=sys.stdout)
            handler = logging.root.handlers[0]
            handler.setFormatter(
                colorlog.formatter.ColoredFormatter(
                    fmt=(
                        "%(log_color)s%(bold)s%(levelname)-1.1s%(thin)s "
                        "%(asctime)23.23s "
                        "%(bold)s%(name)s: "
                        "%(thin)s%(message)s%(reset)s"
                    ),
                    force_color=True,
                )
            )
        else:
            logging.basicConfig(
                level=level, stream=sys.stdout, format="%(levelname)-1.1s %(asctime)23.23s %(name)s: %(message)s"
            )
    except Exception as exc:
        msg = "A problem occurred while trying to setup default logging configuration"
        raise RuntimeError(msg) from exc


def _read_banner(package: str) -> str:
    resource = importlib.resources.files(package).joinpath("banner.txt")
    with resource.open("r", encoding="utf-8") as file:
        return file.read()


def print_banner(
    package: str | None, *, allow_color: bool, force_color: bool, extra_args: dict[str, str] | None = None
) -> None:
    """Print the package's ASCII startup banner to standard output."""
    if package is None:
        return

    raw_banner = _read_banner(package)
    system_bits = (platform.machine(), platform.system(), platform.release())
    filtered_system_bits = (bit.strip() for bit in system_bits if bit.strip())

    substitutions: dict[str, object] = {
        "xuanqiao_version": about.__version__,
        "xuanqiao_git_sha1": about.__git_sha1__[:8],
        "xuanqiao_copyright": about.__copyright__,
        "xuanqiao_license": about.__license__,
        "xuanqiao_install_location": str(pathlib.Path(about.__file__).resolve().parent),
        "xuanqiao_documentation_url": about.__docs__,
        "xuanqiao_telegram": about.__telegram__,
        "xuanqiao_source_url": about.__url__,
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "system_description": " ".join(filtered_system_bits),
    }

    if extra_args:
        for key in extra_args:
            if key in substitutions:
                msg = f"Cannot overwrite $-substitution `{key}`. Please use a different key."
                raise ValueError(msg)
        substitutions.update(extra_args)

    if supports_color(allow_color=allow_color, force_color=force_color):
        substitutions.update(colorlog.escape_codes.escape_codes)
    else:
        for code in colorlog.escape_codes.escape_codes:
            substitutions[code] = ""

    banner_text = string.Template(raw_banner).safe_substitute(substitutions)
    if not banner_text.endswith("\n"):
        banner_text += "\n"

    stdout = typing.cast("io.TextIOWrapper", sys.stdout)
    stdout.buffer.write(banner_text.encode("utf-8"))
    stdout.flush()


def warn_if_not_optimized(*, suppress: bool) -> None:
    """Log a warning when running with optimization disabled."""
    if __debug__ and not suppress:
        _LOGGER.warning(
            "You are running on optimization level 0 (no optimizations), which may slow down your application. "
            "For production, consider using at least level 1 optimization by passing `-O` to the python "
            "interpreter call"
        )


def supports_color(*, allow_color: bool, force_color: bool) -> bool:  # noqa: PLR0911
    """Return whether colored terminal output should be enabled."""
    if not allow_color:
        return False

    is_a_tty = hasattr(sys.stdout, "isatty") and sys.stdout.isatty()
    clicolor = os.environ.get("CLICOLOR")

    if os.environ.get("CLICOLOR_FORCE", "0") != "0" or force_color:
        return True
    if clicolor is not None and clicolor != "0" and is_a_tty:
        return True
    if clicolor == "0":
        return False
    if os.environ.get("COLORTERM", "").casefold() in ("truecolor", "24bit"):
        return True

    platform_name = sys.platform
    if platform_name == "Pocket PC":
        return False

    if platform_name == "win32":
        color_support = os.environ.get("TERM_PROGRAM") in {"mintty", "Terminus"}
        color_support |= "ANSICON" in os.environ
        color_support &= is_a_tty
    else:
        color_support = is_a_tty

    return color_support or bool(os.environ.keys() & _UNCONDITIONAL_ANSI_FLAGS)


class XuanQiaoVersion:
    """Strict semantic version with optional development prerelease suffix."""

    __slots__: typing.Sequence[str] = ("_cmp", "prerelease", "version")

    version: tuple[int, int, int]
    prerelease: tuple[str, int] | None

    def __init__(self, vstring: str) -> None:
        match = _VERSION_REGEX.match(vstring)
        if not match:
            msg = f"Invalid version: '{vstring}'"
            raise ValueError(msg)

        major, minor, patch = match.group(1), match.group(2), match.group(3)
        prerelease = match.group(4)
        prerelease_num = match.group(5)

        self.version = (int(major), int(minor), int(patch))
        if prerelease:
            parsed_num = int(prerelease_num) if prerelease_num else 0
            self.prerelease = (prerelease, parsed_num)
            cmp_num: int | float = parsed_num
        else:
            self.prerelease = None
            cmp_num = float("inf")

        self._cmp = (*self.version, cmp_num)

    @typing_extensions.override
    def __str__(self) -> str:
        value = ".".join(map(str, self.version))
        if self.prerelease:
            value += "".join(map(str, self.prerelease))
        return value

    @typing_extensions.override
    def __hash__(self) -> int:
        return hash(self.version)

    @typing_extensions.override
    def __repr__(self) -> str:
        return f"XuanQiaoVersion('{self!s}')"

    @typing_extensions.override
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, XuanQiaoVersion):
            return NotImplemented
        return self._cmp == other._cmp

    @typing_extensions.override
    def __ne__(self, other: object) -> bool:
        if not isinstance(other, XuanQiaoVersion):
            return NotImplemented
        return self._cmp != other._cmp

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, XuanQiaoVersion):
            return NotImplemented
        return self._cmp < other._cmp

    def __le__(self, other: object) -> bool:
        if not isinstance(other, XuanQiaoVersion):
            return NotImplemented
        return self._cmp <= other._cmp

    def __gt__(self, other: object) -> bool:
        if not isinstance(other, XuanQiaoVersion):
            return NotImplemented
        return self._cmp > other._cmp

    def __ge__(self, other: object) -> bool:
        if not isinstance(other, XuanQiaoVersion):
            return NotImplemented
        return self._cmp >= other._cmp


async def check_for_updates(http_settings: config_impl.HTTPSettings, proxy_settings: config_impl.ProxySettings) -> None:
    """Check PyPI for a newer release and log it when found."""
    if about.__git_sha1__.casefold() == "head":
        return

    try:
        async with (
            net.create_client_session(
                connector=net.create_tcp_connector(dns_cache=False, http_settings=http_settings),
                connector_owner=True,
                http_settings=http_settings,
                raise_for_status=True,
                trust_env=proxy_settings.trust_env,
            ) as session,
            session.get(
                "https://pypi.org/pypi/xuanqiao/json",
                allow_redirects=http_settings.max_redirects is not None,
                max_redirects=http_settings.max_redirects if http_settings.max_redirects is not None else 10,
                proxy=proxy_settings.url,
                proxy_headers=proxy_settings.all_headers,
            ) as response,
        ):
            payload = data_binding.default_json_loads(await response.read())
            if not isinstance(payload, dict):
                msg = "Unexpected PyPI response payload"
                raise TypeError(msg)  # noqa: TRY301

        current = XuanQiaoVersion(about.__version__)
        is_dev = current.prerelease is not None
        newest: XuanQiaoVersion | None = None

        releases = typing.cast("dict[str, object]", payload).get("releases")
        if not isinstance(releases, dict):
            msg = "Missing release listing in PyPI response"
            raise TypeError(msg)  # noqa: TRY301

        release_map = typing.cast("dict[object, object]", releases)
        for release_string, artifacts in release_map.items():
            if not isinstance(release_string, str) or not isinstance(artifacts, list):
                continue
            artifact_list = typing.cast("list[object]", artifacts)
            if all(
                isinstance(artifact, dict) and bool(typing.cast("dict[str, object]", artifact).get("yanked"))
                for artifact in artifact_list
            ):
                continue

            candidate = XuanQiaoVersion(release_string)
            if (candidate.prerelease is not None and not is_dev) or candidate <= current:
                continue
            if newest is not None and newest > candidate:
                continue
            newest = candidate

        if newest is not None:
            _LOGGER.info("A newer version of xuanqiao is available, consider upgrading to %s", newest)
    except Exception as exc:
        _LOGGER.warning("Failed to fetch xuanqiao version details", exc_info=exc)
