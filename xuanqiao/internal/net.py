# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Shared aiohttp session and error-response helpers."""

from __future__ import annotations

__all__: typing.Sequence[str] = ("create_client_session", "generate_error_response")

import collections.abc
import http
import typing

import aiohttp

from xuanqiao import errors
from xuanqiao.internal import data_binding

if typing.TYPE_CHECKING:
    from xuanqiao._typing_facade import config_impl


async def generate_error_response(  # noqa: PLR0911, PLR0912
    response: aiohttp.ClientResponse,
) -> errors.HTTPError:
    """Map an unsuccessful aiohttp response to the matching XuanQiao error."""
    real_url = str(response.real_url)
    raw_body = await response.read()
    headers = response.headers

    message: str | None = None
    code: int | None = None
    raw_errors: data_binding.JSONObject | None = None
    parsed_json = False

    try:
        parsed = data_binding.default_json_loads(raw_body)
    except (ValueError, TypeError):
        parsed_json = False
    else:
        if isinstance(parsed, collections.abc.Mapping):
            mapping = parsed
            message = typing.cast("str", mapping.get("message", ""))
            code = typing.cast("int", mapping.get("code", 0))
            errors_value = mapping.get("errors")
            if isinstance(errors_value, collections.abc.Mapping):
                raw_errors = typing.cast("data_binding.JSONObject", errors_value)
            parsed_json = True

    if response.status == http.HTTPStatus.BAD_REQUEST:
        if parsed_json:
            assert message is not None
            assert code is not None
            return errors.BadRequestError(real_url, headers, raw_body, message, code, errors=raw_errors)
        return errors.BadRequestError(real_url, headers, raw_body, errors=None)

    if response.status in {http.HTTPStatus.UNAUTHORIZED, http.HTTPStatus.FORBIDDEN, http.HTTPStatus.NOT_FOUND}:
        if parsed_json:
            assert message is not None
            assert code is not None
            if response.status == http.HTTPStatus.UNAUTHORIZED:
                return errors.UnauthorizedError(real_url, headers, raw_body, message, code)
            if response.status == http.HTTPStatus.FORBIDDEN:
                return errors.ForbiddenError(real_url, headers, raw_body, message, code)
            return errors.NotFoundError(real_url, headers, raw_body, message, code)

        if response.status == http.HTTPStatus.UNAUTHORIZED:
            return errors.UnauthorizedError(real_url, headers, raw_body)
        if response.status == http.HTTPStatus.FORBIDDEN:
            return errors.ForbiddenError(real_url, headers, raw_body)
        return errors.NotFoundError(real_url, headers, raw_body)

    try:
        status: http.HTTPStatus | int = http.HTTPStatus(response.status)
    except ValueError:
        status = response.status

    if 400 <= status < 500:
        return errors.ClientHTTPResponseError(real_url, status, headers, raw_body)
    if 500 <= status < 600:
        return errors.InternalServerError(real_url, status, headers, raw_body)
    return errors.HTTPResponseError(real_url, status, headers, raw_body)


def create_tcp_connector(
    http_settings: config_impl.HTTPSettings, *, dns_cache: bool | int = True
) -> aiohttp.TCPConnector:
    """Create an aiohttp TCP connector from HTTP settings."""
    return aiohttp.TCPConnector(
        enable_cleanup_closed=http_settings.enable_cleanup_closed,
        force_close=http_settings.force_close_transports,
        limit=http_settings.connection_limit,
        ssl=http_settings.ssl,
        ttl_dns_cache=dns_cache if not isinstance(dns_cache, bool) else 10,
        use_dns_cache=dns_cache is not False,
    )


def create_client_session(
    connector: aiohttp.BaseConnector,
    http_settings: config_impl.HTTPSettings,
    *,
    connector_owner: bool,
    raise_for_status: bool,
    trust_env: bool,
) -> aiohttp.ClientSession:
    """Create an aiohttp session configured with XuanQiao timeouts."""
    return aiohttp.ClientSession(
        connector=connector,
        connector_owner=connector_owner,
        raise_for_status=raise_for_status,
        timeout=aiohttp.ClientTimeout(
            connect=http_settings.timeouts.acquire_and_connect,
            sock_connect=http_settings.timeouts.request_socket_connect,
            sock_read=http_settings.timeouts.request_socket_read,
            total=http_settings.timeouts.total,
        ),
        trust_env=trust_env,
        version=aiohttp.HttpVersion11,
    )
