# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT
# ruff: noqa: FBT001

"""Special endpoint and component builder protocols."""

from __future__ import annotations

__all__: typing.Sequence[str] = (
    "AutoModActionBuilder",
    "AutoModBlockMemberInteractionActionBuilder",
    "AutoModBlockMessageActionBuilder",
    "AutoModKeywordPresetTriggerBuilder",
    "AutoModKeywordTriggerBuilder",
    "AutoModMemberProfileTriggerBuilder",
    "AutoModMentionSpamTriggerBuilder",
    "AutoModSendAlertMessageActionBuilder",
    "AutoModSpamTriggerBuilder",
    "AutoModTimeoutActionBuilder",
    "AutoModTriggerBuilder",
    "AutocompleteChoiceBuilder",
    "ButtonBuilder",
    "ChannelSelectMenuBuilder",
    "CheckboxComponentBuilder",
    "CheckboxGroupComponentBuilder",
    "CheckboxGroupOptionBuilder",
    "CollapsibleComponentBuilder",
    "CollapsibleItemBuilder",
    "ColorPickerComponentBuilder",
    "CommandBuilder",
    "ComponentBuilder",
    "ContainerComponentBuilder",
    "ContextMenuCommandBuilder",
    "FileComponentBuilder",
    "FileUploadComponentBuilder",
    "InteractionAutocompleteBuilder",
    "InteractionDeferredBuilder",
    "InteractionMessageBuilder",
    "InteractionModalBuilder",
    "InteractionResponseBuilder",
    "InteractiveButtonBuilder",
    "InteractiveMenuActionItemBuilder",
    "LabelComponentBuilder",
    "LinkButtonBuilder",
    "LinkMenuActionItemBuilder",
    "MediaGalleryComponentBuilder",
    "MediaGalleryItemBuilder",
    "MenuActionItemBuilder",
    "MessageActionRowBuilder",
    "ModalActionRowBuilder",
    "OverflowMenuComponentBuilder",
    "OverflowMenuGroupBuilder",
    "PollAnswerBuilder",
    "PollBuilder",
    "RadioGroupComponentBuilder",
    "RadioGroupOptionBuilder",
    "SectionComponentBuilder",
    "SelectMenuBuilder",
    "SelectOptionBuilder",
    "SeparatorComponentBuilder",
    "SlashCommandBuilder",
    "TextDisplayComponentBuilder",
    "TextInputBuilder",
    "TextSelectMenuBuilder",
    "ThumbnailComponentBuilder",
    "TypingIndicator",
)
import abc
import typing

import typing_extensions

from xuanqiao import components as components_
from xuanqiao import polls
from xuanqiao import undefined

if typing.TYPE_CHECKING:
    import types
    from typing import Self

    from xuanqiao._typing_facade import applications
    from xuanqiao._typing_facade import auto_mod
    from xuanqiao._typing_facade import base_interactions
    from xuanqiao._typing_facade import channels
    from xuanqiao._typing_facade import colors
    from xuanqiao._typing_facade import commands
    from xuanqiao._typing_facade import data_binding
    from xuanqiao._typing_facade import embeds_
    from xuanqiao._typing_facade import emojis
    from xuanqiao._typing_facade import entity_factory_
    from xuanqiao._typing_facade import files
    from xuanqiao._typing_facade import guilds
    from xuanqiao._typing_facade import locales
    from xuanqiao._typing_facade import messages
    from xuanqiao._typing_facade import permissions_
    from xuanqiao._typing_facade import rest_api
    from xuanqiao._typing_facade import snowflakes
    from xuanqiao._typing_facade import users
_ParentT_co = typing.TypeVar("_ParentT_co", covariant=True)


class TypingIndicator(abc.ABC):
    """TypingIndicator protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @abc.abstractmethod
    def __await__(self) -> typing.Generator[object, None, None]: ...

    @abc.abstractmethod
    async def __aenter__(self) -> None: ...

    @abc.abstractmethod
    async def __aexit__(
        self,
        exception_type: type[BaseException] | None,
        exception: BaseException | None,
        exception_traceback: types.TracebackType | None,
    ) -> None: ...


class ChannelRepositioner(abc.ABC):
    """ChannelRepositioner protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def guild(self) -> snowflakes.SnowflakeishOr[guilds.PartialGuild]:
        pass

    @abc.abstractmethod
    def set_guild(self, guild: snowflakes.SnowflakeishOr[guilds.PartialGuild]) -> Self:
        pass

    @property
    @abc.abstractmethod
    def reason(self) -> undefined.UndefinedOr[str]:
        pass

    @abc.abstractmethod
    def set_reason(self, reason: undefined.UndefinedOr[str]) -> Self:
        pass

    @property
    @abc.abstractmethod
    def positions(self) -> typing.Sequence[RepositionedChannel]:
        pass

    @abc.abstractmethod
    def set_positions(self, positions: typing.Sequence[RepositionedChannel]) -> Self:
        pass

    @abc.abstractmethod
    def add_reposition_channel(
        self,
        channel: snowflakes.SnowflakeishOr[channels.GuildChannel],
        *,
        position: undefined.UndefinedOr[int] = undefined.UNDEFINED,
        lock_permissions: undefined.UndefinedOr[bool] = undefined.UNDEFINED,
        parent: undefined.UndefinedNoneOr[snowflakes.SnowflakeishOr[channels.GuildCategory]] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def __await__(self) -> typing.Generator[object, None, None]:
        pass


class RepositionedChannel(abc.ABC):
    """RepositionedChannel protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def channel(self) -> snowflakes.SnowflakeishOr[channels.GuildChannel]:
        pass

    @abc.abstractmethod
    def set_channel(self, channel: snowflakes.SnowflakeishOr[channels.GuildChannel]) -> Self:
        pass

    @property
    @abc.abstractmethod
    def position(self) -> undefined.UndefinedOr[int]:
        pass

    @abc.abstractmethod
    def set_position(self, position: undefined.UndefinedOr[int]) -> Self:
        pass

    @property
    @abc.abstractmethod
    def lock_permissions(self) -> undefined.UndefinedOr[bool]:
        pass

    @abc.abstractmethod
    def set_lock_permissions(self, lock: undefined.UndefinedOr[bool]) -> Self:
        pass

    @property
    @abc.abstractmethod
    def parent(self) -> undefined.UndefinedNoneOr[snowflakes.SnowflakeishOr[channels.GuildCategory]]:
        pass

    @abc.abstractmethod
    def set_parent(self, parent: undefined.UndefinedNoneOr[snowflakes.SnowflakeishOr[channels.GuildCategory]]) -> Self:
        pass


class InteractionResponseBuilder(abc.ABC):
    """InteractionResponseBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def type(self) -> int | base_interactions.ResponseType:
        pass

    @abc.abstractmethod
    def build(
        self, entity_factory: entity_factory_.EntityFactory, /
    ) -> tuple[data_binding.JSONObject, typing.Sequence[files.Resource[files.AsyncReader]]]:
        pass


class InteractionDeferredBuilder(InteractionResponseBuilder, abc.ABC):
    """InteractionDeferredBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> base_interactions.DeferredResponseTypesT:
        pass

    @property
    @abc.abstractmethod
    def flags(self) -> undefined.UndefinedType | int | messages.MessageFlag:
        pass

    @abc.abstractmethod
    def set_flags(self, flags: undefined.UndefinedType | int | messages.MessageFlag, /) -> Self:
        pass


class GuildOnboardingPromptOptionBuilder(abc.ABC):
    """GuildOnboardingPromptOptionBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def title(self) -> str:
        pass

    @abc.abstractmethod
    def set_title(self, title: str, /) -> Self:
        pass

    @property
    @abc.abstractmethod
    def role_ids(self) -> snowflakes.SnowflakeishSequence[guilds.Role]:
        pass

    @abc.abstractmethod
    def set_role_ids(self, role_ids: snowflakes.SnowflakeishSequence[guilds.Role], /) -> Self:
        pass

    @property
    @abc.abstractmethod
    def channel_ids(self) -> snowflakes.SnowflakeishSequence[channels.GuildChannel]:
        pass

    @abc.abstractmethod
    def set_channel_ids(self, channel_ids: snowflakes.SnowflakeishSequence[channels.GuildChannel], /) -> Self:
        pass

    @property
    @abc.abstractmethod
    def description(self) -> undefined.UndefinedOr[str]:
        pass

    @abc.abstractmethod
    def set_description(self, title: undefined.UndefinedOr[str], /) -> Self:
        pass

    @property
    @abc.abstractmethod
    def emoji(self) -> undefined.UndefinedOr[snowflakes.Snowflakeish | emojis.Emoji | str]:
        pass

    @abc.abstractmethod
    def set_emoji(self, emoji: undefined.UndefinedOr[snowflakes.Snowflakeish | emojis.Emoji | str], /) -> Self:
        pass

    @abc.abstractmethod
    def build(self) -> data_binding.JSONObject:
        pass


class GuildOnboardingPromptBuilder(abc.ABC):
    """GuildOnboardingPromptBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def id(self) -> undefined.UndefinedOr[snowflakes.SnowflakeishOr[guilds.GuildOnboardingPrompt]]:
        pass

    @abc.abstractmethod
    def set_id(self, id: undefined.UndefinedOr[snowflakes.SnowflakeishOr[guilds.GuildOnboardingPrompt]], /) -> Self:
        pass

    @property
    @abc.abstractmethod
    def title(self) -> str:
        pass

    @abc.abstractmethod
    def set_title(self, title: str, /) -> Self:
        pass

    @property
    @abc.abstractmethod
    def single_select(self) -> bool:
        pass

    @abc.abstractmethod
    def set_single_select(self, single_select: bool, /) -> Self:
        pass

    @property
    @abc.abstractmethod
    def required(self) -> bool:
        pass

    @abc.abstractmethod
    def set_required(self, required: bool, /) -> Self:
        pass

    @property
    @abc.abstractmethod
    def in_onboarding(self) -> bool:
        pass

    @abc.abstractmethod
    def set_in_onboarding(self, in_onboarding: bool, /) -> Self:
        pass

    @property
    @abc.abstractmethod
    def options(self) -> typing.Sequence[GuildOnboardingPromptOptionBuilder]:
        pass

    @abc.abstractmethod
    def set_options(self, options: typing.Sequence[GuildOnboardingPromptOptionBuilder], /) -> Self:
        pass

    @abc.abstractmethod
    def add_option(
        self,
        title: str,
        role_ids: undefined.UndefinedNoneOr[snowflakes.SnowflakeishSequence[guilds.Role]] = undefined.UNDEFINED,
        channel_ids: undefined.UndefinedNoneOr[
            snowflakes.SnowflakeishSequence[channels.GuildChannel]
        ] = undefined.UNDEFINED,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        emoji: undefined.UndefinedOr[snowflakes.Snowflakeish | emojis.Emoji | str] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def build(self) -> data_binding.JSONObject:
        pass


class AutocompleteChoiceBuilder(abc.ABC):
    """AutocompleteChoiceBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def name(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def value(self) -> int | str | float:
        pass

    @abc.abstractmethod
    def set_name(self, name: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_value(self, value: float | str, /) -> Self:
        pass

    @abc.abstractmethod
    def build(self) -> data_binding.JSONObject:
        pass


class InteractionAutocompleteBuilder(InteractionResponseBuilder, abc.ABC):
    """InteractionAutocompleteBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def choices(self) -> typing.Sequence[AutocompleteChoiceBuilder]:
        pass

    @abc.abstractmethod
    def set_choices(self, choices: typing.Sequence[AutocompleteChoiceBuilder], /) -> Self:
        pass


class InteractionMessageBuilder(InteractionResponseBuilder, abc.ABC):
    """InteractionMessageBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> base_interactions.MessageResponseTypesT:
        pass

    @property
    @abc.abstractmethod
    def attachments(self) -> undefined.UndefinedNoneOr[typing.Sequence[files.Resourceish]]:
        pass

    @property
    @abc.abstractmethod
    def components(self) -> undefined.UndefinedNoneOr[typing.Sequence[ComponentBuilder]]:
        pass

    @property
    @abc.abstractmethod
    def embeds(self) -> undefined.UndefinedNoneOr[typing.Sequence[embeds_.Embed]]:
        pass

    @property
    @abc.abstractmethod
    def content(self) -> undefined.UndefinedNoneOr[str]:
        pass

    @property
    @abc.abstractmethod
    def flags(self) -> undefined.UndefinedType | int | messages.MessageFlag:
        pass

    @property
    @abc.abstractmethod
    def is_tts(self) -> undefined.UndefinedOr[bool]:
        pass

    @property
    @abc.abstractmethod
    def mentions_everyone(self) -> undefined.UndefinedOr[bool]:
        pass

    @property
    @abc.abstractmethod
    def role_mentions(self) -> undefined.UndefinedOr[snowflakes.SnowflakeishSequence[guilds.PartialRole] | bool]:
        pass

    @property
    @abc.abstractmethod
    def user_mentions(self) -> undefined.UndefinedOr[snowflakes.SnowflakeishSequence[users.PartialUser] | bool]:
        pass

    @property
    @abc.abstractmethod
    def poll(self) -> undefined.UndefinedOr[PollBuilder]:
        pass

    @abc.abstractmethod
    def clear_attachments(self, /) -> Self:
        pass

    @abc.abstractmethod
    def add_attachment(self, attachment: files.Resourceish, /) -> Self:
        pass

    @abc.abstractmethod
    def add_component(self, component: ComponentBuilder, /) -> Self:
        pass

    @abc.abstractmethod
    def clear_components(self, /) -> Self:
        pass

    @abc.abstractmethod
    def add_embed(self, embed: embeds_.Embed, /) -> Self:
        pass

    @abc.abstractmethod
    def clear_embeds(self, /) -> Self:
        pass

    @abc.abstractmethod
    def set_content(self, content: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_flags(self, flags: undefined.UndefinedType | int | messages.MessageFlag, /) -> Self:
        pass

    @abc.abstractmethod
    def set_tts(self, tts: undefined.UndefinedOr[bool], /) -> Self:
        pass

    @abc.abstractmethod
    def set_mentions_everyone(self, mentions: undefined.UndefinedOr[bool] = undefined.UNDEFINED, /) -> Self:
        pass

    @abc.abstractmethod
    def set_role_mentions(
        self,
        mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[guilds.PartialRole] | bool
        ] = undefined.UNDEFINED,
        /,
    ) -> Self:
        pass

    @abc.abstractmethod
    def set_user_mentions(
        self,
        mentions: undefined.UndefinedOr[
            snowflakes.SnowflakeishSequence[users.PartialUser] | bool
        ] = undefined.UNDEFINED,
        /,
    ) -> Self:
        pass

    @abc.abstractmethod
    def set_poll(self, poll: undefined.UndefinedOr[PollBuilder], /) -> Self:
        pass


class InteractionModalBuilder(InteractionResponseBuilder, abc.ABC):
    """InteractionModalBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[base_interactions.ResponseType.MODAL]:
        pass

    @property
    @abc.abstractmethod
    def title(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def custom_id(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def components(self) -> undefined.UndefinedOr[typing.Sequence[ComponentBuilder]]:
        pass

    @abc.abstractmethod
    def set_title(self, title: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_custom_id(self, custom_id: str, /) -> Self:
        pass

    @abc.abstractmethod
    def add_component(self, component: ComponentBuilder, /) -> Self:
        pass


class CommandBuilder(abc.ABC):
    """CommandBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def name(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def type(self) -> commands.CommandType:
        pass

    @property
    @abc.abstractmethod
    def id(self) -> undefined.UndefinedOr[snowflakes.Snowflake]:
        pass

    @property
    @abc.abstractmethod
    def default_member_permissions(self) -> undefined.UndefinedType | permissions_.Permissions | int:
        pass

    @property
    @abc.abstractmethod
    def is_nsfw(self) -> undefined.UndefinedOr[bool]:
        pass

    @property
    @abc.abstractmethod
    def name_localizations(self) -> typing.Mapping[locales.Locale | str, str]:
        pass

    @property
    @abc.abstractmethod
    def integration_types(self) -> undefined.UndefinedOr[typing.Sequence[applications.ApplicationIntegrationType]]:
        pass

    @property
    @abc.abstractmethod
    def context_types(self) -> undefined.UndefinedOr[typing.Sequence[applications.ApplicationContextType]]:
        pass

    @abc.abstractmethod
    def set_name(self, name: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_id(self, id_: undefined.UndefinedOr[snowflakes.Snowflakeish], /) -> Self:
        pass

    @abc.abstractmethod
    def set_default_member_permissions(
        self, default_member_permissions: undefined.UndefinedType | int | permissions_.Permissions, /
    ) -> Self:
        pass

    @abc.abstractmethod
    def set_is_nsfw(self, state: undefined.UndefinedOr[bool], /) -> Self:
        pass

    @abc.abstractmethod
    def set_name_localizations(self, name_localizations: typing.Mapping[locales.Locale | str, str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_integration_types(
        self, integration_types: undefined.UndefinedOr[typing.Sequence[applications.ApplicationIntegrationType]]
    ) -> Self:
        pass

    @abc.abstractmethod
    def set_context_types(
        self, context_types: undefined.UndefinedOr[typing.Sequence[applications.ApplicationContextType]]
    ) -> Self:
        pass

    @abc.abstractmethod
    def build(self, entity_factory: entity_factory_.EntityFactory, /) -> data_binding.JSONObject:
        pass

    @abc.abstractmethod
    async def create(
        self,
        rest: rest_api.RESTClient,
        application: snowflakes.SnowflakeishOr[guilds.PartialApplication],
        /,
        *,
        guild: undefined.UndefinedOr[snowflakes.SnowflakeishOr[guilds.PartialGuild]] = undefined.UNDEFINED,
    ) -> commands.PartialCommand:
        pass


class SlashCommandBuilder(CommandBuilder):
    """SlashCommandBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def description(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def description_localizations(self) -> typing.Mapping[locales.Locale | str, str]:
        pass

    @property
    @abc.abstractmethod
    def options(self) -> typing.Sequence[commands.CommandOption]:
        pass

    @abc.abstractmethod
    def set_description(self, description: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_description_localizations(
        self, description_localizations: typing.Mapping[locales.Locale | str, str], /
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_option(self, option: commands.CommandOption) -> Self:
        pass

    @abc.abstractmethod
    @typing_extensions.override
    async def create(
        self,
        rest: rest_api.RESTClient,
        application: snowflakes.SnowflakeishOr[guilds.PartialApplication],
        /,
        *,
        guild: undefined.UndefinedOr[snowflakes.SnowflakeishOr[guilds.PartialGuild]] = undefined.UNDEFINED,
    ) -> commands.SlashCommand:
        pass


class ContextMenuCommandBuilder(CommandBuilder):
    """ContextMenuCommandBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @abc.abstractmethod
    @typing_extensions.override
    async def create(
        self,
        rest: rest_api.RESTClient,
        application: snowflakes.SnowflakeishOr[guilds.PartialApplication],
        /,
        *,
        guild: undefined.UndefinedOr[snowflakes.SnowflakeishOr[guilds.PartialGuild]] = undefined.UNDEFINED,
    ) -> commands.ContextMenuCommand:
        pass


class ComponentBuilder(abc.ABC):
    """ComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def type(self) -> int | components_.ComponentType:
        pass

    @property
    @abc.abstractmethod
    def id(self) -> undefined.UndefinedOr[int]:
        pass

    @abc.abstractmethod
    def build(self) -> tuple[data_binding.JSONObject, typing.Sequence[files.Resource[files.AsyncReader]]]:
        pass


class ButtonBuilder(ComponentBuilder, abc.ABC):
    """ButtonBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.BUTTON]:
        pass

    @property
    @abc.abstractmethod
    def style(self) -> components_.ButtonStyle | int:
        pass

    @property
    @abc.abstractmethod
    def emoji(self) -> snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType:
        pass

    @property
    @abc.abstractmethod
    def label(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def is_disabled(self) -> bool:
        pass

    @abc.abstractmethod
    def set_emoji(self, emoji: snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType, /) -> Self:
        pass

    @abc.abstractmethod
    def set_label(self, label: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_is_disabled(self, state: bool, /) -> Self:
        pass


class LinkButtonBuilder(ButtonBuilder, abc.ABC):
    """LinkButtonBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def url(self) -> str:
        pass


class PremiumButtonBuilder(ButtonBuilder, abc.ABC):
    """PremiumButtonBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def sku_id(self) -> int:
        pass


class InteractiveButtonBuilder(ButtonBuilder, abc.ABC):
    """InteractiveButtonBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def custom_id(self) -> str:
        pass

    @abc.abstractmethod
    def set_custom_id(self, custom_id: str, /) -> Self:
        pass


class MenuActionItemBuilder(ComponentBuilder, abc.ABC):
    """MenuActionItemBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.MENU_ACTION_ITEM]:
        pass

    @property
    @abc.abstractmethod
    def label(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def description(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def emoji(self) -> snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType:
        pass

    @property
    @abc.abstractmethod
    def is_disabled(self) -> bool:
        pass

    @abc.abstractmethod
    def set_label(self, label: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_description(self, description: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_emoji(self, emoji: snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType, /) -> Self:
        pass

    @abc.abstractmethod
    def set_is_disabled(self, state: bool, /) -> Self:
        pass


class InteractiveMenuActionItemBuilder(MenuActionItemBuilder, abc.ABC):
    """InteractiveMenuActionItemBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def style(self) -> components_.MenuActionItemStyle | int:
        pass

    @property
    @abc.abstractmethod
    def custom_id(self) -> str:
        pass

    @abc.abstractmethod
    def set_style(self, style: components_.MenuActionItemStyle | int, /) -> Self:
        pass

    @abc.abstractmethod
    def set_custom_id(self, custom_id: str, /) -> Self:
        pass


class LinkMenuActionItemBuilder(MenuActionItemBuilder, abc.ABC):
    """LinkMenuActionItemBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def url(self) -> str:
        pass

    @abc.abstractmethod
    def set_url(self, url: str, /) -> Self:
        pass


class OverflowMenuGroupBuilder(abc.ABC):
    """OverflowMenuGroupBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def label(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def components(self) -> typing.Sequence[MenuActionItemBuilder]:
        pass

    @abc.abstractmethod
    def set_label(self, label: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def add_component(self, component: MenuActionItemBuilder, /) -> Self:
        pass

    @abc.abstractmethod
    def add_interactive_item(
        self,
        style: components_.MenuActionItemStyle | int,
        custom_id: str,
        label: str,
        /,
        *,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        emoji: snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType = undefined.UNDEFINED,
        is_disabled: bool = False,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_link_item(
        self,
        label: str,
        url: str,
        /,
        *,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        emoji: snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType = undefined.UNDEFINED,
        is_disabled: bool = False,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def build(self) -> data_binding.JSONObject:
        pass


class OverflowMenuComponentBuilder(ComponentBuilder, abc.ABC):
    """OverflowMenuComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.OVERFLOW_MENU]:
        pass

    @property
    @abc.abstractmethod
    def groups(self) -> typing.Sequence[OverflowMenuGroupBuilder]:
        pass

    @abc.abstractmethod
    def add_component(self, group: OverflowMenuGroupBuilder, /) -> Self:
        pass

    @abc.abstractmethod
    def add_group(self, label: undefined.UndefinedOr[str] = undefined.UNDEFINED) -> OverflowMenuGroupBuilder:
        pass


class SelectOptionBuilder(abc.ABC):
    """SelectOptionBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def label(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def value(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def description(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def emoji(self) -> snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType:
        pass

    @property
    @abc.abstractmethod
    def is_default(self) -> bool:
        pass

    @abc.abstractmethod
    def set_label(self, label: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_value(self, value: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_description(self, value: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_emoji(self, emoji: snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType, /) -> Self:
        pass

    @abc.abstractmethod
    def set_is_default(self, state: bool, /) -> Self:
        pass

    @abc.abstractmethod
    def build(self) -> data_binding.JSONObject:
        pass


class SelectMenuBuilder(ComponentBuilder, abc.ABC):
    """SelectMenuBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def custom_id(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def is_disabled(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def placeholder(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def min_values(self) -> int:
        pass

    @property
    @abc.abstractmethod
    def max_values(self) -> int:
        pass

    @property
    @abc.abstractmethod
    def is_required(self) -> undefined.UndefinedOr[bool]:
        pass

    @property
    @abc.abstractmethod
    def default_values(self) -> typing.Sequence[components_.SelectDefaultValue]:
        pass

    @abc.abstractmethod
    def add_default_value(
        self, id: snowflakes.Snowflakeish, type_: components_.SelectDefaultValueType | str, /
    ) -> Self:
        pass

    @abc.abstractmethod
    def set_is_required(self, required: undefined.UndefinedOr[bool], /) -> Self:
        pass

    @abc.abstractmethod
    def set_custom_id(self, custom_id: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_is_disabled(self, state: bool, /) -> Self:
        pass

    @abc.abstractmethod
    def set_placeholder(self, value: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_min_values(self, value: int, /) -> Self:
        pass

    @abc.abstractmethod
    def set_max_values(self, value: int, /) -> Self:
        pass


class TextSelectMenuBuilder(SelectMenuBuilder, abc.ABC, typing.Generic[_ParentT_co]):
    """TextSelectMenuBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def parent(self) -> _ParentT_co:
        pass

    @property
    @abc.abstractmethod
    def options(self) -> typing.Sequence[SelectOptionBuilder]:
        pass

    @abc.abstractmethod
    def add_option(
        self,
        label: str,
        value: str,
        /,
        *,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        emoji: snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType = undefined.UNDEFINED,
        is_default: bool = False,
    ) -> Self:
        pass


class ChannelSelectMenuBuilder(SelectMenuBuilder, abc.ABC):
    """ChannelSelectMenuBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def channel_types(self) -> typing.Sequence[channels.ChannelType]:
        pass

    @abc.abstractmethod
    def set_channel_types(self, value: typing.Sequence[channels.ChannelType], /) -> Self:
        pass


class TextInputBuilder(ComponentBuilder, abc.ABC):
    """TextInputBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.TEXT_INPUT]:
        pass

    @property
    @abc.abstractmethod
    def custom_id(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def label(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def style(self) -> components_.TextInputStyle:
        pass

    @property
    @abc.abstractmethod
    def placeholder(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def value(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def is_required(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def min_length(self) -> int:
        pass

    @property
    @abc.abstractmethod
    def max_length(self) -> int:
        pass

    @abc.abstractmethod
    def set_style(self, style: components_.TextInputStyle | int, /) -> Self:
        pass

    @abc.abstractmethod
    def set_custom_id(self, custom_id: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_label(self, label: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_placeholder(self, placeholder: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_value(self, value: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_required(self, required: bool, /) -> Self:
        pass

    @abc.abstractmethod
    def set_min_length(self, min_length: int, /) -> Self:
        pass

    @abc.abstractmethod
    def set_max_length(self, max_length: int, /) -> Self:
        pass


class MessageActionRowBuilder(ComponentBuilder, abc.ABC):
    """MessageActionRowBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.ACTION_ROW]:
        pass

    @property
    @abc.abstractmethod
    def components(self) -> typing.Sequence[MessageActionRowBuilderComponentsT]:
        pass

    @abc.abstractmethod
    def add_component(self, component: MessageActionRowBuilderComponentsT, /) -> Self:
        pass

    @abc.abstractmethod
    def add_interactive_button(
        self,
        style: components_.InteractiveButtonTypesT,
        custom_id: str,
        /,
        *,
        emoji: snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType = undefined.UNDEFINED,
        label: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        is_disabled: bool = False,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_link_button(
        self,
        url: str,
        /,
        *,
        emoji: snowflakes.Snowflakeish | emojis.Emoji | str | undefined.UndefinedType = undefined.UNDEFINED,
        label: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        is_disabled: bool = False,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_premium_button(self, sku_id: int, /, *, id: undefined.UndefinedOr[int] = undefined.UNDEFINED) -> Self:
        pass

    @abc.abstractmethod
    def add_select_menu(
        self,
        type_: components_.ComponentType | int,
        custom_id: str,
        /,
        *,
        placeholder: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        min_values: int = 0,
        max_values: int = 1,
        is_disabled: bool = False,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_channel_menu(
        self,
        custom_id: str,
        /,
        *,
        channel_types: typing.Sequence[channels.ChannelType] = (),
        placeholder: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        min_values: int = 0,
        max_values: int = 1,
        is_disabled: bool = False,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_text_menu(
        self,
        custom_id: str,
        /,
        *,
        placeholder: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        min_values: int = 0,
        max_values: int = 1,
        is_disabled: bool = False,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> TextSelectMenuBuilder[Self]:
        pass


class ModalActionRowBuilder(ComponentBuilder, abc.ABC):
    """ModalActionRowBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.ACTION_ROW]:
        pass

    @property
    @abc.abstractmethod
    def components(self) -> typing.Sequence[ModalActionRowBuilderComponentsT]:
        pass

    @abc.abstractmethod
    def add_component(self, component: ModalActionRowBuilderComponentsT, /) -> Self:
        pass

    @abc.abstractmethod
    def add_text_input(
        self,
        custom_id: str,
        label: str,
        /,
        *,
        style: components_.TextInputStyle = components_.TextInputStyle.SHORT,
        placeholder: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        value: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        required: bool = True,
        min_length: int = 0,
        max_length: int = 4000,
    ) -> Self:
        pass


class SectionComponentBuilder(ComponentBuilder, abc.ABC):
    """SectionComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.SECTION]:
        pass

    @property
    @abc.abstractmethod
    def components(self) -> typing.Sequence[SectionBuilderComponentsT]:
        pass

    @property
    @abc.abstractmethod
    def accessory(self) -> SectionBuilderAccessoriesT:
        pass

    @abc.abstractmethod
    def add_component(self, component: SectionBuilderComponentsT) -> Self:
        pass

    @abc.abstractmethod
    def add_text_display(self, content: str, *, id: undefined.UndefinedOr[int] = undefined.UNDEFINED) -> Self:
        pass


class TextDisplayComponentBuilder(ComponentBuilder, abc.ABC):
    """TextDisplayComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.TEXT_DISPLAY]:
        pass

    @property
    @abc.abstractmethod
    def content(self) -> str:
        pass


class ThumbnailComponentBuilder(ComponentBuilder, abc.ABC):
    """ThumbnailComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.THUMBNAIL]:
        pass

    @property
    @abc.abstractmethod
    def media(self) -> files.Resourceish:
        pass

    @property
    @abc.abstractmethod
    def description(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def is_spoiler(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def size(self) -> undefined.UndefinedOr[components_.ThumbnailSize | int]:
        pass

    @abc.abstractmethod
    def set_size(self, size: undefined.UndefinedOr[components_.ThumbnailSize | int], /) -> Self:
        pass


class MediaGalleryComponentBuilder(ComponentBuilder, abc.ABC):
    """MediaGalleryComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.MEDIA_GALLERY]:
        pass

    @property
    @abc.abstractmethod
    def items(self) -> typing.Sequence[MediaGalleryItemBuilder]:
        pass

    @abc.abstractmethod
    def add_item(self, item: MediaGalleryItemBuilder) -> Self:
        pass

    @abc.abstractmethod
    def add_media_gallery_item(
        self,
        media: files.Resourceish,
        *,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        spoiler: bool = False,
    ) -> Self:
        pass


class MediaGalleryItemBuilder(abc.ABC):
    """MediaGalleryItemBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def media(self) -> files.Resourceish:
        pass

    @property
    @abc.abstractmethod
    def description(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def is_spoiler(self) -> bool:
        pass

    @abc.abstractmethod
    def build(self) -> tuple[data_binding.JSONObject, typing.Sequence[files.Resource[files.AsyncReader]]]:
        pass


class SeparatorComponentBuilder(ComponentBuilder, abc.ABC):
    """SeparatorComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.SEPARATOR]:
        pass

    @property
    @abc.abstractmethod
    def spacing(self) -> undefined.UndefinedOr[components_.SpacingType]:
        pass

    @property
    @abc.abstractmethod
    def divider(self) -> undefined.UndefinedOr[bool]:
        pass


class FileComponentBuilder(ComponentBuilder, abc.ABC):
    """FileComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.FILE]:
        pass

    @property
    @abc.abstractmethod
    def file(self) -> files.Resourceish:
        pass

    @property
    @abc.abstractmethod
    def is_spoiler(self) -> bool:
        pass


class ContainerComponentBuilder(ComponentBuilder, abc.ABC):
    """ContainerComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.CONTAINER]:
        pass

    @property
    @abc.abstractmethod
    def accent_color(self) -> undefined.UndefinedOr[colors.Color]:
        pass

    @property
    @abc.abstractmethod
    def is_spoiler(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def components(self) -> typing.Sequence[ContainerBuilderComponentsT]:
        pass

    @abc.abstractmethod
    def add_component(self, component: ContainerBuilderComponentsT) -> Self:
        pass

    @abc.abstractmethod
    def add_action_row(
        self,
        components: typing.Sequence[MessageActionRowBuilderComponentsT],
        *,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_text_display(self, content: str, *, id: undefined.UndefinedOr[int] = undefined.UNDEFINED) -> Self:
        pass

    @abc.abstractmethod
    def add_media_gallery(
        self, items: typing.Sequence[MediaGalleryItemBuilder], *, id: undefined.UndefinedOr[int] = undefined.UNDEFINED
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_separator(
        self,
        *,
        spacing: components_.SpacingType = components_.SpacingType.SMALL,
        divider: bool = False,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_file(
        self, file: files.Resourceish, *, spoiler: bool = False, id: undefined.UndefinedOr[int] = undefined.UNDEFINED
    ) -> Self:
        pass


class CollapsibleItemBuilder(abc.ABC):
    """CollapsibleItemBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def label(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def description(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def is_expanded(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def components(self) -> typing.Sequence[CollapsibleItemBuilderComponentsT]:
        pass

    @abc.abstractmethod
    def set_label(self, label: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_description(self, description: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_expanded(self, expanded: bool, /) -> Self:
        pass

    @abc.abstractmethod
    def add_component(self, component: CollapsibleItemBuilderComponentsT, /) -> Self:
        pass

    @abc.abstractmethod
    def add_action_row(
        self,
        components: typing.Sequence[MessageActionRowBuilderComponentsT],
        *,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_text_display(self, content: str, *, id: undefined.UndefinedOr[int] = undefined.UNDEFINED) -> Self:
        pass

    @abc.abstractmethod
    def add_media_gallery(
        self, items: typing.Sequence[MediaGalleryItemBuilder], *, id: undefined.UndefinedOr[int] = undefined.UNDEFINED
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_separator(
        self,
        *,
        spacing: components_.SpacingType = components_.SpacingType.SMALL,
        divider: bool = False,
        id: undefined.UndefinedOr[int] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_file(
        self, file: files.Resourceish, *, spoiler: bool = False, id: undefined.UndefinedOr[int] = undefined.UNDEFINED
    ) -> Self:
        pass

    @abc.abstractmethod
    def build(self) -> tuple[data_binding.JSONObject, typing.Sequence[files.Resource[files.AsyncReader]]]:
        pass


class CollapsibleComponentBuilder(ComponentBuilder, abc.ABC):
    """CollapsibleComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.COLLAPSIBLE]:
        pass

    @property
    @abc.abstractmethod
    def items(self) -> typing.Sequence[CollapsibleItemBuilder]:
        pass

    @abc.abstractmethod
    def add_item(self, item: CollapsibleItemBuilder, /) -> Self:
        pass

    @abc.abstractmethod
    def add_collapsible_item(
        self,
        label: str,
        components: typing.Sequence[CollapsibleItemBuilderComponentsT] = (),
        /,
        *,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        expanded: bool = False,
    ) -> Self:
        pass


class LabelComponentBuilder(ComponentBuilder, abc.ABC):
    """LabelComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.LABEL]:
        pass

    @property
    @abc.abstractmethod
    def label(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def description(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def component(self) -> LabelBuilderComponentsT:
        pass

    @abc.abstractmethod
    def set_label(self, label: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_description(self, description: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_component(self, component: LabelBuilderComponentsT, /) -> Self:
        pass


class FileUploadComponentBuilder(ComponentBuilder, abc.ABC):
    """FileUploadComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.FILE_UPLOAD]:
        pass

    @property
    @abc.abstractmethod
    def custom_id(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def min_values(self) -> int:
        pass

    @property
    @abc.abstractmethod
    def max_values(self) -> int:
        pass

    @property
    @abc.abstractmethod
    def is_required(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def file_types(self) -> typing.Sequence[str]:
        pass

    @abc.abstractmethod
    def set_custom_id(self, custom_id: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_min_values(self, value: int, /) -> Self:
        pass

    @abc.abstractmethod
    def set_max_values(self, value: int, /) -> Self:
        pass

    @abc.abstractmethod
    def set_required(self, required: bool, /) -> Self:
        pass

    @abc.abstractmethod
    def set_file_types(self, value: typing.Sequence[str], /) -> Self:
        pass


class RadioGroupOptionBuilder(abc.ABC):
    """RadioGroupOptionBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def label(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def value(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def description(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def is_default(self) -> bool:
        pass

    @abc.abstractmethod
    def set_label(self, label: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_value(self, value: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_description(self, description: undefined.UndefinedOr[str], /) -> Self:
        pass

    @abc.abstractmethod
    def set_is_default(self, state: bool, /) -> Self:
        pass

    @abc.abstractmethod
    def build(self) -> data_binding.JSONObject:
        pass


class RadioGroupComponentBuilder(ComponentBuilder, abc.ABC):
    """RadioGroupComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.RADIO_GROUP]:
        pass

    @property
    @abc.abstractmethod
    def custom_id(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def options(self) -> typing.Sequence[RadioGroupOptionBuilder]:
        pass

    @property
    @abc.abstractmethod
    def is_required(self) -> bool:
        pass

    @abc.abstractmethod
    def set_custom_id(self, custom_id: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_required(self, required: bool, /) -> Self:
        pass

    @abc.abstractmethod
    def add_option(
        self,
        label: str,
        value: str,
        /,
        *,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        is_default: bool = False,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_raw_option(self, option: RadioGroupOptionBuilder, /) -> Self:
        pass


class CheckboxGroupOptionBuilder(RadioGroupOptionBuilder, abc.ABC):
    """CheckboxGroupOptionBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()


class CheckboxGroupComponentBuilder(ComponentBuilder, abc.ABC):
    """CheckboxGroupComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.CHECKBOX_GROUP]:
        pass

    @property
    @abc.abstractmethod
    def custom_id(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def options(self) -> typing.Sequence[CheckboxGroupOptionBuilder]:
        pass

    @property
    @abc.abstractmethod
    def min_values(self) -> int:
        pass

    @property
    @abc.abstractmethod
    def max_values(self) -> undefined.UndefinedOr[int]:
        pass

    @property
    @abc.abstractmethod
    def is_required(self) -> bool:
        pass

    @abc.abstractmethod
    def set_custom_id(self, custom_id: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_min_values(self, value: int, /) -> Self:
        pass

    @abc.abstractmethod
    def set_max_values(self, value: undefined.UndefinedOr[int], /) -> Self:
        pass

    @abc.abstractmethod
    def set_required(self, required: bool, /) -> Self:
        pass

    @abc.abstractmethod
    def add_option(
        self,
        label: str,
        value: str,
        /,
        *,
        description: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        is_default: bool = False,
    ) -> Self:
        pass

    @abc.abstractmethod
    def add_raw_option(self, option: CheckboxGroupOptionBuilder, /) -> Self:
        pass


class CheckboxComponentBuilder(ComponentBuilder, abc.ABC):
    """CheckboxComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.CHECKBOX]:
        pass

    @property
    @abc.abstractmethod
    def custom_id(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def is_default(self) -> bool:
        pass

    @abc.abstractmethod
    def set_custom_id(self, custom_id: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_is_default(self, state: bool, /) -> Self:
        pass


class ColorPickerComponentBuilder(ComponentBuilder, abc.ABC):
    """ColorPickerComponentBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[components_.ComponentType.COLOR_PICKER]:
        pass

    @property
    @abc.abstractmethod
    def custom_id(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def is_required(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def default(self) -> undefined.UndefinedOr[int]:
        pass

    @abc.abstractmethod
    def set_custom_id(self, custom_id: str, /) -> Self:
        pass

    @abc.abstractmethod
    def set_required(self, required: bool, /) -> Self:
        pass

    @abc.abstractmethod
    def set_default(self, default: undefined.UndefinedOr[int], /) -> Self:
        pass


class PollBuilder(abc.ABC):
    """PollBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def question_text(self) -> str:
        pass

    @property
    @abc.abstractmethod
    def answers(self) -> typing.Sequence[PollAnswerBuilder]:
        pass

    @property
    @abc.abstractmethod
    def duration(self) -> undefined.UndefinedOr[int]:
        pass

    @property
    @abc.abstractmethod
    def allow_multiselect(self) -> bool:
        pass

    @property
    @abc.abstractmethod
    def layout_type(self) -> undefined.UndefinedOr[polls.PollLayoutType]:
        pass

    @abc.abstractmethod
    def add_answer(
        self,
        *,
        text: undefined.UndefinedOr[str] = undefined.UNDEFINED,
        emoji: undefined.UndefinedOr[emojis.Emoji] = undefined.UNDEFINED,
    ) -> Self:
        pass

    @abc.abstractmethod
    def build(self) -> data_binding.JSONObject:
        pass


class PollAnswerBuilder(abc.ABC):
    """PollAnswerBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def text(self) -> undefined.UndefinedOr[str]:
        pass

    @property
    @abc.abstractmethod
    def emoji(self) -> undefined.UndefinedOr[emojis.Emoji]:
        pass

    @abc.abstractmethod
    def build(self) -> data_binding.JSONObject:
        pass


if typing.TYPE_CHECKING:
    MessageActionRowBuilderComponentsT = ButtonBuilder | SelectMenuBuilder | OverflowMenuComponentBuilder
    ModalActionRowBuilderComponentsT = TextInputBuilder
    LabelBuilderComponentsT = (
        TextInputBuilder
        | SelectMenuBuilder
        | ChannelSelectMenuBuilder
        | FileUploadComponentBuilder
        | RadioGroupComponentBuilder
        | CheckboxGroupComponentBuilder
        | CheckboxComponentBuilder
        | ColorPickerComponentBuilder
    )
    ModalTopLevelBuilderComponentsT = LabelComponentBuilder | ModalActionRowBuilder | TextDisplayComponentBuilder
    ContainerBuilderComponentsT = (
        MessageActionRowBuilder
        | TextDisplayComponentBuilder
        | SectionComponentBuilder
        | MediaGalleryComponentBuilder
        | SeparatorComponentBuilder
        | FileComponentBuilder
        | CollapsibleComponentBuilder
    )
    CollapsibleItemBuilderComponentsT = (
        MessageActionRowBuilder
        | SectionComponentBuilder
        | TextDisplayComponentBuilder
        | MediaGalleryComponentBuilder
        | SeparatorComponentBuilder
        | FileComponentBuilder
    )
    SectionBuilderAccessoriesT = ButtonBuilder | ThumbnailComponentBuilder | OverflowMenuComponentBuilder
    SectionBuilderComponentsT = TextDisplayComponentBuilder


class AutoModActionBuilder(abc.ABC):
    """AutoModActionBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def type(self) -> auto_mod.AutoModActionType:
        pass

    @abc.abstractmethod
    def build(self) -> data_binding.JSONObject:
        pass


class AutoModBlockMessageActionBuilder(AutoModActionBuilder, abc.ABC):
    """AutoModBlockMessageActionBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[auto_mod.AutoModActionType.BLOCK_MESSAGE]: ...

    @property
    @abc.abstractmethod
    def custom_message(self) -> str | None:
        pass


class AutoModSendAlertMessageActionBuilder(AutoModActionBuilder, abc.ABC):
    """AutoModSendAlertMessageActionBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[auto_mod.AutoModActionType.SEND_ALERT_MESSAGE]: ...

    @property
    @abc.abstractmethod
    def channel_id(self) -> snowflakes.Snowflake:
        pass


class AutoModTimeoutActionBuilder(AutoModActionBuilder, abc.ABC):
    """AutoModTimeoutActionBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[auto_mod.AutoModActionType.TIMEOUT]: ...

    @property
    @abc.abstractmethod
    def duration_seconds(self) -> int:
        pass


class AutoModBlockMemberInteractionActionBuilder(AutoModActionBuilder, abc.ABC):
    """AutoModBlockMemberInteractionActionBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[auto_mod.AutoModActionType.BLOCK_MEMBER_INTERACTION]: ...


class AutoModTriggerBuilder(abc.ABC):
    """AutoModTriggerBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    def type(self) -> auto_mod.AutoModTriggerType:
        pass

    @abc.abstractmethod
    def build(self) -> data_binding.JSONObject:
        pass


class AutoModKeywordTriggerBuilder(AutoModTriggerBuilder, abc.ABC):
    """AutoModKeywordTriggerBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[auto_mod.AutoModTriggerType.KEYWORD]: ...

    @property
    @abc.abstractmethod
    def keyword_filter(self) -> typing.Sequence[str]:
        pass

    @property
    @abc.abstractmethod
    def regex_patterns(self) -> typing.Sequence[str]:
        pass

    @property
    @abc.abstractmethod
    def allow_list(self) -> typing.Sequence[str]:
        pass


class AutoModSpamTriggerBuilder(AutoModTriggerBuilder, abc.ABC):
    """AutoModSpamTriggerBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[auto_mod.AutoModTriggerType.SPAM]: ...


class AutoModKeywordPresetTriggerBuilder(AutoModTriggerBuilder, abc.ABC):
    """AutoModKeywordPresetTriggerBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[auto_mod.AutoModTriggerType.KEYWORD_PRESET]: ...

    @property
    @abc.abstractmethod
    def presets(self) -> typing.Sequence[auto_mod.AutoModKeywordPresetType]:
        pass

    @property
    @abc.abstractmethod
    def allow_list(self) -> typing.Sequence[str]:
        pass


class AutoModMentionSpamTriggerBuilder(AutoModTriggerBuilder, abc.ABC):
    """AutoModMentionSpamTriggerBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[auto_mod.AutoModTriggerType.MENTION_SPAM]: ...

    @property
    @abc.abstractmethod
    def mention_total_limit(self) -> int:
        pass

    @property
    @abc.abstractmethod
    def mention_raid_protection_enabled(self) -> bool:
        pass


class AutoModMemberProfileTriggerBuilder(AutoModTriggerBuilder, abc.ABC):
    """AutoModMemberProfileTriggerBuilder protocol definition."""

    __slots__: typing.Sequence[str] = ()

    @property
    @abc.abstractmethod
    @typing_extensions.override
    def type(self) -> typing.Literal[auto_mod.AutoModTriggerType.MEMBER_PROFILE]: ...

    @property
    @abc.abstractmethod
    def keyword_filter(self) -> typing.Sequence[str]:
        pass

    @property
    @abc.abstractmethod
    def regex_patterns(self) -> typing.Sequence[str]:
        pass

    @property
    @abc.abstractmethod
    def allow_list(self) -> typing.Sequence[str]:
        pass
