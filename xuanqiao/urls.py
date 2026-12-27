# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Discord API base URLs shared by the REST, gateway and CDN clients."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("BASE_URL", "CDN_URL", "MEDIA_PROXY_URL", "OAUTH2_API_URL", "REST_API_URL", "VERSION")

import typing

VERSION: typing.Final[int] = 10
"""Discord REST and gateway API version."""

BASE_URL: typing.Final[str] = "https://discord.com"
"""Discord web origin."""

REST_API_URL: typing.Final[str] = f"{BASE_URL}/api/v{VERSION}"
"""Base URL for the versioned REST API."""

OAUTH2_API_URL: typing.Final[str] = f"{REST_API_URL}/oauth2"
"""Base URL for OAuth2 token and authorization endpoints."""

CDN_URL: typing.Final[str] = "https://cdn.discordapp.com"
"""Discord CDN origin."""

MEDIA_PROXY_URL: typing.Final[str] = "https://media.discordapp.net"
"""Discord media proxy origin used for resized or transformed assets."""
