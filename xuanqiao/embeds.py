# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Embed models and builders for Discord messages."""

# mypy: disable-error-code="override"

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "Embed",
    "EmbedAuthor",
    "EmbedField",
    "EmbedFlag",
    "EmbedFooter",
    "EmbedImage",
    "EmbedMediaFlag",
    "EmbedProvider",
    "EmbedResource",
    "EmbedResourceWithProxy",
    "EmbedType",
    "EmbedVideo",
)

import copy
import enum
import textwrap
import typing
import warnings

from xuanqiao import colors
from xuanqiao import errors
from xuanqiao import files
from xuanqiao import undefined

if typing.TYPE_CHECKING:
    import concurrent.futures
    import datetime
    from typing import Self

    from xuanqiao._typing_facade import component_models


class _EmbedTypeMeta(enum.EnumMeta):
    """Pass unknown embed type strings through unchanged, like the legacy enum."""

    @typing.overload
    def __call__(cls, value: object, names: None = None) -> EmbedType: ...

    @typing.overload
    def __call__(
        cls,
        value: str,
        names: object,
        *,
        module: str | None = None,
        qualname: str | None = None,
        type: type | None = None,
        start: int = 1,
        boundary: enum.FlagBoundary | None = None,
    ) -> type[enum.Enum]: ...

    def __call__(
        cls, value: object = None, names: object = None, *args: object, **kwargs: object
    ) -> EmbedType | type[enum.Enum]:
        try:
            if names is None:
                result = super().__call__(value, *args, **kwargs)  # type: ignore[call-overload]
            else:
                result = super().__call__(value, names, *args, **kwargs)  # type: ignore[call-overload]
        except ValueError:
            if names is not None or args or kwargs:
                raise
            return typing.cast("EmbedType", value)
        return typing.cast("EmbedType | type[enum.Enum]", result)


@typing.final
class EmbedType(str, enum.Enum, metaclass=_EmbedTypeMeta):  # noqa: UP042
    """The type of an embed."""

    def __str__(self) -> str:
        return str(self.value)

    def __format__(self, format_spec: str) -> str:
        return str.__format__(str(self), format_spec)

    RICH = "rich"
    """Standard rich embed."""

    IMAGE = "image"
    """Image embed."""

    VIDEO = "video"
    """Video embed."""

    AUDIO = "audio"
    """Audio embed with an inline player."""

    GIFV = "gifv"
    """Animated GIF rendered as a video."""

    ARTICLE = "article"
    """Article embed."""

    LINK = "link"
    """Link embed."""

    POLL_RESULT = "poll_result"
    """Poll result embed."""

    COMPONENTS = "components"
    """Display-only link preview built from Discord components."""


class _EmbedFlags(enum.IntFlag):
    """Common string formatting for embed flag enums."""

    def __str__(self) -> str:
        return self.name or str(self.value)


@typing.final
class EmbedFlag(_EmbedFlags):
    """Additional flags attached to an embed."""

    NONE = 0
    CONTAINS_EXPLICIT_CONTENT = 1 << 4
    """Media was flagged as explicit by Discord's content scan."""

    IS_CONTENT_INVENTORY_ENTRY = 1 << 5
    """Embed is a fallback for a reply to an activity card."""

    CONTAINS_GORE_CONTENT = 1 << 6
    """Media was flagged as gore by Discord's content scan."""

    CONTAINS_SELF_HARM_CONTENT = 1 << 7
    """Media was flagged as self-harm by Discord's content scan."""


@typing.final
class EmbedMediaFlag(_EmbedFlags):
    """Additional flags attached to embed images and videos."""

    NONE = 0
    IS_ANIMATED = 1 << 5
    """The image is animated."""


_ALL_SLOTS_CACHE: dict[type[object], tuple[str, ...]] = {}
_SLOT_COPIERS_CACHE: dict[type[object], typing.Callable[[object], object]] = {}


def _all_slots(cls: type[object]) -> tuple[str, ...]:
    try:
        return _ALL_SLOTS_CACHE[cls]
    except KeyError:
        pass

    names: list[str] = []
    for base in cls.__mro__:
        raw: object = base.__dict__.get("__slots__", ())
        if isinstance(raw, str):
            candidates: tuple[object, ...] = (raw,)
        elif isinstance(raw, tuple):
            candidates = typing.cast("tuple[object, ...]", raw)
        else:
            continue

        for item in candidates:
            if isinstance(item, str) and item not in {"__dict__", "__weakref__"} and item not in names:
                names.append(item)
    result = tuple(names)
    _ALL_SLOTS_CACHE[cls] = result
    return result


def _slot_copier(cls: type[object]) -> typing.Callable[[object], object]:
    try:
        return _SLOT_COPIERS_CACHE[cls]
    except KeyError:
        pass

    slots = _all_slots(cls)
    lines = [
        "def copy_model(model, cls=cls):",
        "    clone = cls.__new__(cls)",
        *(f"    clone.{name} = model.{name}" for name in slots),
        "    return clone",
    ]
    namespace: dict[str, object] = {}
    exec("\n".join(lines), {"cls": cls}, namespace)  # noqa: S102
    copier = typing.cast("typing.Callable[[object], object]", namespace["copy_model"])
    _SLOT_COPIERS_CACHE[cls] = copier
    return copier


class _EmbedModel:  # noqa: PLW1641 - concrete subclasses define __hash__
    """Shared equality and copying behaviour for embed value objects."""

    __slots__: typing.Sequence[str] = ()

    def __eq__(self, other: object) -> bool:
        if other.__class__ is not self.__class__:
            return False
        return all(
            typing.cast("object", getattr(self, name)) == typing.cast("object", getattr(other, name))
            for name in _all_slots(type(self))
        )

    def __copy__(self) -> Self:
        return typing.cast("Self", _slot_copier(type(self))(self))

    def __deepcopy__(self, memo: dict[int, object]) -> Self:
        cls = type(self)
        clone = cls.__new__(cls)
        memo[id(self)] = clone
        for name in _all_slots(cls):
            setattr(clone, name, copy.deepcopy(getattr(self, name), memo))
        return clone


class _UnhashableEmbedModel(_EmbedModel):
    """Value object that intentionally cannot be hashed."""

    __slots__: typing.Sequence[str] = ()


class EmbedResource(_EmbedModel, files.Resource[files.AsyncReader]):
    """Base resource wrapper used by embed media fields."""

    __slots__: typing.Sequence[str] = ("resource",)

    def __init__(self, *, resource: files.Resource[files.AsyncReader]) -> None:
        self.resource = resource
        """The wrapped resource."""

    @property
    def url(self) -> str:
        """URL of the wrapped resource."""
        return self.resource.url

    @property
    def filename(self) -> str:
        """Filename of the wrapped resource."""
        return self.resource.filename

    def stream(
        self, *, executor: concurrent.futures.Executor | None = None, head_only: bool = False
    ) -> files.AsyncReaderContextManager[files.AsyncReader]:
        """Delegate streaming to the wrapped resource."""
        return self.resource.stream(executor=executor, head_only=head_only)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(resource={self.resource!r})"


class EmbedResourceWithProxy(EmbedResource):
    """Embed resource that may also have a proxied CDN copy."""

    __slots__: typing.Sequence[str] = ("proxy_resource",)

    def __init__(
        self,
        *,
        resource: files.Resource[files.AsyncReader],
        proxy_resource: files.Resource[files.AsyncReader] | None = None,
    ) -> None:
        super().__init__(resource=resource)
        self.proxy_resource = proxy_resource
        """The proxied version of the resource, if present."""

    @property
    def proxy_url(self) -> str | None:
        """URL of the proxied resource, if present."""
        return self.proxy_resource.url if self.proxy_resource is not None else None

    @property
    def proxy_filename(self) -> str | None:
        """Filename of the proxied resource, if present."""
        return self.proxy_resource.filename if self.proxy_resource is not None else None


class EmbedFooter(_UnhashableEmbedModel):
    """Footer text and optional icon of an embed."""

    __slots__: typing.Sequence[str] = ("icon", "text")

    def __init__(self, *, text: str | None = None, icon: EmbedResourceWithProxy | None = None) -> None:
        self.text = text
        """Footer text, if present."""

        self.icon = icon
        """Footer icon, if present."""

    def __repr__(self) -> str:
        return f"EmbedFooter(text={self.text!r}, icon={self.icon!r})"


class EmbedImage(EmbedResourceWithProxy):
    """Image (or thumbnail) embedded in a message."""

    __slots__: typing.Sequence[str] = ("flags", "height", "placeholder", "placeholder_version", "width")

    def __init__(
        self,
        *,
        resource: files.Resource[files.AsyncReader],
        proxy_resource: files.Resource[files.AsyncReader] | None = None,
        height: int | None = None,
        width: int | None = None,
        placeholder: str | None = None,
        placeholder_version: int | None = None,
        flags: EmbedMediaFlag = EmbedMediaFlag.NONE,
    ) -> None:
        super().__init__(resource=resource, proxy_resource=proxy_resource)
        self.height = height
        self.width = width
        self.placeholder = placeholder
        self.placeholder_version = placeholder_version
        self.flags = flags


class EmbedVideo(EmbedResourceWithProxy):
    """Video attached to an embed by Discord."""

    __slots__: typing.Sequence[str] = ("flags", "height", "placeholder", "placeholder_version", "width")

    def __init__(
        self,
        *,
        resource: files.Resource[files.AsyncReader],
        proxy_resource: files.Resource[files.AsyncReader] | None = None,
        height: int | None = None,
        width: int | None = None,
        placeholder: str | None = None,
        placeholder_version: int | None = None,
        flags: EmbedMediaFlag = EmbedMediaFlag.NONE,
    ) -> None:
        super().__init__(resource=resource, proxy_resource=proxy_resource)
        self.height = height
        self.width = width
        self.placeholder = placeholder
        self.placeholder_version = placeholder_version
        self.flags = flags


class EmbedProvider(_UnhashableEmbedModel):
    """Provider information attached to an embed by Discord."""

    __slots__: typing.Sequence[str] = ("name", "url")

    def __init__(self, *, name: str | None = None, url: str | None = None) -> None:
        self.name = name
        self.url = url

    def __repr__(self) -> str:
        return f"EmbedProvider(name={self.name!r}, url={self.url!r})"


class EmbedAuthor(_UnhashableEmbedModel):
    """Author information and optional icon of an embed."""

    __slots__: typing.Sequence[str] = ("icon", "name", "url")

    def __init__(
        self, *, name: str | None = None, url: str | None = None, icon: EmbedResourceWithProxy | None = None
    ) -> None:
        self.name = name
        self.url = url
        self.icon = icon

    def __repr__(self) -> str:
        return f"EmbedAuthor(name={self.name!r}, url={self.url!r})"


class EmbedField(_UnhashableEmbedModel):
    """A named field displayed inside an embed."""

    __slots__: typing.Sequence[str] = ("_inline", "name", "value")

    def __init__(self, *, name: str, value: str, inline: bool = False) -> None:
        self.name = name
        """Field name."""

        self.value = value
        """Field value."""

        self._inline = inline

    @property
    def is_inline(self) -> bool:
        """Whether the field should be displayed inline."""
        return self._inline

    @is_inline.setter
    def is_inline(self, value: bool) -> None:
        self._inline = value

    def __repr__(self) -> str:
        return f"EmbedField(name={self.name!r}, value={self.value!r}, _inline={self._inline!r})"


def _ensure_embed_resource(resource: files.Resourceish) -> files.Resource[files.AsyncReader]:
    if isinstance(resource, EmbedResource):
        return resource.resource
    return files.ensure_resource(resource)


_EMBED_SLOTS: typing.Final[tuple[str, ...]] = (
    "_author",
    "_color",
    "_components",
    "_description",
    "_fields",
    "_flags",
    "_footer",
    "_image",
    "_provider",
    "_thumbnail",
    "_timestamp",
    "_title",
    "_type",
    "_url",
    "_video",
)


class Embed:  # noqa: PLW1641 - intentionally mutable and unhashable
    """Mutable embed builder and received embed representation."""

    __slots__: typing.Sequence[str] = _EMBED_SLOTS

    @classmethod
    def from_received_embed(
        cls,
        *,
        title: str | None,
        description: str | None,
        url: str | None,
        color: colors.Color | None,
        timestamp: datetime.datetime | None,
        image: EmbedImage | None,
        thumbnail: EmbedImage | None,
        video: EmbedVideo | None,
        author: EmbedAuthor | None,
        provider: EmbedProvider | None,
        footer: EmbedFooter | None,
        fields: typing.MutableSequence[EmbedField] | None,
        flags: EmbedFlag,
        embed_type: EmbedType | None = None,
        components: typing.Sequence[component_models.ContainerComponent] | None = None,
    ) -> Embed:
        """Construct an embed from attributes parsed from a Discord payload."""
        embed: Embed = object.__new__(cls)
        embed._title = title
        embed._description = description
        embed._url = url
        embed._color = color
        embed._timestamp = timestamp
        embed._image = image
        embed._thumbnail = thumbnail
        embed._video = video
        embed._author = author
        embed._provider = provider
        embed._footer = footer
        embed._fields = fields
        embed._flags = flags
        embed._type = embed_type
        embed._components = components
        return embed

    def copy_received(self) -> Self:
        """Return an independent copy of a received embed and its mutable contents."""
        clone: Embed = object.__new__(type(self))
        clone._title = self._title
        clone._description = self._description
        clone._url = self._url
        clone._color = self._color
        clone._timestamp = self._timestamp
        clone._image = copy.copy(self._image) if self._image else None
        clone._thumbnail = copy.copy(self._thumbnail) if self._thumbnail else None
        clone._video = copy.copy(self._video) if self._video else None
        clone._author = copy.copy(self._author) if self._author else None
        clone._provider = copy.copy(self._provider) if self._provider else None
        clone._footer = copy.copy(self._footer) if self._footer else None
        fields = self._fields
        clone._fields = [copy.copy(field) for field in fields] if fields else []
        clone._flags = self._flags
        clone._type = self._type
        components = self._components
        clone._components = [copy.copy(component) for component in components] if components else None
        return typing.cast("Self", clone)  # pyright: ignore[reportUnnecessaryCast]

    def __init__(
        self,
        *,
        title: str | None = None,
        description: str | None = None,
        url: str | None = None,
        color: colors.Colorish | None = None,
        colour: colors.Colorish | None = None,
        timestamp: datetime.datetime | None = None,
    ) -> None:
        if color is not None and colour is not None:
            msg = "Please provide one of color or colour to Embed(). Do not pass both."
            raise TypeError(msg)

        if colour is not None:
            color = colour

        self._color = colors.Color.of(color) if color is not None else None

        if timestamp is not None and timestamp.tzinfo is None:
            self.__warn_naive_datetime()
            timestamp = timestamp.astimezone()

        self._timestamp = timestamp
        self._title = title
        self._description = description
        self._url = url
        self._author: EmbedAuthor | None = None
        self._image: EmbedImage | None = None
        self._video: EmbedVideo | None = None
        self._provider: EmbedProvider | None = None
        self._thumbnail: EmbedImage | None = None
        self._footer: EmbedFooter | None = None
        self._flags = EmbedFlag.NONE
        self._type: EmbedType | None = None
        self._components: typing.Sequence[component_models.ContainerComponent] | None = None
        self._fields: typing.MutableSequence[EmbedField] | None = None

    @property
    def title(self) -> str | None:
        """Embed title, if set."""
        return self._title

    @title.setter
    def title(self, value: str | None) -> None:
        self._title = value

    @property
    def description(self) -> str | None:
        """Embed description, if set."""
        return self._description

    @description.setter
    def description(self, value: str | None) -> None:
        self._description = value

    @property
    def url(self) -> str | None:
        """Title hyperlink URL, if set."""
        return self._url

    @url.setter
    def url(self, value: str | None) -> None:
        self._url = value

    @property
    def color(self) -> colors.Color | None:
        """Embed accent colour, if set."""
        return self._color

    @color.setter
    def color(self, value: colors.Colorish | None) -> None:
        self._color = colors.Color.of(value) if value is not None else None

    @property
    def colour(self) -> colors.Color | None:
        """British-English alias of :attr:`color`."""
        return self._color

    @colour.setter
    def colour(self, value: colors.Colorish | None) -> None:
        self._color = colors.Color.of(value) if value is not None else None

    @property
    def timestamp(self) -> datetime.datetime | None:
        """Embed timestamp, if set."""
        return self._timestamp

    @timestamp.setter
    def timestamp(self, value: datetime.datetime | None) -> None:
        if value is not None and value.tzinfo is None:
            self.__warn_naive_datetime()
            value = value.astimezone()
        self._timestamp = value

    @staticmethod
    def __warn_naive_datetime() -> None:
        message = textwrap.dedent(
            """
            A timezone-naive datetime was assigned to an embed timestamp.

            Discord expects UTC timestamps. XuanQiao will interpret naive datetimes
            using the system's local timezone and convert them to UTC, which can
            shift the displayed time unexpectedly.

            Use timezone-aware datetimes instead:

              timestamp = datetime.datetime.now().astimezone()
              # or
              timestamp = datetime.datetime.now(tz=datetime.UTC)

            NOTE: datetime.utcnow DOES NOT produce a timezone-aware datetime.
            """
        )
        warnings.warn(message, category=errors.XuanQiaoWarning, stacklevel=3)

    @property
    def footer(self) -> EmbedFooter | None:
        """Embed footer, if set."""
        return self._footer

    @property
    def image(self) -> EmbedImage | None:
        """Embed image, if set."""
        return self._image

    @property
    def thumbnail(self) -> EmbedImage | None:
        """Embed thumbnail, if set."""
        return self._thumbnail

    @property
    def type(self) -> EmbedType | None:
        """Embed type for received embeds, otherwise ``None``."""
        return self._type

    @property
    def components(self) -> typing.Sequence[component_models.ContainerComponent]:
        """Components of a received component embed."""
        return self._components or []

    @property
    def flags(self) -> EmbedFlag:
        """Flags attached to the embed by Discord."""
        return self._flags

    @property
    def video(self) -> EmbedVideo | None:
        """Video attached to the embed by Discord."""
        return self._video

    @property
    def provider(self) -> EmbedProvider | None:
        """Provider information attached by Discord."""
        return self._provider

    @property
    def author(self) -> EmbedAuthor | None:
        """Embed author, if set."""
        return self._author

    @property
    def fields(self) -> typing.Sequence[EmbedField]:
        """Fields displayed in this embed."""
        return self._fields or []

    def set_author(
        self, *, name: str | None = None, url: str | None = None, icon: files.Resourceish | None = None
    ) -> Self:
        """Set or clear the embed author."""
        if name is None and url is None and icon is None:
            self._author = None
        else:
            wrapped = EmbedResourceWithProxy(resource=_ensure_embed_resource(icon)) if icon is not None else None
            self._author = EmbedAuthor(name=name, url=url, icon=wrapped)
        return self

    def set_footer(self, text: str | None, *, icon: files.Resourceish | None = None) -> Self:
        """Set or clear the embed footer."""
        if text is None:
            if icon is not None:
                msg = (
                    "Cannot specify footer text in embed to be None while setting a non-None icon. "
                    "Set some textual content in order to use a footer icon."
                )
                raise TypeError(msg)
            self._footer = None
        else:
            wrapped = EmbedResourceWithProxy(resource=_ensure_embed_resource(icon)) if icon is not None else None
            self._footer = EmbedFooter(icon=wrapped, text=text)
        return self

    def set_image(self, image: files.Resourceish | None = None, /) -> Self:
        """Set or clear the embed image."""
        self._image = EmbedImage(resource=_ensure_embed_resource(image)) if image is not None else None
        return self

    def set_thumbnail(self, image: files.Resourceish | None = None, /) -> Self:
        """Set or clear the embed thumbnail."""
        self._thumbnail = EmbedImage(resource=_ensure_embed_resource(image)) if image is not None else None
        return self

    def add_field(self, name: str | None = None, value: str | None = None, *, inline: bool = False) -> Self:
        """Append a field, treating ``None`` name/value as empty strings."""
        if self._fields is None:
            self._fields = []
        self._fields.append(
            EmbedField(name="" if name is None else name, value="" if value is None else value, inline=inline)
        )
        return self

    def edit_field(
        self,
        index: int,
        name: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        value: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        /,
        *,
        inline: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
    ) -> Self:
        """Edit one field in place; omitted arguments remain unchanged."""
        if not self._fields:
            raise IndexError(index)

        field = self._fields[index]
        if not isinstance(name, undefined.UndefinedType):
            field.name = name
        if not isinstance(value, undefined.UndefinedType):
            field.value = value
        if not isinstance(inline, undefined.UndefinedType):
            field.is_inline = inline
        return self

    def remove_field(self, index: int, /) -> Self:
        """Remove the field at ``index``."""
        if self._fields:
            del self._fields[index]
        if not self._fields:
            self._fields = None
        return self

    def clear_fields(self) -> Self:
        """Remove every field from the embed."""
        self._fields = None
        return self

    def __repr__(self) -> str:
        return f"Embed(title={self.title}, color={self.color}, timestamp={self.timestamp})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, type(self)):
            return all(
                typing.cast("object", getattr(self, name)) == typing.cast("object", getattr(other, name))
                for name in _EMBED_SLOTS
            )
        return False

    def total_length(self) -> int:
        """Return the combined character count of title, description, fields, footer and author."""
        total = len(self._title or "") + len(self._description or "")

        if self._fields:
            for field in self._fields:
                total += len(field.name) + len(field.value)

        if self._footer and self._footer.text:
            total += len(self._footer.text)

        if self._author and self._author.name:
            total += len(self._author.name)

        return total
