# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: internal.sigparse."""

from __future__ import annotations

import inspect
import types
import typing as t

import xuanqiao
from xuanqiao.command.abc.option import OptionParams
from xuanqiao.command.command.option import AttachmentOption
from xuanqiao.command.command.option import AttachmentParams
from xuanqiao.command.command.option import BoolOption
from xuanqiao.command.command.option import BoolParams
from xuanqiao.command.command.option import ChannelOption
from xuanqiao.command.command.option import ChannelParams
from xuanqiao.command.command.option import ColorOption
from xuanqiao.command.command.option import ColorParams
from xuanqiao.command.command.option import EmojiOption
from xuanqiao.command.command.option import EmojiParams
from xuanqiao.command.command.option import FloatOption
from xuanqiao.command.command.option import FloatParams
from xuanqiao.command.command.option import IntOption
from xuanqiao.command.command.option import IntParams
from xuanqiao.command.command.option import MemberOption
from xuanqiao.command.command.option import MemberParams
from xuanqiao.command.command.option import MentionableOption
from xuanqiao.command.command.option import MentionableParams
from xuanqiao.command.command.option import RoleOption
from xuanqiao.command.command.option import RoleParams
from xuanqiao.command.command.option import StrOption
from xuanqiao.command.command.option import StrParams
from xuanqiao.command.command.option import UserOption
from xuanqiao.command.command.option import UserParams

if t.TYPE_CHECKING:
    from xuanqiao.command.abc.option import CommandOptionBase
    from xuanqiao.command.context import Context
    from xuanqiao.command.internal.types import ClientT
    from xuanqiao.command.internal.types import EventT
__all__ = ("parse_command_signature", "parse_event_signature")
_TypeAliasType = getattr(t, "TypeAliasType", None)
TYPE_TO_OPTION_MAPPING: dict[type[t.Any], type[CommandOptionBase[t.Any, t.Any, t.Any]]] = {
    bool: BoolOption,
    int: IntOption,
    str: StrOption,
    float: FloatOption,
    xuanqiao.Role: RoleOption,
    xuanqiao.Attachment: AttachmentOption,
    xuanqiao.Member: MemberOption,
    xuanqiao.InteractionMember: MemberOption,
    xuanqiao.Color: ColorOption,
    xuanqiao.Emoji: EmojiOption,
    xuanqiao.User: UserOption,
}
OPT_TO_PARAMS_MAPPING: dict[type[CommandOptionBase[t.Any, t.Any, t.Any]], type[t.Any]] = {
    BoolOption: BoolParams,
    IntOption: IntParams,
    StrOption: StrParams,
    FloatOption: FloatParams,
    UserOption: UserParams,
    ChannelOption: ChannelParams,
    MentionableOption: MentionableParams,
    RoleOption: RoleParams,
    AttachmentOption: AttachmentParams,
    MemberOption: MemberParams,
    ColorOption: ColorParams,
    EmojiOption: EmojiParams,
}
BASE_CHANNEL_TYPE_MAP: dict[type[xuanqiao.PartialChannel], xuanqiao.ChannelType] = {
    xuanqiao.GuildTextChannel: xuanqiao.ChannelType.GUILD_TEXT,
    xuanqiao.DMChannel: xuanqiao.ChannelType.DM,
    xuanqiao.GuildVoiceChannel: xuanqiao.ChannelType.GUILD_VOICE,
    xuanqiao.GroupDMChannel: xuanqiao.ChannelType.GROUP_DM,
    xuanqiao.GuildCategory: xuanqiao.ChannelType.GUILD_CATEGORY,
    xuanqiao.GuildNewsChannel: xuanqiao.ChannelType.GUILD_NEWS,
    xuanqiao.GuildNewsThread: xuanqiao.ChannelType.GUILD_NEWS_THREAD,
    xuanqiao.GuildPublicThread: xuanqiao.ChannelType.GUILD_PUBLIC_THREAD,
    xuanqiao.GuildPrivateThread: xuanqiao.ChannelType.GUILD_PRIVATE_THREAD,
    xuanqiao.GuildStageChannel: xuanqiao.ChannelType.GUILD_STAGE,
    xuanqiao.GuildForumChannel: xuanqiao.ChannelType.GUILD_FORUM,
    xuanqiao.GuildMediaChannel: xuanqiao.ChannelType.GUILD_MEDIA,
}


def _get_channel_type(channel: type[xuanqiao.PartialChannel]) -> set[xuanqiao.ChannelType]:
    """Get channel types from a channel."""
    if channel in (xuanqiao.PartialChannel, xuanqiao.InteractionChannel):
        return set()
    types: set[xuanqiao.ChannelType] = set()
    for k, v in BASE_CHANNEL_TYPE_MAP.items():
        if issubclass(k, channel):
            types.add(v)
    return types


def _get_all_channel_types() -> dict[type[xuanqiao.PartialChannel], set[xuanqiao.ChannelType]]:
    """Get all channels and their corresponding channel types."""
    mapping: dict[type[xuanqiao.PartialChannel], set[xuanqiao.ChannelType]] = {}
    for _, attribute in inspect.getmembers(
        xuanqiao, lambda a: isinstance(a, type) and issubclass(a, xuanqiao.PartialChannel)
    ):
        mapping[attribute] = _get_channel_type(attribute)
    return mapping


CHANNEL_TYPES_MAPPING = _get_all_channel_types()


def _get_option_type(hint: t.Any) -> type[CommandOptionBase[t.Any, t.Any, t.Any]] | None:
    """Get the option type from a type hint."""
    if _is_mentionable_union(hint):
        return MentionableOption
    if _is_union(hint):
        hints = [arg for arg in t.get_args(hint) if arg is not type(None)]
        first = _get_option_type(hints[0])
        if all(_get_option_type(arg) is first for arg in hints):
            return first
    elif hint in CHANNEL_TYPES_MAPPING:
        return ChannelOption
    else:
        return TYPE_TO_OPTION_MAPPING.get(hint)
    return None


def _is_param(meta: t.Any) -> bool:
    """Return True if the metadata is a command option parameter object."""
    return isinstance(meta, OptionParams)


def _is_union(hint: t.Any) -> bool:
    """Return True if the type hint is a typing.Union. or Python 3.10's types.UnionType."""
    return t.get_origin(hint) is t.Union or t.get_origin(hint) is types.UnionType


def _is_mentionable_union(hint: t.Any) -> bool:
    """Check if a type hint is a union that represents a MentionableOption.

    Parameters
    ----------
    hint : t.Any
        The type hint to check

    Returns
    -------
    bool
        Whether the type hint is a union that represents a Mentionable option
    """
    if not _is_union(hint):
        return False
    return {arg for arg in t.get_args(hint) if arg is not type(None)} == {xuanqiao.User, xuanqiao.Role}


def _channels_to_channel_types(channels: t.Iterable[type[xuanqiao.PartialChannel]]) -> list[xuanqiao.ChannelType]:
    """Turn a list of channels into a list of channel types.

    Parameters
    ----------
    channels : Iterable[xuanqiao.PartialChannel]
        The channels to parse

    Returns
    -------
    list[xuanqiao.ChannelType]
        The list of channel types
    """
    channel_types: set[xuanqiao.ChannelType] = set()
    for channel in channels:
        types = CHANNEL_TYPES_MAPPING.get(channel)
        if types is None:
            msg = f"Unsupported channel type '{channel.__name__}'\nSupported types: {tuple(CHANNEL_TYPES_MAPPING)}"
            raise TypeError(msg)
        channel_types.update(types)
    return list(channel_types)


def _parse_channel_union_type_hint(hint: t.Any) -> list[xuanqiao.ChannelType]:
    """Turn a union of channel types into a list of channel types.

    E.g. `xuanqiao.GuildTextChannel | xuanqiao.DMChannel` becomes `[xuanqiao.ChannelType.GUILD_TEXT, xuanqiao.ChannelType.DM]`

    Parameters
    ----------
    hint : t.Any
        The type hint to parse

    Returns
    -------
    list[xuanqiao.ChannelType]
        The list of channel types

    Raises
    ------
    TypeError
        The type hint was not a union of channel types
    """
    if not _is_union(hint):
        msg = f"Expected type hint to be 'Union', got '{hint!r}'"
        raise TypeError(msg)
    args = t.get_args(hint)
    if not all(issubclass(arg, xuanqiao.PartialChannel) or arg is type(None) for arg in args):
        msg = f"Union of channels is not uniform: '{hint!r}'"
        raise TypeError(msg)
    return _channels_to_channel_types(arg for arg in args if arg is not type(None))


def parse_command_signature(
    func: t.Callable[t.Concatenate[Context[ClientT], ...], t.Awaitable[None]],
) -> dict[str, CommandOptionBase[t.Any, t.Any, t.Any]]:
    """Parse a command callback function's signature and return a list of options.

    Parameters
    ----------
    func : Callable[Concatenate[Context, P], None]
        The callback function to parse

    Returns
    -------
    dict[str, Option]
        A mapping of the keyword-argument name to the parsed option

    Raises
    ------
    TypeError
        One of the type hints was not of type 'Annotated'
    TypeError
        The type hint had more than 1 metadata item
    TypeError
        Unsupported option type
    TypeError
        The params type does not match the argument type
    TypeError
        One of the union types was not supported
    """
    hints = t.get_type_hints(func, include_extras=True)
    parameters = inspect.signature(func).parameters
    options: dict[str, CommandOptionBase[t.Any, t.Any, t.Any]] = {}
    hints.pop("return", None)
    for arg_name, hint in hints.items():
        if _TypeAliasType is not None and isinstance(hint, _TypeAliasType):
            hint = hint.__value__
        if t.get_origin(hint) is not t.Annotated:
            continue
        if len(hint.__metadata__) != 1:
            continue
        params = hint.__metadata__[0]
        type_ = t.get_args(hint)[0]
        union = None
        is_optional = parameters[arg_name].default is not inspect.Parameter.empty
        if not _is_param(params):
            continue
        if _is_union(type_):
            union = type_
            is_optional = is_optional or type(None) in t.get_args(union)
        opt_type = _get_option_type(type_)
        if opt_type is None:
            msg = f"Unsupported option type: '{type_!r}'"
            raise TypeError(msg)
        if not isinstance(params, OPT_TO_PARAMS_MAPPING[opt_type]):
            msg = f"Expected params object to be of type '{OPT_TO_PARAMS_MAPPING[opt_type].__name__}', got '{type(params).__name__}'"
            raise TypeError(msg)
        if union is not None and any(arg in CHANNEL_TYPES_MAPPING for arg in t.get_args(union)):
            channel_types = _parse_channel_union_type_hint(union)
            options[params.name or arg_name] = ChannelOption._from_params(
                name=params.name or arg_name,
                arg_name=arg_name,
                is_required=not is_optional,
                params=params,
                channel_types=channel_types,
            )
            continue
        if type_ in CHANNEL_TYPES_MAPPING:
            options[params.name or arg_name] = ChannelOption._from_params(
                name=params.name or arg_name,
                arg_name=arg_name,
                is_required=not is_optional,
                params=params,
                channel_types=_channels_to_channel_types([type_]),
            )
            continue
        options[params.name or arg_name] = opt_type._from_params(
            name=params.name or arg_name, arg_name=arg_name, is_required=not is_optional, params=params
        )
    return options


def _hint_to_event(hint: t.Any) -> type[xuanqiao.Event] | None:
    """Convert a type hint to an event type."""
    if isinstance(hint, type) and issubclass(hint, xuanqiao.Event):
        return hint
    if (origin := t.get_origin(hint)) and isinstance(origin, type) and issubclass(origin, xuanqiao.Event):
        return origin
    return None


def parse_event_signature(func: t.Callable[[EventT], t.Awaitable[None]]) -> list[type[EventT]]:
    """Parse an event callback function's signature and return the event type, ignore other type hints."""
    hints = t.get_type_hints(func)
    hints.pop("return", None)
    first = next(iter(hints.values()))
    if _is_union(first):
        events = [event for arg in t.get_args(first) if (event := _hint_to_event(arg)) is not None]
        if not events:
            msg = "Expected event callback to have first argument that inherits from 'xuanqiao.Event'"
            raise TypeError(msg)
        return [t.cast("type[EventT]", event) for event in events]
    if event := _hint_to_event(first):
        return [t.cast("type[EventT]", event)]
    msg = f"Expected event callback to have first argument that inherits from 'xuanqiao.Event', got '{first!r}'"
    raise TypeError(msg)
