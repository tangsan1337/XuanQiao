# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Gateway feature capability flags."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("GatewayCapabilities",)

import typing

from xuanqiao.intents import _FlagMethods


@typing.final
class GatewayCapabilities(_FlagMethods):
    """Bitfield of optional gateway behaviour opt-ins."""

    NONE = 0
    CHANNEL_OBFUSCATION = 1 << 15
    """Opt into receiving obfuscated metadata for inaccessible guild channels."""

    def __str__(self) -> str:
        return self.name or str(self.value)
