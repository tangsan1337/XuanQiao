# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Core configuration protocols for XuanQiao clients."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("CacheComponents", "CacheSettings", "HTTPSettings", "ProxySettings")

import abc
import typing

from xuanqiao.intents import _FlagMethods

if typing.TYPE_CHECKING:
    import ssl as ssl_


class CacheComponents(_FlagMethods):
    """Flags selecting which entity categories are cached."""

    NONE = 0
    GUILDS = 1 << 0
    GUILD_CHANNELS = 1 << 1
    MEMBERS = 1 << 2
    ROLES = 1 << 3
    INVITES = 1 << 4
    EMOJIS = 1 << 5
    PRESENCES = 1 << 6
    VOICE_STATES = 1 << 7
    MESSAGES = 1 << 8
    ME = 1 << 9
    DM_CHANNEL_IDS = 1 << 10
    GUILD_STICKERS = 1 << 11
    GUILD_THREADS = 1 << 12
    ALL = (
        GUILDS
        | GUILD_CHANNELS
        | MEMBERS
        | ROLES
        | INVITES
        | EMOJIS
        | PRESENCES
        | VOICE_STATES
        | MESSAGES
        | ME
        | DM_CHANNEL_IDS
        | GUILD_STICKERS
        | GUILD_THREADS
    )

    def __str__(self) -> str:
        return self.name or str(self.value)


class ProxySettings(abc.ABC):
    """HTTP proxy configuration."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def url(self) -> str | None:
        """Explicit proxy URL, or ``None`` when unused."""

    @property
    @abc.abstractmethod
    def trust_env(self) -> bool:
        """Whether to read proxy settings from environment variables and netrc."""


class HTTPSettings(abc.ABC):
    """HTTP client connection configuration."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def max_redirects(self) -> int | None:
        """Maximum redirects to follow, or ``None`` to disallow redirects."""

    @property
    @abc.abstractmethod
    def ssl(self) -> ssl_.SSLContext:
        """SSL context used for outbound connections."""


class CacheSettings(abc.ABC):
    """Cache configuration."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def components(self) -> CacheComponents:
        """Enabled cache components."""

    @property
    @abc.abstractmethod
    def only_my_member(self) -> bool:
        """Whether member caching should keep only the bot's own member."""
