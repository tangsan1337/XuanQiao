# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Member presence, activity and client status models."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "Activity",
    "ActivityAssets",
    "ActivityFlag",
    "ActivityParty",
    "ActivitySecret",
    "ActivityTimestamps",
    "ActivityType",
    "ClientStatus",
    "MemberPresence",
    "RichActivity",
    "Status",
)

import enum
import typing

import attrs

from xuanqiao import files
from xuanqiao import snowflakes
from xuanqiao import urls
from xuanqiao.internal import attrs_extensions
from xuanqiao.internal import routes

if typing.TYPE_CHECKING:
    import datetime

    from xuanqiao._typing_facade import emojis_
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import traits
    from xuanqiao._typing_facade import users


class _PresenceIntEnum(enum.IntEnum):
    """Int enum preserving unknown values as pseudo-members."""

    @classmethod
    def _missing_(cls, value: object) -> typing.Self:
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


@typing.final
class ActivityType(_PresenceIntEnum):
    """Display style of an activity."""

    PLAYING = 0
    STREAMING = 1
    LISTENING = 2
    WATCHING = 3
    CUSTOM = 4
    COMPETING = 5


@typing.final
class ActivityFlag(enum.IntFlag):
    """Flags describing capabilities of an activity."""

    INSTANCE = 1 << 0
    JOIN = 1 << 1
    SPECTATE = 1 << 2
    JOIN_REQUEST = 1 << 3
    SYNC = 1 << 4
    PLAY = 1 << 5
    PARTY_PRIVACY_FRIENDS = 1 << 6
    PARTY_PRIVACY_VOICE_CHANNEL = 1 << 7
    EMBEDDED = 1 << 8

    def __str__(self) -> str:
        return self.name or str(self.value)


@typing.final
class Status(str, enum.Enum):  # noqa: UP042
    """Presence status of a Discord user."""

    def __str__(self) -> str:
        return str(self.value)

    def __format__(self, format_spec: str) -> str:
        return str.__format__(str(self), format_spec)

    ONLINE = "online"
    IDLE = "idle"
    DO_NOT_DISTURB = "dnd"
    OFFLINE = "offline"


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ActivityTimestamps:
    """Start and end times of an activity session."""

    start: datetime.datetime | None = attrs.field(repr=True)
    end: datetime.datetime | None = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class ActivityParty:
    """Party information for an activity."""

    id: str | None = attrs.field(hash=True, repr=True)
    current_size: int | None = attrs.field(eq=False, hash=False, repr=False)
    max_size: int | None = attrs.field(eq=False, hash=False, repr=False)


_DYNAMIC_URLS: typing.Final[dict[str, str]] = {"mp": urls.MEDIA_PROXY_URL + "/{}"}


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ActivityAssets:
    """Image and text assets for an activity."""

    _application_id: snowflakes.Snowflake | None = attrs.field(alias="application_id", repr=False)
    large_image: str | None = attrs.field(repr=False)
    large_text: str | None = attrs.field(repr=True)
    small_image: str | None = attrs.field(repr=False)
    small_text: str | None = attrs.field(repr=True)

    def _make_asset_url(
        self,
        *,
        asset: str | None,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        if asset is None:
            return None

        try:
            resource, identifier = asset.split(":", 1)
            return files.URL(url=_DYNAMIC_URLS[resource].format(identifier))
        except KeyError:
            msg = "Unknown asset type"
            raise RuntimeError(msg) from None
        except ValueError:
            assert self._application_id is not None
            return routes.CDN_APPLICATION_ASSET.compile_to_file(
                urls.CDN_URL,
                application_id=self._application_id,
                hash=asset,
                size=size,
                file_format=file_format,
                lossless=lossless,
            )

    def make_large_image_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Generate the large image asset URL, if set."""
        return self._make_asset_url(asset=self.large_image, file_format=file_format, size=size, lossless=lossless)

    def make_small_image_url(
        self,
        *,
        file_format: typing.Literal["PNG", "JPEG", "JPG", "WEBP", "AVIF"] = "PNG",
        size: int = 4096,
        lossless: bool = True,
    ) -> files.URL | None:
        """Generate the small image asset URL, if set."""
        return self._make_asset_url(asset=self.small_image, file_format=file_format, size=size, lossless=lossless)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ActivitySecret:
    """Join, spectate and match secrets for an activity party."""

    join: str | None = attrs.field(repr=False)
    spectate: str | None = attrs.field(repr=False)
    match: str | None = attrs.field(repr=False)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class Activity:
    """A basic activity that can be associated with a presence."""

    name: str = attrs.field()
    state: str | None = attrs.field(default=None)
    url: str | None = attrs.field(default=None, repr=False)
    type: ActivityType | int = attrs.field(converter=ActivityType, default=ActivityType.PLAYING)

    def __str__(self) -> str:
        return self.name


@attrs.define(kw_only=True, weakref_slot=False)
class RichActivity(Activity):
    """A rich presence activity with assets, party and timestamps."""

    created_at: datetime.datetime = attrs.field(repr=False)
    timestamps: ActivityTimestamps | None = attrs.field(repr=False)
    application_id: snowflakes.Snowflake | None = attrs.field(repr=False)
    details: str | None = attrs.field(repr=False)
    emoji: emojis_.Emoji | None = attrs.field(repr=False)
    party: ActivityParty | None = attrs.field(repr=False)
    assets: ActivityAssets | None = attrs.field(repr=False)
    secrets: ActivitySecret | None = attrs.field(repr=False)
    is_instance: bool | None = attrs.field(repr=False)
    flags: ActivityFlag | None = attrs.field(repr=False)
    buttons: typing.Sequence[str] = attrs.field(repr=False)


@attrs_extensions.with_copy
@attrs.define(kw_only=True, weakref_slot=False)
class ClientStatus:
    """Per-platform client status of a member."""

    desktop: Status | str = attrs.field(repr=True)
    mobile: Status | str = attrs.field(repr=True)
    web: Status | str = attrs.field(repr=True)
    vr: Status | str = attrs.field(repr=True)


@attrs_extensions.with_copy
@attrs.define(unsafe_hash=True, kw_only=True, weakref_slot=False)
class MemberPresence:
    """Presence of one member in a guild."""

    app: traits.RESTAware = attrs.field(
        repr=False, eq=False, hash=False, metadata={attrs_extensions.SKIP_DEEP_COPY: True}
    )
    user_id: snowflakes.Snowflake = attrs.field(repr=True, hash=True)
    guild_id: snowflakes.Snowflake = attrs.field(hash=True, repr=True)
    visible_status: Status | str = attrs.field(eq=False, hash=False, repr=True)
    activities: typing.Sequence[RichActivity] = attrs.field(eq=False, hash=False, repr=False)
    client_status: ClientStatus = attrs.field(eq=False, hash=False, repr=False)

    async def fetch_user(self) -> users.User:
        """Fetch the user described by this presence."""
        return await self.app.rest.fetch_user(self.user_id)

    async def fetch_member(self) -> guilds.Member:
        """Fetch the guild member described by this presence."""
        return await self.app.rest.fetch_member(self.guild_id, self.user_id)
