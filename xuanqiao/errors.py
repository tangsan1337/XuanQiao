# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Exceptions and warnings raised by XuanQiao."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "BadRequestError",
    "BulkDeleteError",
    "ClientHTTPResponseError",
    "ComponentStateConflictError",
    "ForbiddenError",
    "GatewayConnectionError",
    "GatewayError",
    "GatewayServerClosedConnectionError",
    "GatewayTransportError",
    "HTTPError",
    "HTTPResponseError",
    "InternalServerError",
    "InvalidRequestLimitError",
    "MissingIntentError",
    "MissingIntentWarning",
    "NotFoundError",
    "RateLimitTooLongError",
    "SearchNotIndexedError",
    "ShardCloseCode",
    "TokenRevokedError",
    "UnauthorizedError",
    "UnrecognisedEntityError",
    "VoiceError",
    "XuanQiaoError",
    "XuanQiaoInterrupt",
    "XuanQiaoWarning",
)

import collections.abc
import copy
import enum
import http
import json
import typing

if typing.TYPE_CHECKING:
    from typing import Self

    from xuanqiao._typing_facade import data_binding
    from xuanqiao._typing_facade import intents_
    from xuanqiao._typing_facade import messages
    from xuanqiao._typing_facade import routes
    from xuanqiao._typing_facade import snowflakes


class _CopyableException:
    """Provide independent shallow and deep copies for exception subclasses."""

    args: tuple[object, ...]  # pyright: ignore[reportUninitializedInstanceVariable]

    def __copy__(self) -> Self:
        cls = type(self)
        clone = cls.__new__(cls)
        clone.args = self.args
        clone.__dict__.update(self.__dict__)
        return clone

    def __deepcopy__(self, memo: dict[int, object]) -> Self:
        cls = type(self)
        clone = cls.__new__(cls)
        memo[id(self)] = clone
        clone.args = copy.deepcopy(self.args, memo)
        clone.__dict__.update(copy.deepcopy(self.__dict__, memo))
        return clone


class XuanQiaoError(_CopyableException, RuntimeError):
    """Base class for all errors raised by the library."""


class XuanQiaoWarning(_CopyableException, RuntimeWarning):
    """Base class for all warnings emitted by the library."""


class XuanQiaoInterrupt(KeyboardInterrupt):
    """Raised internally when a termination signal is received."""

    def __init__(self, signum: int, signame: str) -> None:
        super().__init__(signum, signame)
        self.signum = signum
        """The signal number that was raised."""

        self.signame = signame
        """The human-readable signal name that was raised."""

    def __str__(self) -> str:
        return f"Signal {self.signum} ({self.signame}) received"


class ComponentStateConflictError(XuanQiaoError):
    """Raised when an operation is invalid for the component's current state."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason
        """Explanation of the conflict."""

    def __str__(self) -> str:
        return self.reason


class UnrecognisedEntityError(XuanQiaoError):
    """Raised when a payload describes an entity type the library does not know."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason
        """Explanation of what could not be recognised."""

    def __str__(self) -> str:
        return self.reason


class GatewayError(XuanQiaoError):
    """Base class for gateway-related errors."""

    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason
        """Explanation of the gateway failure."""

    def __str__(self) -> str:
        return self.reason


@typing.final
class ShardCloseCode(int, enum.Enum):
    """WebSocket close codes used by the Discord gateway and voice servers."""

    NORMAL_CLOSURE = 1_000
    GOING_AWAY = 1_001
    PROTOCOL_ERROR = 1_002
    TYPE_ERROR = 1_003
    ENCODING_ERROR = 1_007
    POLICY_VIOLATION = 1_008
    TOO_BIG = 1_009
    UNEXPECTED_CONDITION = 1_011
    UNKNOWN_ERROR = 4_000
    UNKNOWN_OPCODE = 4_001
    DECODE_ERROR = 4_002
    NOT_AUTHENTICATED = 4_003
    AUTHENTICATION_FAILED = 4_004
    ALREADY_AUTHENTICATED = 4_005
    INVALID_SEQ = 4_007
    RATE_LIMITED = 4_008
    SESSION_TIMEOUT = 4_009
    INVALID_SHARD = 4_010
    SHARDING_REQUIRED = 4_011
    INVALID_VERSION = 4_012
    INVALID_INTENT = 4_013
    DISALLOWED_INTENT = 4_014

    @property
    def is_standard(self) -> bool:
        """Whether this is a standard RFC 6455 close code."""
        return 1_000 <= self.value < 2_000

    def __str__(self) -> str:
        return self.name


class GatewayTransportError(GatewayError):
    """Raised when the gateway transport layer fails."""

    def __str__(self) -> str:
        return f"Gateway transport error: {self.reason}"


class GatewayConnectionError(GatewayError):
    """Raised when a gateway connection cannot be established."""

    def __str__(self) -> str:
        return f"Failed to connect to server: {self.reason!r}"


class GatewayServerClosedConnectionError(GatewayError):
    """Raised when the gateway server closes the connection."""

    def __init__(
        self,
        reason: str,
        code: ShardCloseCode | int | None = None,
        can_reconnect: bool = False,  # noqa: FBT001, FBT002
    ) -> None:
        super().__init__(reason)
        self.code = code
        """The close code sent by the server, when available."""

        self.can_reconnect = can_reconnect
        """Whether the client can recover by reconnecting."""

    def __str__(self) -> str:
        return f"Server closed connection with code {self.code} ({self.reason})"


class HTTPError(XuanQiaoError):
    """Base class for errors raised while performing an HTTP request."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message
        """The error message."""

    def __str__(self) -> str:
        return self.message


class HTTPResponseError(HTTPError):
    """Base class for errors caused by an unsuccessful HTTP response."""

    def __init__(
        self,
        url: str,
        status: http.HTTPStatus | int,
        headers: data_binding.Headers,
        raw_body: object,
        message: str = "",
        code: int = 0,
    ) -> None:
        super().__init__(message)
        self.url = url
        """The URL that produced this error."""

        self.status = status
        """The HTTP status code of the response."""

        self.headers = headers
        """The response headers."""

        self.raw_body = raw_body
        """The undecoded response body."""

        self.code = code
        """The Discord error code, or ``0`` when absent."""

    def __str__(self) -> str:
        status = self.status
        if isinstance(status, http.HTTPStatus):
            name = status.name.replace("_", " ").title()
            status_text = f"{name} {status.value}"
        else:
            status_text = f"Unknown Status {status}"

        code_text = f" ({self.code})" if self.code else ""

        if self.message:
            body = self.message
        elif isinstance(self.raw_body, (bytes, bytearray)):
            try:
                body = bytes(self.raw_body).decode("utf-8")
            except UnicodeDecodeError:
                body = str(self.raw_body)
        else:
            body = str(self.raw_body)

        suffix = "..." if len(body) > 200 else ""
        return f"{status_text}:{code_text} '{body[:200]}{suffix}' for {self.url}"


class ClientHTTPResponseError(HTTPResponseError):
    """Base class for 4xx HTTP response errors."""


def _dump_errors(obj: collections.abc.Mapping[str, object], obj_string: str = "") -> str:
    """Format Discord's field-error tree into readable lines."""
    chunks: list[str] = []

    for key, value in obj.items():
        if isinstance(value, collections.abc.Sequence) and not isinstance(value, (str, bytes, bytearray)):
            chunks.append((obj_string or "root") + ":")
            for item in typing.cast("collections.abc.Sequence[object]", value):
                entry = typing.cast("collections.abc.Mapping[str, object]", item)
                chunks.append(f"\n - {entry['message']}")
            chunks.append("\n\n")
        elif isinstance(value, collections.abc.Mapping):
            nested = f"{obj_string}.{key}" if obj_string else key
            chunks.append(_dump_errors(typing.cast("collections.abc.Mapping[str, object]", value), nested))

    return "".join(chunks)


class BadRequestError(ClientHTTPResponseError):
    """Raised when Discord rejects a request with HTTP 400."""

    def __init__(
        self,
        url: str,
        headers: data_binding.Headers,
        raw_body: object,
        message: str = "",
        code: int = 0,
        *,
        errors: typing.Mapping[str, data_binding.JSONObject] | None = None,
    ) -> None:
        super().__init__(url, http.HTTPStatus.BAD_REQUEST, headers, raw_body, message, code)
        self.errors = errors
        """Validation errors keyed by request field, when provided."""

        self._cached_str: str | None = None

    def __str__(self) -> str:
        if self._cached_str:
            return self._cached_str

        result = super().__str__()
        if self.errors:
            result += "\n\n"
            try:
                result += _dump_errors(self.errors).strip("\n")
            except KeyError:
                result += json.dumps(self.errors, indent=2)

        self._cached_str = result
        return result


class UnauthorizedError(ClientHTTPResponseError):
    """Raised when Discord rejects a request with HTTP 401."""

    def __init__(
        self, url: str, headers: data_binding.Headers, raw_body: object, message: str = "", code: int = 0
    ) -> None:
        super().__init__(url, http.HTTPStatus.UNAUTHORIZED, headers, raw_body, message, code)


class ForbiddenError(ClientHTTPResponseError):
    """Raised when Discord rejects a request with HTTP 403."""

    def __init__(
        self, url: str, headers: data_binding.Headers, raw_body: object, message: str = "", code: int = 0
    ) -> None:
        super().__init__(url, http.HTTPStatus.FORBIDDEN, headers, raw_body, message, code)


class NotFoundError(ClientHTTPResponseError):
    """Raised when Discord responds with HTTP 404."""

    def __init__(
        self, url: str, headers: data_binding.Headers, raw_body: object, message: str = "", code: int = 0
    ) -> None:
        super().__init__(url, http.HTTPStatus.NOT_FOUND, headers, raw_body, message, code)


class TokenRevokedError(HTTPError):
    """Raised after a REST token was rejected and locked by the client."""


class InvalidRequestLimitError(HTTPError):
    """Raised before the client reaches Discord's invalid-request ban threshold."""

    def __init__(self, message: str, count: int, limit: int, window: float, retry_after: float) -> None:
        super().__init__(message)
        self.count = count
        """Number of invalid requests recorded in the rolling window."""

        self.limit = limit
        """Configured maximum number of invalid requests allowed in the window."""

        self.window = window
        """Length of the rolling window in seconds."""

        self.retry_after = retry_after
        """Seconds until the oldest invalid request leaves the window."""


class RateLimitTooLongError(HTTPError):
    """Raised instead of waiting when a rate limit exceeds the configured maximum."""

    def __init__(
        self,
        *,
        route: routes.CompiledRoute,
        is_global: bool,
        retry_after: float,
        max_retry_after: float,
        reset_at: float,
        limit: int | None,
        period: float | None,
    ) -> None:
        self.route = route
        """The route that was rate limited."""

        self.is_global = is_global
        """Whether the limit applies globally."""

        self.retry_after = retry_after
        """Seconds the request would need to wait."""

        self.max_retry_after = max_retry_after
        """Maximum wait configured by the client."""

        self.reset_at = reset_at
        """UNIX timestamp at which the rate limit resets."""

        self.limit = limit
        """Maximum calls allowed per window, if known."""

        self.period = period
        """Length of the rate limit window in seconds, if known."""

        super().__init__(
            "The request has been rejected, as you would be waiting for more than "
            f"the max retry-after ({self.max_retry_after}) on route '{self.route}' "
            f"[is_global={self.is_global}]"
        )

    @property
    def remaining(self) -> typing.Literal[0]:
        """Remaining requests in the current window, always ``0``."""
        return 0


class InternalServerError(HTTPResponseError):
    """Base class for 5xx HTTP response errors."""


class MissingIntentWarning(XuanQiaoWarning):
    """Warning emitted when an event cannot fire because an intent is disabled."""


class BulkDeleteError(XuanQiaoError):
    """Raised when a bulk message deletion fails partway through."""

    def __init__(self, deleted_messages: snowflakes.SnowflakeishSequence[messages.PartialMessage]) -> None:
        super().__init__(deleted_messages)
        self.deleted_messages = deleted_messages
        """Messages that were deleted before the failure."""

    def __str__(self) -> str:
        return f"Error encountered when bulk deleting messages ({len(self.deleted_messages)} messages deleted)"


class SearchNotIndexedError(XuanQiaoError):
    """Raised when a guild search index is not ready yet."""

    def __init__(self, documents_indexed: int, retry_after: float) -> None:
        super().__init__(documents_indexed, retry_after)
        self.documents_indexed = documents_indexed
        """Number of documents indexed so far."""

        self.retry_after = retry_after
        """Seconds to wait before retrying."""

    def __str__(self) -> str:
        return (
            f"The search index is not yet available, retry after {self.retry_after}s "
            f"[documents_indexed={self.documents_indexed}]"
        )


class VoiceError(XuanQiaoError):
    """Base class for voice subsystem errors."""


class MissingIntentError(XuanQiaoError, ValueError):
    """Raised when an operation requires gateway intents that are not enabled."""

    def __init__(self, intents: intents_.Intents) -> None:
        super().__init__(intents)
        self.intents = intents
        """The intents that are missing."""

    def __str__(self) -> str:
        names = ", ".join(intent.name for intent in self.intents.split() if intent.name is not None)
        return f"You are missing the following intent(s): {names}"
