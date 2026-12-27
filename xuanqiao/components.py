# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Message, modal and component-v2 entity models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "ActionRowComponent",
    "ButtonComponent",
    "ButtonStyle",
    "ChannelSelectMenuComponent",
    "CheckboxComponent",
    "CheckboxGroupComponent",
    "CheckboxGroupOption",
    "CollapsibleComponent",
    "CollapsibleItem",
    "CollapsibleItemComponentTypesT",
    "ColorPickerComponent",
    "ComponentType",
    "ContainerComponent",
    "ContainerTypesT",
    "ContentScanFlag",
    "FileComponent",
    "FileUploadComponent",
    "InteractiveButtonTypes",
    "InteractiveButtonTypesT",
    "LabelComponent",
    "MediaGalleryComponent",
    "MediaGalleryItem",
    "MediaLoadingType",
    "MediaResource",
    "MediaResourceFlag",
    "MenuActionItemComponent",
    "MenuActionItemStyle",
    "MessageActionRowComponent",
    "MessageComponentTypesT",
    "ModalActionRowComponent",
    "ModalComponentTypesT",
    "ModalTopLevelComponentTypesT",
    "OverflowMenuComponent",
    "OverflowMenuGroup",
    "PartialComponent",
    "RadioGroupComponent",
    "RadioGroupOption",
    "SectionComponent",
    "SelectDefaultValue",
    "SelectDefaultValueType",
    "SelectMenuComponent",
    "SelectMenuOption",
    "SeparatorComponent",
    "SpacingType",
    "TextDisplayComponent",
    "TextInputComponent",
    "TextInputStyle",
    "TextSelectMenuComponent",
    "ThumbnailComponent",
    "ThumbnailSize",
    "TopLevelComponentTypesT",
)

import copy
import enum
import typing

from xuanqiao import files
from xuanqiao import undefined

if typing.TYPE_CHECKING:
    import concurrent.futures
    from typing import Self

    from xuanqiao import channels
    from xuanqiao import colors
    from xuanqiao import emojis
    from xuanqiao import snowflakes

    _SliceType = slice[int | None, int | None, int | None]
else:
    _SliceType = slice


class _ComponentIntEnum(enum.IntEnum):
    """Integer enum that keeps unknown numeric values as lightweight pseudo-members."""

    @classmethod
    def _missing_(cls, value: object) -> Self:
        if isinstance(value, int):
            pseudo = int.__new__(cls, value)
            pseudo._name_ = typing.cast("str", None)
            pseudo._value_ = value
            return pseudo
        msg = f"{value!r} is not a valid {cls.__name__}"
        raise ValueError(msg)

    def __str__(self) -> str:
        name = typing.cast("str | None", self._name_)
        return name if name is not None else str(self._value_)

    def __repr__(self) -> str:
        name = typing.cast("str | None", self._name_)
        if name is None:
            return repr(self._value_)
        return f"<{type(self).__name__}.{name}: {self._value_!r}>"


class _ComponentStrEnum(str, enum.Enum):  # noqa: UP042
    """String enum that keeps unknown strings as lightweight pseudo-members."""

    @classmethod
    def _missing_(cls, value: object) -> Self:
        if isinstance(value, str):
            pseudo = str.__new__(cls, value)
            pseudo._name_ = typing.cast("str", None)
            pseudo._value_ = value
            return pseudo
        msg = f"{value!r} is not a valid {cls.__name__}"
        raise ValueError(msg)

    def __str__(self) -> str:
        return str(self._value_)

    def __format__(self, format_spec: str) -> str:
        return str.__format__(str(self), format_spec)

    def __repr__(self) -> str:
        name = typing.cast("str | None", self._name_)
        if name is None:
            return repr(self._value_)
        return f"<{type(self).__name__}.{name}: {self._value_!r}>"


class _ComponentFlags(enum.IntFlag):
    """Shared string formatting for component flag enums."""

    def __str__(self) -> str:
        return self.name or str(self.value)


@typing.final
class ComponentType(_ComponentIntEnum):
    """Discord component types."""

    ACTION_ROW = 1
    BUTTON = 2
    TEXT_SELECT_MENU = 3
    TEXT_INPUT = 4
    USER_SELECT_MENU = 5
    ROLE_SELECT_MENU = 6
    MENTIONABLE_SELECT_MENU = 7
    CHANNEL_SELECT_MENU = 8
    SECTION = 9
    TEXT_DISPLAY = 10
    THUMBNAIL = 11
    MEDIA_GALLERY = 12
    FILE = 13
    SEPARATOR = 14
    CONTAINER = 17
    LABEL = 18
    FILE_UPLOAD = 19
    RADIO_GROUP = 21
    CHECKBOX_GROUP = 22
    CHECKBOX = 23
    COLLAPSIBLE = 24
    OVERFLOW_MENU = 25
    MENU_ACTION_ITEM = 26
    COLOR_PICKER = 28


@typing.final
class MenuActionItemStyle(_ComponentIntEnum):
    """Styles of overflow-menu action items."""

    DEFAULT = 1
    DANGER = 2
    LINK = 3


@typing.final
class ThumbnailSize(_ComponentIntEnum):
    """Display sizes of thumbnail components."""

    LARGE_RESPONSIVE = 0
    LARGE = 1
    MEDIUM_RESPONSIVE = 2
    MEDIUM = 3
    SMALL = 4


@typing.final
class ButtonStyle(_ComponentIntEnum):
    """Styles of message button components."""

    PRIMARY = 1
    SECONDARY = 2
    SUCCESS = 3
    DANGER = 4
    LINK = 5
    PREMIUM = 6


@typing.final
class TextInputStyle(_ComponentIntEnum):
    """Styles of modal text inputs."""

    SHORT = 1
    PARAGRAPH = 2


@typing.final
class SpacingType(_ComponentIntEnum):
    """Spacing sizes for separator components."""

    SMALL = 1
    LARGE = 2


@typing.final
class MediaLoadingType(_ComponentIntEnum):
    """Loading states of media resources."""

    UNKNOWN = 0
    LOADING = 1
    LOADED_SUCCESS = 2
    LOADED_NOT_FOUND = 3


@typing.final
class MediaResourceFlag(_ComponentFlags):
    """Flags attached to media resources."""

    NONE = 0
    IS_ANIMATED = 1 << 0


@typing.final
class ContentScanFlag(_ComponentFlags):
    """Content scanning results for media resources."""

    NONE = 0
    IS_EXPLICIT_CONTENT = 1 << 0
    IS_GORE_CONTENT = 1 << 1
    IS_SELF_HARM_CONTENT = 1 << 2


@typing.final
class SelectDefaultValueType(_ComponentStrEnum):
    """Entity type referenced by a select-menu default value."""

    USER = "user"
    ROLE = "role"
    CHANNEL = "channel"


def _all_slots(cls: type[object]) -> tuple[str, ...]:
    names: list[str] = []
    for base in cls.__mro__:
        raw: object = base.__dict__.get("__slots__", ())
        if isinstance(raw, str):
            candidates: tuple[object, ...] = (raw,)
        elif isinstance(raw, tuple):
            candidates = raw
        else:
            continue

        for item in candidates:
            if isinstance(item, str) and item not in {"__dict__", "__weakref__"} and item not in names:
                names.append(item)
    return tuple(names)


class _ValueObject:  # noqa: PLW1641 - concrete subclasses control hashing
    """Shared copy and structural equality helpers for component models."""

    __slots__: typing.Sequence[str] = ()

    def __eq__(self, other: object) -> bool:
        if other.__class__ is not self.__class__:
            return False
        return all(
            typing.cast("object", getattr(self, name)) == typing.cast("object", getattr(other, name))
            for name in _all_slots(type(self))
        )

    def __copy__(self) -> Self:
        cls = type(self)
        clone = cls.__new__(cls)
        for name in _all_slots(cls):
            setattr(clone, name, getattr(self, name))
        return clone

    def __deepcopy__(self, memo: dict[int, object]) -> Self:
        cls = type(self)
        clone = cls.__new__(cls)
        memo[id(self)] = clone
        for name in _all_slots(cls):
            setattr(clone, name, copy.deepcopy(getattr(self, name), memo))
        return clone


class _UnhashableValueObject(_ValueObject):
    """Component model that intentionally cannot be hashed."""

    __slots__: typing.Sequence[str] = ()
    __hash__ = None  # type: ignore[assignment]


def _repr_fields(obj: object, fields: tuple[str, ...]) -> str:
    body = ", ".join(f"{name}={getattr(obj, name)!r}" for name in fields)
    return f"{type(obj).__name__}({body})"


class PartialComponent(_UnhashableValueObject):
    """Base class of all component entities."""

    __slots__: typing.Sequence[str] = ("id", "type")

    def __init__(self, *, type: ComponentType | int, id: int) -> None:
        self.type = type
        self.id = id

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id"))


AllowedComponentsT = typing.TypeVar("AllowedComponentsT", bound=PartialComponent)


class ActionRowComponent(PartialComponent, typing.Generic[AllowedComponentsT]):
    """A row grouping one or more components."""

    __slots__: typing.Sequence[str] = ("components",)

    def __init__(self, components: typing.Sequence[AllowedComponentsT], *, type: ComponentType | int, id: int) -> None:
        super().__init__(type=type, id=id)
        self.components = components

    def __getitem__(
        self, index_or_slice: int | _SliceType, /
    ) -> AllowedComponentsT | typing.Sequence[AllowedComponentsT]:
        return self.components[index_or_slice]

    def __iter__(self) -> typing.Iterator[AllowedComponentsT]:
        return iter(self.components)

    def __len__(self) -> int:
        return len(self.components)

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "components"))


class ButtonComponent(PartialComponent):
    """An interactive or link button."""

    __slots__: typing.Sequence[str] = ("custom_id", "emoji", "is_disabled", "label", "sku_id", "style", "url")

    def __init__(
        self,
        *,
        type: ComponentType | int,
        id: int,
        style: ButtonStyle | int,
        label: str | None,
        emoji: emojis.Emoji | None,
        custom_id: str | None,
        url: str | None,
        is_disabled: bool,
        sku_id: snowflakes.Snowflake | None = None,
    ) -> None:
        super().__init__(type=type, id=id)
        self.style = style
        self.label = label
        self.emoji = emoji
        self.custom_id = custom_id
        self.url = url
        self.is_disabled = is_disabled
        self.sku_id = sku_id

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ButtonComponent) or other.__class__ is not self.__class__:
            return False
        return (self.type, self.id, self.custom_id) == (other.type, other.id, other.custom_id)

    def __hash__(self) -> int:  # type: ignore[override]
        return hash((self.type, self.id, self.custom_id))

    def __repr__(self) -> str:
        return _repr_fields(
            self, ("type", "id", "style", "label", "emoji", "custom_id", "url", "is_disabled", "sku_id")
        )


class SelectMenuOption(_UnhashableValueObject):  # noqa: PLW1641 - intentionally unhashable
    """One option of a text select menu."""

    __slots__: typing.Sequence[str] = ("description", "emoji", "is_default", "label", "value")

    def __init__(
        self, *, label: str, value: str, description: str | None, emoji: emojis.Emoji | None, is_default: bool
    ) -> None:
        self.label = label
        self.value = value
        self.description = description
        self.emoji = emoji
        self.is_default = is_default

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, SelectMenuOption) or other.__class__ is not self.__class__:
            return False
        return (self.label, self.value, self.description, self.is_default) == (
            other.label,
            other.value,
            other.description,
            other.is_default,
        )

    def __repr__(self) -> str:
        return _repr_fields(self, ("label", "value", "description", "emoji", "is_default"))


class SelectDefaultValue(_UnhashableValueObject):
    """Default value for an auto-populated select menu."""

    __slots__: typing.Sequence[str] = ("id", "type")

    def __init__(self, *, id: snowflakes.Snowflake, type: SelectDefaultValueType | str) -> None:
        self.id = id
        self.type = SelectDefaultValueType(type)

    def __repr__(self) -> str:
        return _repr_fields(self, ("id", "type"))


class SelectMenuComponent(PartialComponent):
    """Base select-menu component."""

    __slots__: typing.Sequence[str] = ("custom_id", "is_disabled", "max_values", "min_values", "placeholder", "values")

    def __init__(
        self,
        *,
        type: ComponentType | int,
        id: int,
        custom_id: str,
        placeholder: str | None,
        min_values: int,
        max_values: int,
        is_disabled: bool,
        values: typing.Sequence[str] = (),
    ) -> None:
        super().__init__(type=type, id=id)
        self.custom_id = custom_id
        self.placeholder = placeholder
        self.min_values = min_values
        self.max_values = max_values
        self.is_disabled = is_disabled
        self.values = values

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, SelectMenuComponent) or other.__class__ is not self.__class__:
            return False
        return (self.type, self.id, self.custom_id, self.values) == (
            other.type,
            other.id,
            other.custom_id,
            other.values,
        )

    def __hash__(self) -> int:  # type: ignore[override]
        return hash((self.type, self.id, self.custom_id))

    def __repr__(self) -> str:
        return _repr_fields(
            self, ("type", "id", "custom_id", "placeholder", "min_values", "max_values", "is_disabled", "values")
        )


class TextSelectMenuComponent(SelectMenuComponent):
    """Select menu with user-defined string options."""

    __slots__: typing.Sequence[str] = ("options",)
    __hash__ = None  # type: ignore[assignment]

    def __init__(
        self,
        *,
        type: ComponentType | int,
        id: int,
        custom_id: str,
        placeholder: str | None,
        min_values: int,
        max_values: int,
        is_disabled: bool,
        values: typing.Sequence[str] = (),
        options: typing.Sequence[SelectMenuOption],
    ) -> None:
        super().__init__(
            type=type,
            id=id,
            custom_id=custom_id,
            placeholder=placeholder,
            min_values=min_values,
            max_values=max_values,
            is_disabled=is_disabled,
            values=values,
        )
        self.options = options

    def __repr__(self) -> str:
        return _repr_fields(
            self,
            ("type", "id", "custom_id", "placeholder", "min_values", "max_values", "is_disabled", "values", "options"),
        )


class ChannelSelectMenuComponent(SelectMenuComponent):
    """Select menu restricted to channel types."""

    __slots__: typing.Sequence[str] = ("channel_types",)
    __hash__ = None  # type: ignore[assignment]

    def __init__(
        self,
        *,
        type: ComponentType | int,
        id: int,
        custom_id: str,
        placeholder: str | None,
        min_values: int,
        max_values: int,
        is_disabled: bool,
        values: typing.Sequence[str] = (),
        channel_types: typing.Sequence[int | channels.ChannelType],
    ) -> None:
        super().__init__(
            type=type,
            id=id,
            custom_id=custom_id,
            placeholder=placeholder,
            min_values=min_values,
            max_values=max_values,
            is_disabled=is_disabled,
            values=values,
        )
        self.channel_types = channel_types

    def __repr__(self) -> str:
        return _repr_fields(
            self,
            (
                "type",
                "id",
                "custom_id",
                "placeholder",
                "min_values",
                "max_values",
                "is_disabled",
                "values",
                "channel_types",
            ),
        )


class TextInputComponent(PartialComponent):
    """Text input received from a modal submission."""

    __slots__: typing.Sequence[str] = ("custom_id", "value")

    def __init__(self, *, type: ComponentType | int, id: int, custom_id: str, value: str) -> None:
        super().__init__(type=type, id=id)
        self.custom_id = custom_id
        self.value = value

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "custom_id", "value"))


class FileUploadComponent(PartialComponent):
    """File upload values received from a modal submission."""

    __slots__: typing.Sequence[str] = ("custom_id", "values")

    def __init__(self, *, type: ComponentType | int, id: int, custom_id: str, values: typing.Sequence[str]) -> None:
        super().__init__(type=type, id=id)
        self.custom_id = custom_id
        self.values = values

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "custom_id", "values"))


class RadioGroupComponent(PartialComponent):
    """Radio group value received from a modal submission."""

    __slots__: typing.Sequence[str] = ("custom_id", "value")

    def __init__(self, *, type: ComponentType | int, id: int, custom_id: str, value: str | None) -> None:
        super().__init__(type=type, id=id)
        self.custom_id = custom_id
        self.value = value

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "custom_id", "value"))


class CheckboxGroupOption(_UnhashableValueObject):
    """Option of a checkbox group component."""

    __slots__: typing.Sequence[str] = ("description", "is_default", "label", "value")

    def __init__(self, *, label: str, value: str, description: str | None, is_default: bool) -> None:
        self.label = label
        self.value = value
        self.description = description
        self.is_default = is_default

    def __repr__(self) -> str:
        return _repr_fields(self, ("label", "value", "description", "is_default"))


class RadioGroupOption(_UnhashableValueObject):
    """Option of a radio group component."""

    __slots__: typing.Sequence[str] = ("description", "is_default", "label", "value")

    def __init__(self, *, label: str, value: str, description: str | None, is_default: bool) -> None:
        self.label = label
        self.value = value
        self.description = description
        self.is_default = is_default

    def __repr__(self) -> str:
        return _repr_fields(self, ("label", "value", "description", "is_default"))


class CheckboxGroupComponent(PartialComponent):
    """Checkbox group values received from a modal submission."""

    __slots__: typing.Sequence[str] = ("custom_id", "values")

    def __init__(self, *, type: ComponentType | int, id: int, custom_id: str, values: typing.Sequence[str]) -> None:
        super().__init__(type=type, id=id)
        self.custom_id = custom_id
        self.values = values

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "custom_id", "values"))


class CheckboxComponent(PartialComponent):
    """Checkbox value received from a modal submission."""

    __slots__: typing.Sequence[str] = ("custom_id", "value")

    def __init__(self, *, type: ComponentType | int, id: int, custom_id: str, value: bool) -> None:
        super().__init__(type=type, id=id)
        self.custom_id = custom_id
        self.value = value

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "custom_id", "value"))


class ColorPickerComponent(PartialComponent):
    """Color picker value received from a modal submission."""

    __slots__: typing.Sequence[str] = ("custom_id", "value")

    def __init__(self, *, type: ComponentType | int, id: int, custom_id: str, value: int | None) -> None:
        super().__init__(type=type, id=id)
        self.custom_id = custom_id
        self.value = value

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "custom_id", "value"))


class LabelComponent(PartialComponent):
    """Modal label wrapping another component."""

    __slots__: typing.Sequence[str] = ("component", "description", "label")

    def __init__(
        self,
        *,
        type: ComponentType | int,
        id: int,
        label: str,
        description: str | None,
        component: ModalComponentTypesT,
    ) -> None:
        super().__init__(type=type, id=id)
        self.label = label
        self.description = description
        self.component = component

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "label", "description", "component"))


class MediaResource(_ValueObject, files.Resource[files.AsyncReader]):
    """A component media resource with optional metadata."""

    __slots__: typing.Sequence[str] = (
        "content_scan_flags",
        "content_type",
        "flags",
        "height",
        "loading_state",
        "placeholder",
        "placeholder_version",
        "proxy_resource",
        "resource",
        "width",
    )
    __hash__ = None  # type: ignore[assignment]

    def __init__(
        self,
        *,
        resource: files.Resource[files.AsyncReader],
        proxy_resource: files.Resource[files.AsyncReader] | None = None,
        width: undefined.UndefinedNoneOr[int],
        height: undefined.UndefinedNoneOr[int],
        content_type: undefined.UndefinedNoneOr[str],
        loading_state: undefined.UndefinedNoneOr[MediaLoadingType],
        placeholder: undefined.UndefinedNoneOr[str] = undefined.UNDEFINED,
        placeholder_version: undefined.UndefinedNoneOr[int] = undefined.UNDEFINED,
        flags: undefined.UndefinedOr[MediaResourceFlag] = undefined.UNDEFINED,
        content_scan_flags: undefined.UndefinedOr[ContentScanFlag] = undefined.UNDEFINED,
    ) -> None:
        self.resource = resource
        self.proxy_resource = proxy_resource
        self.width = width
        self.height = height
        self.content_type = content_type
        self.loading_state = loading_state
        self.placeholder = placeholder
        self.placeholder_version = placeholder_version
        self.flags = flags
        self.content_scan_flags = content_scan_flags

    @property
    def url(self) -> str:
        """URL of the underlying resource."""
        return self.resource.url

    @property
    def filename(self) -> str:
        """Filename of the underlying resource."""
        return self.resource.filename

    @property
    def proxy_url(self) -> str | None:
        """URL of the proxied resource, if present."""
        return self.proxy_resource.url if self.proxy_resource is not None else None

    @property
    def proxy_filename(self) -> str | None:
        """Filename of the proxied resource, if present."""
        return self.proxy_resource.filename if self.proxy_resource is not None else None

    def stream(
        self, *, executor: concurrent.futures.Executor | None = None, head_only: bool = False
    ) -> files.AsyncReaderContextManager[files.AsyncReader]:
        """Delegate streaming to the underlying resource."""
        return self.resource.stream(executor=executor, head_only=head_only)

    def __repr__(self) -> str:
        return _repr_fields(self, ("resource", "width", "height", "content_type", "loading_state"))


class SectionComponent(PartialComponent):
    """Section combining text components with an accessory."""

    __slots__: typing.Sequence[str] = ("accessory", "components")

    def __init__(
        self,
        *,
        type: ComponentType | int,
        id: int,
        components: typing.Sequence[SectionComponentTypesT],
        accessory: SectionAccessoryTypesT,
    ) -> None:
        super().__init__(type=type, id=id)
        self.components = components
        self.accessory = accessory

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "components", "accessory"))


class ThumbnailComponent(PartialComponent):
    """Thumbnail media component."""

    __slots__: typing.Sequence[str] = ("description", "is_spoiler", "media", "size")

    def __init__(
        self,
        *,
        type: ComponentType | int,
        id: int,
        media: MediaResource,
        description: str | None,
        is_spoiler: bool,
        size: ThumbnailSize | int = ThumbnailSize.LARGE_RESPONSIVE,
    ) -> None:
        super().__init__(type=type, id=id)
        self.media = media
        self.description = description
        self.is_spoiler = is_spoiler
        self.size = size

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "media", "description", "is_spoiler", "size"))


class TextDisplayComponent(PartialComponent):
    """Text display component."""

    __slots__: typing.Sequence[str] = ("content",)

    def __init__(self, *, type: ComponentType | int, id: int, content: str | None) -> None:
        super().__init__(type=type, id=id)
        self.content = content

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "content"))


class MediaGalleryComponent(PartialComponent):
    """Gallery of media items."""

    __slots__: typing.Sequence[str] = ("items",)

    def __init__(self, *, type: ComponentType | int, id: int, items: typing.Sequence[MediaGalleryItem]) -> None:
        super().__init__(type=type, id=id)
        self.items = items

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "items"))


class MediaGalleryItem(_UnhashableValueObject):
    """One item in a media gallery."""

    __slots__: typing.Sequence[str] = ("description", "is_spoiler", "media")

    def __init__(self, *, media: MediaResource, description: str | None, is_spoiler: bool) -> None:
        self.media = media
        self.description = description
        self.is_spoiler = is_spoiler

    def __repr__(self) -> str:
        return _repr_fields(self, ("media", "description", "is_spoiler"))


class SeparatorComponent(PartialComponent):
    """Visual separator between components."""

    __slots__: typing.Sequence[str] = ("divider", "spacing")

    def __init__(self, *, type: ComponentType | int, id: int, spacing: SpacingType, divider: bool) -> None:
        super().__init__(type=type, id=id)
        self.spacing = spacing
        self.divider = divider

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "spacing", "divider"))


class FileComponent(PartialComponent):
    """File attachment component."""

    __slots__: typing.Sequence[str] = ("file", "is_spoiler", "name", "size")

    def __init__(
        self,
        *,
        type: ComponentType | int,
        id: int,
        file: MediaResource,
        is_spoiler: bool,
        name: str | None,
        size: int | None,
    ) -> None:
        super().__init__(type=type, id=id)
        self.file = file
        self.is_spoiler = is_spoiler
        self.name = name
        self.size = size

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "file", "is_spoiler", "name", "size"))


class ContainerComponent(PartialComponent):
    """Container grouping component-v2 content."""

    __slots__: typing.Sequence[str] = ("accent_color", "components", "is_spoiler")

    def __init__(
        self,
        *,
        type: ComponentType | int,
        id: int,
        accent_color: colors.Color | None,
        is_spoiler: bool,
        components: typing.Sequence[ContainerTypesT],
    ) -> None:
        super().__init__(type=type, id=id)
        self.accent_color = accent_color
        self.is_spoiler = is_spoiler
        self.components = components

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "accent_color", "is_spoiler", "components"))


class CollapsibleItem(_UnhashableValueObject):
    """Expandable item inside a collapsible component."""

    __slots__: typing.Sequence[str] = ("components", "description", "is_expanded", "label")

    def __init__(
        self,
        *,
        label: str,
        description: str | None,
        is_expanded: bool,
        components: typing.Sequence[CollapsibleItemComponentTypesT],
    ) -> None:
        self.label = label
        self.description = description
        self.is_expanded = is_expanded
        self.components = components

    def __repr__(self) -> str:
        return _repr_fields(self, ("label", "description", "is_expanded", "components"))


class CollapsibleComponent(PartialComponent):
    """Collapsible group of items."""

    __slots__: typing.Sequence[str] = ("items",)

    def __init__(self, *, type: ComponentType | int, id: int, items: typing.Sequence[CollapsibleItem]) -> None:
        super().__init__(type=type, id=id)
        self.items = items

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "items"))


class MenuActionItemComponent(PartialComponent):
    """Action item inside an overflow menu group."""

    __slots__: typing.Sequence[str] = ("custom_id", "description", "emoji", "is_disabled", "label", "style", "url")

    def __init__(
        self,
        *,
        type: ComponentType | int,
        id: int,
        style: MenuActionItemStyle | int,
        label: str,
        description: str | None,
        custom_id: str | None,
        url: str | None,
        emoji: emojis.Emoji | None,
        is_disabled: bool,
    ) -> None:
        super().__init__(type=type, id=id)
        self.style = style
        self.label = label
        self.description = description
        self.custom_id = custom_id
        self.url = url
        self.emoji = emoji
        self.is_disabled = is_disabled

    def __repr__(self) -> str:
        return _repr_fields(
            self, ("type", "id", "style", "label", "description", "custom_id", "url", "emoji", "is_disabled")
        )


class OverflowMenuGroup(_UnhashableValueObject):
    """Group of action items in an overflow menu."""

    __slots__: typing.Sequence[str] = ("components", "label")

    def __init__(self, *, label: str | None, components: typing.Sequence[MenuActionItemComponent]) -> None:
        self.label = label
        self.components = components

    def __repr__(self) -> str:
        return _repr_fields(self, ("label", "components"))


class OverflowMenuComponent(PartialComponent):
    """Overflow menu containing grouped actions."""

    __slots__: typing.Sequence[str] = ("groups",)

    def __init__(self, *, type: ComponentType | int, id: int, groups: typing.Sequence[OverflowMenuGroup]) -> None:
        super().__init__(type=type, id=id)
        self.groups = groups

    def __repr__(self) -> str:
        return _repr_fields(self, ("type", "id", "groups"))


TopLevelComponentTypesT = (
    ActionRowComponent[PartialComponent]
    | TextDisplayComponent
    | SectionComponent
    | MediaGalleryComponent
    | SeparatorComponent
    | FileComponent
    | ContainerComponent
    | CollapsibleComponent
)
"""Component types accepted at the top level of a message or modal."""

ContainerTypesT = (
    ActionRowComponent[PartialComponent]
    | TextDisplayComponent
    | SectionComponent
    | MediaGalleryComponent
    | SeparatorComponent
    | FileComponent
    | CollapsibleComponent
)
"""Component types accepted inside a container."""

CollapsibleItemComponentTypesT = (
    ActionRowComponent[PartialComponent]
    | SectionComponent
    | TextDisplayComponent
    | MediaGalleryComponent
    | FileComponent
    | SeparatorComponent
)
"""Component types accepted inside a collapsible item."""

SectionComponentTypesT = TextDisplayComponent
"""Component types accepted inside a section."""

SectionAccessoryTypesT = ButtonComponent | ThumbnailComponent | OverflowMenuComponent
"""Component types accepted as a section accessory."""

SelectMenuTypesT = typing.Literal[
    ComponentType.TEXT_SELECT_MENU,
    3,
    ComponentType.USER_SELECT_MENU,
    5,
    ComponentType.ROLE_SELECT_MENU,
    6,
    ComponentType.MENTIONABLE_SELECT_MENU,
    7,
    ComponentType.CHANNEL_SELECT_MENU,
    8,
]
"""Literal component types that represent select menus."""

SelectMenuTypes: typing.AbstractSet[SelectMenuTypesT] = frozenset(
    (
        ComponentType.TEXT_SELECT_MENU,
        ComponentType.USER_SELECT_MENU,
        ComponentType.ROLE_SELECT_MENU,
        ComponentType.MENTIONABLE_SELECT_MENU,
        ComponentType.CHANNEL_SELECT_MENU,
    )
)
"""Set of select-menu component types."""

InteractiveButtonTypesT = typing.Literal[
    ButtonStyle.PRIMARY, 1, ButtonStyle.SECONDARY, 2, ButtonStyle.SUCCESS, 3, ButtonStyle.DANGER, 4
]
"""Literal button styles that trigger interactions."""

InteractiveButtonTypes: typing.AbstractSet[InteractiveButtonTypesT] = frozenset(
    (ButtonStyle.PRIMARY, ButtonStyle.SECONDARY, ButtonStyle.SUCCESS, ButtonStyle.DANGER)
)
"""Set of interactive button styles."""

MessageComponentTypesT = ButtonComponent | SelectMenuComponent | OverflowMenuComponent
"""Component types accepted inside a message action row."""

ModalComponentTypesT = (
    TextInputComponent
    | SelectMenuComponent
    | TextSelectMenuComponent
    | ChannelSelectMenuComponent
    | FileUploadComponent
    | RadioGroupComponent
    | CheckboxGroupComponent
    | CheckboxComponent
    | ColorPickerComponent
)
"""Component types accepted inside a modal label."""

MessageActionRowComponent = ActionRowComponent[MessageComponentTypesT]
"""Action row accepted in messages."""

ModalActionRowComponent = ActionRowComponent[ModalComponentTypesT]
"""Action row accepted in modals."""

ModalTopLevelComponentTypesT = LabelComponent | ModalActionRowComponent | TextDisplayComponent
"""Component types accepted at the top level of a modal."""

COMPONENT_V2_TYPES: typing.Final[frozenset[ComponentType]] = frozenset(
    (
        ComponentType.SECTION,
        ComponentType.TEXT_DISPLAY,
        ComponentType.THUMBNAIL,
        ComponentType.MEDIA_GALLERY,
        ComponentType.FILE,
        ComponentType.SEPARATOR,
        ComponentType.CONTAINER,
        ComponentType.COLLAPSIBLE,
        ComponentType.OVERFLOW_MENU,
        ComponentType.MENU_ACTION_ITEM,
    )
)
"""Component types belonging to the components-v2 system."""
