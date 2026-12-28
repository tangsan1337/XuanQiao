# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Concrete configuration models for HTTP, proxy and cache settings."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "BasicAuthHeader",
    "CacheComponents",
    "CacheSettings",
    "HTTPSettings",
    "HTTPTimeoutSettings",
    "ProxySettings",
)

import base64
import ssl as ssl_
import typing

import attrs
import typing_extensions

from xuanqiao.api import config
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import data_binding

_BASICAUTH_TOKEN_PREFIX: typing.Final[str] = "Basic"  # noqa: S105
_PROXY_AUTHENTICATION_HEADER: typing.Final[str] = "Proxy-Authentication"


def _ssl_factory(value: bool | ssl_.SSLContext) -> ssl_.SSLContext:  # noqa: FBT001
    if not isinstance(value, bool):
        return value
    context = ssl_.create_default_context()
    context.check_hostname = value
    context.verify_mode = ssl_.CERT_REQUIRED if value else ssl_.CERT_NONE
    return context


@attrs_extensions.with_copy
@attrs.define(kw_only=True, repr=True, weakref_slot=False)
class BasicAuthHeader:
    """HTTP Basic authentication header value."""

    username: str = attrs.field(validator=attrs.validators.instance_of(str))
    password: str = attrs.field(repr=False, validator=attrs.validators.instance_of(str))
    charset: str = attrs.field(default="utf-8", validator=attrs.validators.instance_of(str))

    @property
    def header(self) -> str:
        """Encoded ``Authorization`` header value."""
        raw_token = f"{self.username}:{self.password}".encode(self.charset)
        token_part = base64.b64encode(raw_token).decode(self.charset)
        return f"{_BASICAUTH_TOKEN_PREFIX} {token_part}"

    @typing_extensions.override
    def __str__(self) -> str:
        return self.header


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ProxySettings(config.ProxySettings):
    """Concrete HTTP proxy configuration."""

    auth: str | None = attrs.field(default=None)
    headers: data_binding.Headers | None = attrs.field(default=None)
    url: str | None = attrs.field(default=None)
    trust_env: bool = attrs.field(default=False, validator=attrs.validators.instance_of(bool))

    @property
    def all_headers(self) -> data_binding.Headers | None:
        """Proxy headers including ``Proxy-Authentication`` when configured."""
        if self.headers is None:
            if self.auth is None:
                return None
            return {_PROXY_AUTHENTICATION_HEADER: self.auth}
        if self.auth is None:
            return self.headers
        return {**self.headers, _PROXY_AUTHENTICATION_HEADER: self.auth}


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class HTTPTimeoutSettings:
    """Timeout values in seconds for aiohttp requests."""

    acquire_and_connect: float | None = attrs.field(default=None)
    request_socket_connect: float | None = attrs.field(default=None)
    request_socket_read: float | None = attrs.field(default=None)
    total: float | None = attrs.field(default=30.0)

    @acquire_and_connect.validator  # pyright: ignore[reportAttributeAccessIssue]
    @request_socket_connect.validator  # pyright: ignore[reportAttributeAccessIssue]
    @request_socket_read.validator  # pyright: ignore[reportAttributeAccessIssue]
    @total.validator  # pyright: ignore[reportAttributeAccessIssue]
    def _validate_timeout(self, attribute: attrs.Attribute[float | None], value: object) -> None:
        if value is not None and (not isinstance(value, (float, int)) or value <= 0):
            msg = f"HTTPTimeoutSettings.{attribute.name} must be None, or a POSITIVE float/int"
            raise ValueError(msg)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class HTTPSettings(config.HTTPSettings):
    """Concrete HTTP client configuration."""

    enable_cleanup_closed: bool = attrs.field(default=False, validator=attrs.validators.instance_of(bool))
    force_close_transports: bool = attrs.field(default=False, validator=attrs.validators.instance_of(bool))
    max_redirects: int | None = attrs.field(default=10)
    connection_limit: int = attrs.field(default=16)

    @max_redirects.validator  # pyright: ignore[reportAttributeAccessIssue]
    def _validate_max_redirects(self, _: attrs.Attribute[int | None], value: object) -> None:
        if value is not None and (not isinstance(value, int) or value <= 0):
            msg = "http_settings.max_redirects must be None or a POSITIVE integer"
            raise ValueError(msg)

    ssl: ssl_.SSLContext = attrs.field(
        factory=lambda: _ssl_factory(True),
        converter=_ssl_factory,
        validator=attrs.validators.instance_of(ssl_.SSLContext),
    )
    timeouts: HTTPTimeoutSettings = attrs.field(
        factory=HTTPTimeoutSettings, validator=attrs.validators.instance_of(HTTPTimeoutSettings)
    )


CacheComponents = config.CacheComponents


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class CacheSettings(config.CacheSettings):
    """Concrete cache configuration."""

    components: config.CacheComponents = attrs.field(
        converter=config.CacheComponents, default=config.CacheComponents.ALL
    )
    max_messages: int = attrs.field(default=300)
    max_dm_channel_ids: int = attrs.field(default=50)
    only_my_member: bool = attrs.field(default=False)
