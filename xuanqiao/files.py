# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""File, byte-buffer and web-resource abstractions for uploads and downloads."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "URL",
    "AsyncReader",
    "AsyncReaderContextManager",
    "Bytes",
    "File",
    "IteratorReader",
    "LazyByteIteratorish",
    "Pathish",
    "Rawish",
    "Resource",
    "Resourceish",
    "WebReader",
    "WebResource",
    "ensure_path",
    "ensure_resource",
    "unwrap_bytes",
)

import abc
import asyncio
import base64
import collections.abc
import concurrent.futures
import io
import mimetypes
import os
import pathlib
import shutil
import typing
import urllib.parse

import aiohttp

from xuanqiao.internal import net
from xuanqiao.internal import time

if typing.TYPE_CHECKING:
    import types

_MAGIC: typing.Final[int] = 50 * 1024
SPOILER_TAG: typing.Final[str] = "SPOILER_"
_DEFAULT_MIMETYPE: typing.Final[str] = "text/plain;charset=UTF-8"

ReaderT = typing.TypeVar("ReaderT", bound="AsyncReader")
ReaderT_co = typing.TypeVar("ReaderT_co", bound="AsyncReader", covariant=True)

Pathish = os.PathLike[str] | str
"""A filesystem path or an object convertible to one."""

RAWISH_TYPES: typing.Final[tuple[type[object], ...]] = (bytes, bytearray, memoryview, io.BytesIO, io.StringIO)

Rawish = bytes | bytearray | memoryview | io.BytesIO | io.StringIO
"""An in-memory byte buffer accepted by :class:`Bytes`."""

LazyByteIteratorish = (
    typing.AsyncIterator[bytes]
    | typing.AsyncIterator[str]
    | typing.AsyncIterable[bytes]
    | typing.AsyncIterable[str]
    | typing.Iterator[bytes]
    | typing.Iterator[str]
    | typing.Iterable[bytes]
    | typing.Iterable[str]
    | asyncio.StreamReader
    | aiohttp.StreamReader
)
"""Any synchronous or asynchronous source of byte/string chunks."""


def ensure_path(pathish: Pathish) -> pathlib.Path:
    """Convert a path-like object to :class:`pathlib.Path`."""
    return pathlib.Path(pathish)


def unwrap_bytes(data: Rawish) -> bytes:
    """Normalise a raw in-memory buffer to immutable :class:`bytes`."""
    if isinstance(data, bytes):
        return data
    if isinstance(data, bytearray):
        return bytes(data)
    if isinstance(data, memoryview):
        return data.tobytes()
    if isinstance(data, io.StringIO):
        return data.read().encode("utf-8")
    return data.read()


def guess_mimetype_from_filename(name: str, /) -> str | None:
    """Guess a MIME type from a filename extension."""
    mimetype, _ = mimetypes.guess_type(name)
    return mimetype


def guess_mimetype_from_data(data: bytes, /) -> str | None:
    """Detect common image MIME types from their magic bytes."""
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data[6:].startswith((b"Exif", b"JFIF")):
        return "image/jpeg"
    if data.startswith((b"GIF87a", b"GIF89a")):
        return "image/gif"
    if data.startswith(b"RIFF") and data[8:].startswith(b"WEBP"):
        return "image/webp"
    return None


def guess_file_extension(mimetype: str) -> str | None:
    """Guess a filename extension, including the leading dot, from a MIME type."""
    return mimetypes.guess_extension(mimetype)


def generate_filename_from_details(
    *, mimetype: str | None = None, extension: str | None = None, data: bytes | None = None
) -> str:
    """Generate a collision-resistant filename using available metadata."""
    if mimetype is None and data is not None:
        mimetype = guess_mimetype_from_data(data)

    if extension is None and mimetype is not None:
        extension = guess_file_extension(mimetype)

    suffix = ""
    if extension:
        suffix = extension if extension.startswith(".") else f".{extension}"

    return f"{time.uuid()}{suffix}"


def to_data_uri(data: bytes, mimetype: str | None) -> str:
    """Encode bytes as a ``data:`` URI with base64 payload.

    Raises
    ------
    TypeError
        If ``mimetype`` is ``None`` and cannot be detected from ``data``.
    """
    if mimetype is None:
        mimetype = guess_mimetype_from_data(data)
        if mimetype is None:
            msg = "Cannot infer mimetype from input data, specify it manually."
            raise TypeError(msg)

    encoded = base64.b64encode(data).decode("ascii")
    return f"data:{mimetype};base64,{encoded}"


class AsyncReader(typing.AsyncIterable[bytes], abc.ABC):
    """Base asynchronous byte-stream reader."""

    __slots__: typing.Sequence[str] = ("filename", "mimetype")

    def __init__(self, filename: str, mimetype: str | None) -> None:
        self.filename = filename
        """The filename associated with the stream."""

        self.mimetype = mimetype
        """The MIME type, or ``None`` when unknown."""

    async def data_uri(self) -> str:
        """Read the whole stream and return it as a base64 data URI."""
        return to_data_uri(await self.read(), self.mimetype)

    async def read(self) -> bytes:
        """Consume the whole stream and return its bytes."""
        buffer = bytearray()
        async for chunk in self:
            buffer.extend(chunk)
        return bytes(buffer)


class AsyncReaderContextManager(abc.ABC, typing.Generic[ReaderT_co]):
    """Async context manager producing an :class:`AsyncReader` on entry."""

    __slots__: typing.Sequence[str] = ()

    @abc.abstractmethod
    async def __aenter__(self) -> ReaderT_co: ...

    @abc.abstractmethod
    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, exc_tb: types.TracebackType | None
    ) -> None: ...

    if not typing.TYPE_CHECKING:

        def __enter__(self) -> typing.NoReturn:
            cls = type(self)
            msg = f"{cls.__module__}.{cls.__qualname__} is async-only, did you mean 'async with'?"
            raise TypeError(msg) from None

        def __exit__(
            self, exc_type: type[BaseException] | None, exc: BaseException | None, exc_tb: types.TracebackType | None
        ) -> None:
            return None


@typing.final
class _NoOpAsyncReaderContextManagerImpl(AsyncReaderContextManager[ReaderT]):
    """Context manager wrapping an already-open reader without extra setup."""

    __slots__: typing.Sequence[str] = ("impl",)

    def __init__(self, impl: ReaderT) -> None:
        self.impl = impl

    async def __aenter__(self) -> ReaderT:
        return self.impl

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, exc_tb: types.TracebackType | None
    ) -> None:
        return None


def _to_write_path(path: Pathish, default_filename: str, *, force: bool) -> pathlib.Path:
    target = ensure_path(path)
    if target.is_dir():
        target = target.joinpath(default_filename)

    if not force and target.exists():
        msg = f"file {target!r} already exists; use [force=True][] to overwrite"
        raise FileExistsError(msg)

    return target.expanduser()


def _open_write_path(
    path: Pathish,
    default_filename: str,
    force: bool,  # noqa: FBT001
) -> typing.BinaryIO:
    target = _to_write_path(path, default_filename, force=force)
    return target.open("wb")


def _copy_to_path(
    current_path: pathlib.Path,
    copy_to_path: Pathish,
    default_filename: str,
    force: bool,  # noqa: FBT001
) -> None:
    target = _to_write_path(copy_to_path, default_filename, force=force)
    shutil.copy2(current_path, target)


def _write_bytes(
    path: Pathish,
    default_filename: str,
    data: bytearray | bytes | memoryview,
    force: bool,  # noqa: FBT001
) -> None:
    target = _to_write_path(path, default_filename, force=force)
    target.write_bytes(data)


class Resource(abc.ABC, typing.Generic[ReaderT_co]):
    """Base for uploadable or downloadable resources."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def url(self) -> str:
        """The URL or ``attachment://`` reference of the resource."""

    @property
    @abc.abstractmethod
    def filename(self) -> str:
        """The filename exposed to Discord."""

    @property
    def extension(self) -> str | None:
        """The filename extension without a leading dot, when present."""
        _, _, extension = self.filename.rpartition(".")
        return extension if extension != self.filename else None

    async def read(self, *, executor: concurrent.futures.Executor | None = None) -> bytes:
        """Stream the resource and return all bytes in memory."""
        async with self.stream(executor=executor) as reader:
            return await reader.read()

    async def save(
        self, path: Pathish, *, executor: concurrent.futures.Executor | None = None, force: bool = False
    ) -> None:
        """Write the resource to disk in chunks.

        Raises
        ------
        FileExistsError
            If the destination exists and ``force`` is ``False``.
        """
        loop = asyncio.get_running_loop()
        target = await loop.run_in_executor(executor, _open_write_path, path, self.filename, force)

        try:
            async with self.stream(executor=executor) as reader:
                async for chunk in reader:
                    await loop.run_in_executor(executor, target.write, chunk)
        finally:
            await loop.run_in_executor(executor, target.close)

    @abc.abstractmethod
    def stream(
        self, *, executor: concurrent.futures.Executor | None = None, head_only: bool = False
    ) -> AsyncReaderContextManager[ReaderT_co]:
        """Open an async context manager that yields the resource stream."""

    def __str__(self) -> str:
        return self.url

    def __repr__(self) -> str:
        return f"{type(self).__name__}(url={self.url!r}, filename={self.filename!r})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Resource):
            return self.url == other.url
        return False

    def __hash__(self) -> int:
        return hash((self.__class__, self.url))


def ensure_resource(resource: Resourceish, /) -> Resource[AsyncReader]:
    """Convert any resource-like value into a :class:`Resource`.

    Integers, paths and attachment strings become :class:`File` objects, HTTP
    URLs become :class:`URL`, data URIs become :class:`Bytes`, and in-memory
    buffers become :class:`Bytes` with a generated filename.
    """
    if isinstance(resource, Resource):
        return resource

    if isinstance(resource, (bytes, bytearray, memoryview, io.BytesIO, io.StringIO)):
        data = unwrap_bytes(resource)
        filename = generate_filename_from_details(data=data)
        return Bytes(data, filename)

    text = str(resource)

    if text.startswith(("https://", "http://")):
        return URL(text)

    if text.startswith("data:"):
        try:
            return Bytes.from_data_uri(text)
        except ValueError:
            pass

    path = pathlib.Path(text)
    return File(path, path.name)


Resourceish = Resource[AsyncReader] | Pathish | Rawish
"""Any value accepted by :func:`ensure_resource`."""


class WebReader(AsyncReader):
    """Reader backed by an :class:`aiohttp.StreamReader`."""

    __slots__: typing.Sequence[str] = ("charset", "head_only", "reason", "size", "status", "stream", "url")

    def __init__(
        self,
        filename: str,
        mimetype: str | None,
        stream: aiohttp.StreamReader,
        url: str,
        status: int,
        reason: str,
        charset: str | None,
        size: int | None,
        head_only: bool,  # noqa: FBT001
    ) -> None:
        super().__init__(filename, mimetype)
        self.stream = stream
        """The underlying aiohttp stream."""

        self.url = url
        """The final URL being read."""

        self.status = status
        """The HTTP response status."""

        self.reason = reason
        """The HTTP status reason phrase."""

        self.charset = charset
        """The response character set, if provided."""

        self.size = size
        """The content length, if provided."""

        self.head_only = head_only
        """Whether only headers were requested."""

    async def read(self) -> bytes:
        return b"" if self.head_only else await self.stream.read()

    async def __aiter__(self) -> typing.AsyncGenerator[bytes, None]:
        if self.head_only:
            yield b""
            return

        while not self.stream.at_eof():
            chunk, _ = await self.stream.readchunk()
            yield chunk


@typing.final
class _WebReaderAsyncReaderContextManagerImpl(AsyncReaderContextManager[WebReader]):
    """Open an aiohttp request and expose its body as a :class:`WebReader`."""

    __slots__: typing.Sequence[str] = ("_client_response_ctx", "_client_session", "_head_only", "_web_resource")

    def __init__(self, web_resource: WebResource, *, head_only: bool) -> None:
        self._web_resource = web_resource
        self._head_only = head_only
        self._client_session: aiohttp.ClientSession | None = None
        self._client_response_ctx: typing.AsyncContextManager[aiohttp.ClientResponse] | None = None

    async def __aenter__(self) -> WebReader:
        method = "HEAD" if self._head_only else "GET"
        session = aiohttp.ClientSession()
        context: typing.AsyncContextManager[aiohttp.ClientResponse] | None = None

        try:
            context = session.request(method, self._web_resource.url, raise_for_status=False)
            response = await context.__aenter__()

            if not 200 <= response.status < 400:
                raise await net.generate_error_response(response)  # noqa: TRY301 - keep the traceback here

            self._client_session = session
            self._client_response_ctx = context

            mimetype: str | None = None
            if response.content_disposition is not None:
                mimetype = response.content_disposition.type
            if mimetype is None:
                mimetype = response.content_type

            return WebReader(
                filename=self._web_resource.filename,
                mimetype=mimetype,
                stream=response.content,
                url=str(response.real_url),
                status=response.status,
                reason=str(response.reason),
                charset=response.charset,
                size=response.content_length,
                head_only=self._head_only,
            )
        except Exception as exc:
            if context is not None:
                await context.__aexit__(type(exc), exc, exc.__traceback__)
            await session.close()
            raise

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, exc_tb: types.TracebackType | None
    ) -> None:
        if self._client_response_ctx is not None:
            await self._client_response_ctx.__aexit__(exc_type, exc, exc_tb)
        if self._client_session is not None:
            await self._client_session.close()


class WebResource(Resource[WebReader], abc.ABC):
    """Base for resources hosted at a URL."""

    __slots__: typing.Sequence[str] = ()

    def stream(
        self, *, executor: concurrent.futures.Executor | None = None, head_only: bool = False
    ) -> AsyncReaderContextManager[WebReader]:
        del executor
        return _WebReaderAsyncReaderContextManagerImpl(self, head_only=head_only)


@typing.final
class URL(WebResource):
    """A remote HTTP(S) resource."""

    __slots__: typing.Sequence[str] = ("_filename", "_url")

    def __init__(self, url: str, filename: str | None = None) -> None:
        self._url = url
        self._filename = filename

    @property
    def url(self) -> str:
        return self._url

    @property
    def filename(self) -> str:
        if self._filename:
            return self._filename
        parsed = urllib.parse.urlparse(self._url)
        return pathlib.PurePosixPath(parsed.path).name


class ThreadedFileReader(AsyncReader):
    """Reader that pulls chunks from a local file in a thread executor."""

    __slots__: typing.Sequence[str] = ("_executor", "_pointer")

    def __init__(
        self,
        filename: str,
        mimetype: str | None,
        executor: concurrent.futures.ThreadPoolExecutor | None,
        pointer: typing.BinaryIO,
    ) -> None:
        super().__init__(filename, mimetype)
        self._executor = executor
        self._pointer = pointer

    async def __aiter__(self) -> typing.AsyncGenerator[bytes, None]:
        loop = asyncio.get_running_loop()
        while True:
            chunk = await loop.run_in_executor(self._executor, self._pointer.read, _MAGIC)
            yield chunk
            if len(chunk) < _MAGIC:
                break


def _open_read_path(path: pathlib.Path) -> typing.BinaryIO:
    return path.expanduser().open("rb")


@typing.final
class _ThreadedFileReaderContextManagerImpl(AsyncReaderContextManager[ThreadedFileReader]):
    """Open a local file in an executor and expose a :class:`ThreadedFileReader`."""

    __slots__: typing.Sequence[str] = ("executor", "file", "filename", "path")

    def __init__(
        self, executor: concurrent.futures.ThreadPoolExecutor | None, filename: str, path: pathlib.Path
    ) -> None:
        self.executor = executor
        self.file: typing.BinaryIO | None = None
        self.filename = filename
        self.path = path

    async def __aenter__(self) -> ThreadedFileReader:
        if self.file is not None:
            msg = "File is already open"
            raise RuntimeError(msg)

        loop = asyncio.get_running_loop()
        file = await loop.run_in_executor(self.executor, _open_read_path, self.path)
        self.file = file
        return ThreadedFileReader(self.filename, None, self.executor, file)

    async def __aexit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, exc_tb: types.TracebackType | None
    ) -> None:
        if self.file is None:
            msg = "File isn't open"
            raise RuntimeError(msg)

        loop = asyncio.get_running_loop()
        await loop.run_in_executor(self.executor, self.file.close)
        self.file = None


class File(Resource[ThreadedFileReader]):
    """A local filesystem resource uploaded as ``attachment://``."""

    __slots__: typing.Sequence[str] = ("_filename", "is_spoiler", "path")

    path: pathlib.Path
    is_spoiler: bool
    _filename: str | None

    def __init__(self, path: Pathish, /, filename: str | None = None, *, spoiler: bool = False) -> None:
        self.path = ensure_path(path)
        self.is_spoiler = spoiler
        self._filename = filename

    @property
    def url(self) -> str:
        return f"attachment://{self.filename}"

    @property
    def filename(self) -> str:
        name = self._filename or self.path.name
        return SPOILER_TAG + name if self.is_spoiler else name

    def stream(
        self, *, executor: concurrent.futures.Executor | None = None, head_only: bool = False
    ) -> AsyncReaderContextManager[ThreadedFileReader]:
        del head_only
        if executor is None or isinstance(executor, concurrent.futures.ThreadPoolExecutor):
            return _ThreadedFileReaderContextManagerImpl(executor, self.filename, self.path)

        msg = "The executor must be a ThreadPoolExecutor or None"
        raise TypeError(msg)

    async def save(
        self, path: Pathish, *, executor: concurrent.futures.Executor | None = None, force: bool = False
    ) -> None:
        loop = asyncio.get_running_loop()
        await loop.run_in_executor(executor, _copy_to_path, self.path, path, self.filename, force)


class IteratorReader(AsyncReader):
    """Reader that chunks an in-memory byte buffer or a byte/string iterable."""

    __slots__: typing.Sequence[str] = ("data",)

    def __init__(self, filename: str, mimetype: str | None, data: bytes | LazyByteIteratorish) -> None:
        super().__init__(filename, mimetype)
        self.data = data

    async def __aiter__(self) -> typing.AsyncGenerator[bytes, None]:
        buffer = bytearray()
        iterator = self._iterate_chunks()

        try:
            while True:
                while len(buffer) < _MAGIC:
                    buffer.extend(await iterator.__anext__())
                yield bytes(buffer)
                buffer.clear()
        except StopAsyncIteration:
            pass

        if buffer:
            yield bytes(buffer)

    async def _iterate_chunks(self) -> typing.AsyncGenerator[bytes, None]:
        data = self.data

        if isinstance(data, bytes):
            for offset in range(0, len(data), _MAGIC):
                yield data[offset : offset + _MAGIC]
            return

        if isinstance(data, str):
            encoded = data.encode("utf-8")
            for offset in range(0, len(encoded), _MAGIC):
                yield encoded[offset : offset + _MAGIC]
            return

        if isinstance(data, collections.abc.AsyncIterable):
            async for chunk in typing.cast("collections.abc.AsyncIterable[object]", data):
                yield self._assert_bytes(chunk)
            return

        for chunk in typing.cast("collections.abc.Iterable[object]", data):
            yield self._assert_bytes(chunk)

    @staticmethod
    def _assert_bytes(data: object) -> bytes:
        if isinstance(data, str):
            return data.encode("utf-8")
        if not isinstance(data, bytes):
            msg = f"Expected bytes but received {type(data).__name__}"
            raise TypeError(msg)
        return data


def _decode_data_uri(data_uri: str) -> tuple[str | None, bytes]:
    header, separator, payload = data_uri[5:].partition(",")
    if not separator:
        msg = "Invalid data URI passed"
        raise ValueError(msg)

    is_base64 = header.endswith(";base64")
    metadata = header[: -len(";base64")] if is_base64 else header
    mimetype = metadata.split(";", 1)[0] or None

    if is_base64:
        decoded = base64.b64decode(urllib.parse.unquote_to_bytes(payload))
    else:
        decoded = urllib.parse.unquote_to_bytes(payload)
    return mimetype, decoded


class Bytes(Resource[IteratorReader]):
    """An in-memory or iterator-backed resource uploaded as ``attachment://``."""

    __slots__: typing.Sequence[str] = ("_filename", "data", "is_spoiler", "mimetype")

    data: bytes | LazyByteIteratorish
    mimetype: str
    is_spoiler: bool

    def __init__(
        self,
        data: Rawish | LazyByteIteratorish | str,
        filename: str,
        /,
        mimetype: str | None = None,
        *,
        spoiler: bool = False,
    ) -> None:
        if isinstance(data, (bytes, bytearray, memoryview, io.BytesIO, io.StringIO)):
            normalised: bytes | LazyByteIteratorish = unwrap_bytes(typing.cast("Rawish", data))
        elif isinstance(data, str):
            normalised = data.encode("utf-8")
        else:
            normalised = data

        self.data = normalised

        if mimetype is None:
            mimetype = guess_mimetype_from_filename(filename) or _DEFAULT_MIMETYPE

        self._filename = filename
        self.mimetype = mimetype
        self.is_spoiler = spoiler

    @property
    def url(self) -> str:
        return f"attachment://{self.filename}"

    @property
    def filename(self) -> str:
        return SPOILER_TAG + self._filename if self.is_spoiler else self._filename

    def stream(
        self, *, executor: concurrent.futures.Executor | None = None, head_only: bool = False
    ) -> AsyncReaderContextManager[IteratorReader]:
        del executor, head_only
        return _NoOpAsyncReaderContextManagerImpl(IteratorReader(self.filename, self.mimetype, self.data))

    async def save(
        self, path: Pathish, *, executor: concurrent.futures.Executor | None = None, force: bool = False
    ) -> None:
        if not isinstance(self.data, (bytes, bytearray, memoryview)):
            await super().save(path, executor=executor, force=force)
            return

        loop = asyncio.get_running_loop()
        await loop.run_in_executor(
            executor, _write_bytes, path, self.filename, typing.cast("bytes | bytearray | memoryview", self.data), force
        )

    @staticmethod
    def from_data_uri(data_uri: str, filename: str | None = None) -> Bytes:
        """Decode a ``data:`` URI into a :class:`Bytes` resource."""
        if not data_uri.startswith("data:"):
            msg = "Invalid data URI passed"
            raise ValueError(msg)

        try:
            mimetype, decoded = _decode_data_uri(data_uri)
        except Exception as exc:
            msg = "Failed to decode data URI"
            raise ValueError(msg) from exc

        if filename is None:
            filename = generate_filename_from_details(mimetype=mimetype, data=decoded)

        return Bytes(decoded, filename, mimetype=mimetype)
