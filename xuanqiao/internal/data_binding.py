# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""HTTP payload, form, query and JSON builder utilities."""

# mypy: disable-error-code="explicit-any"

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "Headers",
    "JSONArray",
    "JSONObject",
    "JSONObjectBuilder",
    "JSONPayload",
    "JSONish",
    "Query",
    "StringMapBuilder",
    "URLEncodedFormBuilder",
    "default_json_dumps",
    "default_json_loads",
    "expect_bytes",
    "expect_json_array",
    "expect_json_object",
    "expect_str",
)

import datetime
import typing

import aiohttp
import multidict

from xuanqiao import errors
from xuanqiao import snowflakes
from xuanqiao import undefined

if typing.TYPE_CHECKING:
    import concurrent.futures
    import contextlib

    from xuanqiao._typing_facade import files

    T_co = typing.TypeVar("T_co", covariant=True)
    T = typing.TypeVar("T")
    _T = typing.TypeVar("_T")

    class _OrjsonModule(typing.Protocol):
        OPT_NON_STR_KEYS: int

        def dumps(self, obj: JSONArray | JSONObject, *, option: int = ...) -> bytes: ...
        def loads(self, data: str | bytes, /) -> object: ...


Headers = typing.Mapping[str, str]
Query = dict[str, str] | multidict.MultiDict[str]

JSONObject = typing.Mapping[str, typing.Any]
JSONArray = typing.Sequence[typing.Any]
JSONish = str | int | float | bool | None | JSONArray | JSONObject

Stringish = str | int | bool | datetime.datetime | undefined.UndefinedType | None | snowflakes.Unique

JSONEncoder = typing.Callable[[JSONArray | JSONObject], bytes]
JSONDecoder = typing.Callable[[str | bytes], JSONArray | JSONObject]

_StringMapBuilderArg = typing.Mapping[str, str] | multidict.MultiMapping[str] | typing.Iterable[tuple[str, str]]

_APPLICATION_OCTET_STREAM: typing.Final[str] = "application/octet-stream"
_JSON_CONTENT_TYPE: typing.Final[str] = "application/json"
_UTF_8: typing.Final[str] = "utf-8"

try:
    import orjson  # pyright: ignore[reportMissingImports]

    _orjson = typing.cast("_OrjsonModule", orjson)

    def default_json_dumps(obj: JSONArray | JSONObject) -> bytes:
        """Serialize a JSON value using orjson."""
        return _orjson.dumps(obj, option=_orjson.OPT_NON_STR_KEYS)

    def _orjson_loads(data: str | bytes) -> JSONArray | JSONObject:
        return typing.cast("JSONArray | JSONObject", _orjson.loads(data))

    default_json_loads = _orjson_loads
except ModuleNotFoundError:
    import json

    _json_separators = (",", ":")

    def default_json_dumps(obj: JSONArray | JSONObject) -> bytes:
        """Serialize a JSON value using compact stdlib json."""
        return json.dumps(obj, separators=_json_separators).encode(_UTF_8)

    def _json_loads(data: str | bytes) -> JSONArray | JSONObject:
        return typing.cast("JSONArray | JSONObject", json.loads(data))

    default_json_loads = _json_loads


def expect_json_object(value: object) -> dict[str, typing.Any]:
    """Validate that a decoded REST response is a JSON object."""
    if not isinstance(value, dict):
        msg = f"Expected a JSON object response, got {type(value).__name__}"
        raise errors.HTTPError(msg)
    return typing.cast("dict[str, typing.Any]", value)


def expect_json_array(value: object) -> list[typing.Any]:
    """Validate that a decoded REST response is a JSON array."""
    if not isinstance(value, list):
        msg = f"Expected a JSON array response, got {type(value).__name__}"
        raise errors.HTTPError(msg)
    return typing.cast("list[typing.Any]", typing.cast("object", value))


def expect_bytes(value: object) -> bytes:
    """Validate that a raw REST response is bytes."""
    if not isinstance(value, bytes):
        msg = f"Expected a bytes response, got {type(value).__name__}"
        raise errors.HTTPError(msg)
    return value


def expect_str(value: object) -> str:
    """Validate that a decoded REST response field is a string."""
    if not isinstance(value, str):
        msg = f"Expected a string response field, got {type(value).__name__}"
        raise errors.HTTPError(msg)
    return value


@typing.final
class JSONPayload(aiohttp.BytesPayload):  # pyright: ignore[reportUninitializedInstanceVariable]
    """An aiohttp payload carrying JSON-encoded bytes."""

    def __init__(self, value: JSONArray | JSONObject, dumps: JSONEncoder = default_json_dumps) -> None:
        super().__init__(dumps(value), content_type=_JSON_CONTENT_TYPE, encoding=_UTF_8)


@typing.final
class URLEncodedFormBuilder:
    """Builder for multipart aiohttp form data including uploadable resources."""

    __slots__: typing.Sequence[str] = ("_fields", "_resources")

    def __init__(self) -> None:
        self._fields: list[tuple[str, str | aiohttp.BytesPayload, str | None]] = []
        self._resources: list[tuple[str, files.Resource[files.AsyncReader]]] = []

    def add_field(self, name: str, data: str | bytes, *, content_type: str | None = None) -> None:
        """Add an ordinary text or bytes form field."""
        field_data: str | aiohttp.BytesPayload = aiohttp.BytesPayload(data) if isinstance(data, bytes) else data
        self._fields.append((name, field_data, content_type))

    def add_resource(self, name: str, resource: files.Resource[files.AsyncReader]) -> None:
        """Add an uploadable resource field."""
        self._resources.append((name, resource))

    async def build(
        self, stack: contextlib.AsyncExitStack, executor: concurrent.futures.Executor | None = None
    ) -> aiohttp.FormData:
        """Construct an aiohttp form and enter each resource stream on ``stack``."""
        form = aiohttp.FormData()
        for name, field_data, content_type in self._fields:
            form.add_field(name, field_data, content_type=content_type)

        for name, resource in self._resources:
            stream = await stack.enter_async_context(resource.stream(executor=executor))
            mimetype = stream.mimetype or _APPLICATION_OCTET_STREAM
            form.add_field(name, stream, filename=stream.filename, content_type=mimetype)

        return form


@typing.final
class StringMapBuilder(multidict.MultiDict[str]):  # pyright: ignore[reportUninitializedInstanceVariable]
    """Multi-value string map for headers and query parameters."""

    __slots__: typing.Sequence[str] = ()

    def __init__(  # pyright: ignore[reportInconsistentConstructor]
        self, arg: _StringMapBuilderArg = (), **kwargs: str
    ) -> None:
        super().__init__(arg, **kwargs)

    @typing.overload
    def put(self, key: str, value: Stringish, /) -> None: ...

    @typing.overload
    def put(
        self, key: str, value: undefined.UndefinedOr[T], /, *, conversion: typing.Callable[[T], Stringish]
    ) -> None: ...

    def put(self, key: str, value: object, /, *, conversion: typing.Callable[..., Stringish] | None = None) -> None:
        """Add a key/value pair, skipping :data:`UNDEFINED` values."""
        if isinstance(value, undefined.UndefinedType):
            return

        if conversion is not None:
            converted: Stringish = conversion(value)
        else:
            converted = typing.cast("Stringish", value)

        if converted is True:
            rendered = "true"
        elif converted is False:
            rendered = "false"
        elif converted is None:
            rendered = "null"
        elif isinstance(converted, snowflakes.Unique):
            rendered = str(converted.id)
        elif isinstance(converted, datetime.datetime):
            rendered = str(snowflakes.Snowflake.from_datetime(converted))
        else:
            rendered = str(converted)

        self.add(key, rendered)

    @typing.overload
    def put_array(self, key: str, values: undefined.UndefinedOr[typing.Iterable[Stringish]], /) -> None: ...

    @typing.overload
    def put_array(
        self,
        key: str,
        values: undefined.UndefinedOr[typing.Iterable[T]],
        /,
        *,
        conversion: typing.Callable[[T], Stringish],
    ) -> None: ...

    def put_array(
        self,
        key: str,
        values: undefined.UndefinedOr[typing.Iterable[_T]],
        /,
        *,
        conversion: typing.Callable[[_T], Stringish] | None = None,
    ) -> None:
        """Add each value in an iterable under the same key."""
        if isinstance(values, undefined.UndefinedType):
            return

        if conversion is not None:
            for value in values:
                self.put(key, value, conversion=conversion)
        else:
            for value in values:
                self.put(key, typing.cast("Stringish", value))


@typing.final
class JSONObjectBuilder(dict[str, JSONish]):  # pyright: ignore[reportUninitializedInstanceVariable]
    """Dictionary builder omitting undefined values and applying conversions."""

    __slots__: typing.Sequence[str] = ()

    def __init__(self) -> None:
        super().__init__()

    @typing.overload
    def put(self, key: str, value: JSONish | undefined.UndefinedType | None, /) -> None: ...

    @typing.overload
    def put(
        self, key: str, value: T | undefined.UndefinedType | None, /, *, conversion: typing.Callable[[T], JSONish]
    ) -> None: ...

    def put(self, key: str, value: object, /, *, conversion: typing.Callable[..., JSONish] | None = None) -> None:
        """Store a JSON-compatible value unless it is undefined."""
        if isinstance(value, undefined.UndefinedType):
            return

        if value is None:
            self[key] = None
        elif conversion is not None:
            self[key] = conversion(value)
        else:
            self[key] = typing.cast("JSONish", value)

    @typing.overload
    def put_array(self, key: str, values: typing.Iterable[JSONish] | undefined.UndefinedType | None, /) -> None: ...

    @typing.overload
    def put_array(
        self,
        key: str,
        values: typing.Iterable[T] | undefined.UndefinedType | None,
        /,
        *,
        conversion: typing.Callable[[T], JSONish],
    ) -> None: ...

    def put_array(
        self,
        key: str,
        values: typing.Iterable[T] | undefined.UndefinedType | None,
        /,
        *,
        conversion: typing.Callable[[T], JSONish] | None = None,
    ) -> None:
        """Store a JSON array unless the value is undefined."""
        if isinstance(values, undefined.UndefinedType):
            return

        if values is None:
            self[key] = None
        elif conversion is not None:
            self[key] = [conversion(value) for value in values]
        else:
            self[key] = typing.cast("JSONish", list(values))

    def put_snowflake(
        self, key: str, value: undefined.UndefinedNoneOr[snowflakes.SnowflakeishOr[snowflakes.Unique]], /
    ) -> None:
        """Store a snowflake as a decimal string, or ``None``."""
        if isinstance(value, undefined.UndefinedType):
            return
        self[key] = None if value is None else str(int(value))

    def put_snowflake_array(
        self,
        key: str,
        values: undefined.UndefinedNoneOr[typing.Iterable[snowflakes.SnowflakeishOr[snowflakes.Unique]]],
        /,
    ) -> None:
        """Store a sequence of snowflakes as decimal strings, or ``None``."""
        if isinstance(values, undefined.UndefinedType):
            return
        self[key] = None if values is None else [str(int(value)) for value in values]


def cast_variants_array(cast: typing.Callable[[T_co], T], raw_values: typing.Iterable[T_co], /) -> list[T]:
    """Cast values while ignoring variants rejected as unrecognised entities."""
    results: list[T] = []
    for value in raw_values:
        try:
            results.append(cast(value))
        except errors.UnrecognisedEntityError:
            pass
    return results
