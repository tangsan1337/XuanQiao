# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: abc.command."""

from __future__ import annotations

import abc
import asyncio
import typing as t

import attr

import xuanqiao
from xuanqiao.command.abc.concurrency_limiting import ConcurrencyLimiterProto
from xuanqiao.command.abc.concurrency_limiting import HasConcurrencyLimiter
from xuanqiao.command.abc.error_handler import HasErrorHandler
from xuanqiao.command.abc.hookable import Hookable
from xuanqiao.command.abc.hookable import HookResult
from xuanqiao.command.abc.limiter import LimiterProto
from xuanqiao.command.abc.option import OptionBase
from xuanqiao.command.context import AutodeferMode
from xuanqiao.command.errors import GlobalCommandPublishFailedError
from xuanqiao.command.errors import MaxConcurrencyReachedError
from xuanqiao.command.internal.types import BuilderT
from xuanqiao.command.internal.types import ClientT
from xuanqiao.command.internal.types import CommandCallbackT
from xuanqiao.command.internal.types import ErrorHandlerCallbackT
from xuanqiao.command.internal.types import HookT
from xuanqiao.command.internal.types import PostHookT
from xuanqiao.command.internal.types import ResponseBuilderT
from xuanqiao.command.locale import CommandLocaleRequest

if t.TYPE_CHECKING:
    import typing_extensions as te

    from xuanqiao.command.abc.plugin import PluginBase
    from xuanqiao.command.context.base import Context


class CommandProto(t.Protocol):
    """A protocol for any command-like object. This includes commands, groups, subgroups, and subcommands."""

    name: str
    "The name of the command."
    name_localizations: t.Mapping[xuanqiao.Locale, str]
    "The name of the command in different locales."

    @property
    @abc.abstractmethod
    def command_type(self) -> xuanqiao.CommandType:
        """The type of command this object represents."""

    @property
    @abc.abstractmethod
    def qualified_name(self) -> t.Sequence[str]:
        """The fully qualified name of this command."""

    @property
    @abc.abstractmethod
    def display_name(self) -> str:
        """The display name of this command. This is what is shown in the Discord client.

        !!! note
            Slash commands can also be mentioned, see [SlashCommand.make_mention][xuanqiao.command.command.SlashCommand.make_mention].
        """


class CallableCommandProto(CommandProto, t.Protocol[ClientT]):
    """A protocol for any command-like object that can be called directly.

    This includes commands and subcommands, but not groups or subgroups.
    """

    name: str
    "The name of the command."
    name_localizations: t.Mapping[xuanqiao.Locale, str]
    "The name of the command in different locales."
    callback: CommandCallbackT[ClientT]
    "The callback to invoke when this command is called."

    @property
    @abc.abstractmethod
    def command_type(self) -> xuanqiao.CommandType:
        """The type of command this object represents."""

    @property
    @abc.abstractmethod
    def qualified_name(self) -> t.Sequence[str]:
        """The fully qualified name of this command."""

    @property
    @abc.abstractmethod
    def display_name(self) -> str:
        """The display name of this command. This is what is shown in the Discord client.

        !!! note
            Slash commands can also be mentioned, see [SlashCommand.make_mention][xuanqiao.command.command.SlashCommand.make_mention].
        """

    @property
    @abc.abstractmethod
    def hooks(self) -> t.MutableSequence[HookT[ClientT]]:
        """The pre-execution hooks for this command."""

    @property
    @abc.abstractmethod
    def post_hooks(self) -> t.MutableSequence[PostHookT[ClientT]]:
        """The post-execution hooks for this command."""

    @abc.abstractmethod
    def reset_all_limiters(self, context: Context[ClientT]) -> None:
        """Reset all limiter hooks for this command.

        Parameters
        ----------
        context : Context
            The context to reset the limiters for.
        """

    @abc.abstractmethod
    async def __call__(self, ctx: Context[ClientT], *args: t.Any, **kwargs: t.Any) -> None:
        """Call the callback of the command with the given context and arguments.

        Parameters
        ----------
        ctx : ContextT
            The context to invoke this command with.
        args : tuple[Any]
            The positional arguments to pass to the callback.
        kwargs : dict[str, Any]
            The keyword arguments to pass to the callback.
        """

    @abc.abstractmethod
    async def invoke(
        self, interaction: xuanqiao.CommandInteraction, *args: t.Any, **kwargs: t.Any
    ) -> asyncio.Future[ResponseBuilderT] | None:
        """Invoke this command with the given context.

        Parameters
        ----------
        interaction : xuanqiao.CommandInteraction
            The interaction to invoke this command with.
        args : tuple[Any]
            The positional arguments to pass to the callback.
        kwargs : dict[str, Any]
            The keyword arguments to pass to the callback.

        Returns
        -------
        None | asyncio.Future[ResponseBuilderT]
            If this is a REST client, returns the response builder.

        Raises
        ------
        RuntimeError
            If this command has not been added to a client.
        """

    @abc.abstractmethod
    async def handle_exception(self, ctx: Context[ClientT], exc: Exception) -> None:
        """Handle an exception that occurred while invoking this command.

        Parameters
        ----------
        ctx : Context
            The context that the exception occurred in.
        exc : Exception
            The exception that occurred.
        """

    @abc.abstractmethod
    def resolve_hooks(self) -> t.Sequence[HookT[ClientT]]:
        """Resolve all pre-execution hooks that apply to this object."""

    @abc.abstractmethod
    def resolve_post_hooks(self) -> t.Sequence[PostHookT[ClientT]]:
        """Resolve all post-execution hooks that apply to this object."""

    @abc.abstractmethod
    def resolve_concurrency_limiter(self) -> ConcurrencyLimiterProto[ClientT] | None:
        """Resolve the concurrency limiter for this object."""


@t.final
@attr.define(slots=True, kw_only=True, weakref_slot=False)
class CommandSettings:
    """All the command settings that need to propagate and be inherited."""

    autodefer: AutodeferMode | xuanqiao.UndefinedType
    default_permissions: xuanqiao.Permissions | xuanqiao.UndefinedType
    is_nsfw: bool | xuanqiao.UndefinedType
    integration_types: t.Sequence[xuanqiao.ApplicationIntegrationType] | xuanqiao.UndefinedType
    invocation_contexts: t.Sequence[xuanqiao.ApplicationContextType] | xuanqiao.UndefinedType

    def apply(self, other: te.Self) -> te.Self:
        """Apply 'other' to this, copying all the non-undefined settings to it."""
        return type(self)(
            autodefer=other.autodefer if not isinstance(other.autodefer, xuanqiao.UndefinedType) else self.autodefer,
            default_permissions=other.default_permissions
            if not isinstance(other.default_permissions, xuanqiao.UndefinedType)
            else self.default_permissions,
            is_nsfw=other.is_nsfw if not isinstance(other.is_nsfw, xuanqiao.UndefinedType) else self.is_nsfw,
            integration_types=other.integration_types
            if not isinstance(other.integration_types, xuanqiao.UndefinedType)
            else self.integration_types,
            invocation_contexts=other.invocation_contexts
            if not isinstance(other.invocation_contexts, xuanqiao.UndefinedType)
            else self.invocation_contexts,
        )

    @classmethod
    def default(cls) -> te.Self:
        """Get the default command settings."""
        return cls(
            autodefer=AutodeferMode.ON,
            default_permissions=xuanqiao.UNDEFINED,
            is_nsfw=False,
            integration_types=[xuanqiao.ApplicationIntegrationType.GUILD_INSTALL],
            invocation_contexts=[
                xuanqiao.ApplicationContextType.GUILD,
                xuanqiao.ApplicationContextType.BOT_DM,
                xuanqiao.ApplicationContextType.PRIVATE_CHANNEL,
            ],
        )


@attr.define(slots=True, kw_only=True)
class CommandBase(
    HasErrorHandler[ClientT], Hookable[ClientT], HasConcurrencyLimiter[ClientT], t.Generic[ClientT, BuilderT]
):
    """An abstract base class for all application commands.

    This notably does not include subcommands & subgroups as those are in reality options.
    """

    name: str
    "The name of this command."
    guilds: t.Sequence[xuanqiao.Snowflake] | xuanqiao.UndefinedType = xuanqiao.UNDEFINED
    "The guilds this command is available in."
    _autodefer: AutodeferMode | xuanqiao.UndefinedType = attr.field(default=xuanqiao.UNDEFINED, alias="autodefer")
    "If ON, this command will be automatically deferred if it takes longer than 2 seconds to respond."
    _integration_types: t.Sequence[xuanqiao.ApplicationIntegrationType] | xuanqiao.UndefinedType = attr.field(
        default=xuanqiao.UNDEFINED, alias="integration_types"
    )
    "A list of integration types where the command can be installed in."
    _invocation_contexts: t.Sequence[xuanqiao.ApplicationContextType] | xuanqiao.UndefinedType = attr.field(
        default=xuanqiao.UNDEFINED, alias="invocation_contexts"
    )
    "A list of context types where the command can be used in."
    _default_permissions: xuanqiao.Permissions | xuanqiao.UndefinedType = attr.field(
        default=xuanqiao.UNDEFINED, alias="default_permissions"
    )
    "The default permissions for this command.\n    Keep in mind that guild administrators can change this, it should only be used to provide safe defaults."
    _is_nsfw: bool | xuanqiao.UndefinedType = attr.field(default=xuanqiao.UNDEFINED, alias="is_nsfw")
    "Whether this command is NSFW. If true, the command will only be available in NSFW channels."
    name_localizations: t.Mapping[xuanqiao.Locale, str] = attr.field(
        factory=t.cast("t.Callable[[], dict[xuanqiao.Locale, str]]", dict)
    )
    "The localizations for this command's name."
    _instances: dict[xuanqiao.Snowflake | None, xuanqiao.PartialCommand] = attr.field(
        factory=t.cast("t.Callable[[], dict[xuanqiao.Snowflake | None, xuanqiao.PartialCommand]]", dict)
    )
    "A mapping of guild IDs to command instances. None corresponds to the global instance, if any."
    _client: ClientT | None = attr.field(init=False, default=None)
    "The client that is handling this command."
    _plugin: PluginBase[ClientT] | None = attr.field(init=False, default=None)
    "The plugin that this command belongs to, if any."
    _error_handler: ErrorHandlerCallbackT[ClientT] | None = attr.field(init=False, default=None)
    "The error handler for this command."
    _concurrency_limiter: ConcurrencyLimiterProto[ClientT] | None = attr.field(init=False, default=None)
    "The concurrency limiter for this command."
    _hooks: list[HookT[ClientT]] = attr.field(init=False, factory=t.cast("t.Callable[[], list[HookT[ClientT]]]", list))
    "The pre-execution hooks for this command."
    _post_hooks: list[PostHookT[ClientT]] = attr.field(
        init=False, factory=t.cast("t.Callable[[], list[PostHookT[ClientT]]]", list)
    )
    "The post-execution hooks for this command."

    @property
    def error_handler(self) -> ErrorHandlerCallbackT[ClientT] | None:
        """The error handler for this command."""
        return self._error_handler

    @error_handler.setter
    def error_handler(self, callback: ErrorHandlerCallbackT[ClientT] | None) -> None:
        """Set the error handler for this command."""
        self._error_handler = callback

    @property
    def concurrency_limiter(self) -> ConcurrencyLimiterProto[ClientT] | None:
        """The concurrency limiter for this command."""
        return self._concurrency_limiter

    @concurrency_limiter.setter
    def concurrency_limiter(self, limiter: ConcurrencyLimiterProto[ClientT] | None) -> None:
        """Set the concurrency limiter for this command."""
        self._concurrency_limiter = limiter

    @property
    def hooks(self) -> t.MutableSequence[HookT[ClientT]]:
        """The pre-execution hooks for this command."""
        return self._hooks

    @property
    def post_hooks(self) -> t.MutableSequence[PostHookT[ClientT]]:
        """The post-execution hooks for this command."""
        return self._post_hooks

    @property
    @abc.abstractmethod
    def command_type(self) -> xuanqiao.CommandType:
        """The type of command this object represents."""

    @property
    @abc.abstractmethod
    def qualified_name(self) -> t.Sequence[str]:
        """The fully qualified name of this command."""

    @property
    def client(self) -> ClientT:
        """The client that is handling this command."""
        if self._client is None:
            msg = f"Command '{self.display_name}' was not included in a client, '{type(self).__name__}.client' cannot be accessed until it is included in a client."
            raise RuntimeError(msg)
        return self._client

    @property
    def plugin(self) -> PluginBase[ClientT] | None:
        """The plugin that this command belongs to, if any."""
        return self._plugin

    @property
    def autodefer(self) -> AutodeferMode:
        """The resolved autodefer configuration for this command."""
        settings = self.resolve_settings()
        return settings.autodefer if not isinstance(settings.autodefer, xuanqiao.UndefinedType) else AutodeferMode.ON

    @property
    def integration_types(self) -> t.Sequence[xuanqiao.ApplicationIntegrationType]:
        """A list of integration types where the command can be installed in."""
        settings = self.resolve_settings()
        return (
            settings.integration_types
            if not isinstance(settings.integration_types, xuanqiao.UndefinedType)
            else [xuanqiao.ApplicationIntegrationType.GUILD_INSTALL]
        )

    @property
    def invocation_contexts(self) -> t.Sequence[xuanqiao.ApplicationContextType]:
        """A list of context types where the command can be used in."""
        settings = self.resolve_settings()
        return (
            settings.invocation_contexts
            if not isinstance(settings.invocation_contexts, xuanqiao.UndefinedType)
            else [
                xuanqiao.ApplicationContextType.GUILD,
                xuanqiao.ApplicationContextType.BOT_DM,
                xuanqiao.ApplicationContextType.PRIVATE_CHANNEL,
            ]
        )

    @property
    def default_permissions(self) -> xuanqiao.Permissions | xuanqiao.UndefinedType:
        """The resolved default permissions for this command."""
        return self.resolve_settings().default_permissions

    @property
    def is_nsfw(self) -> bool:
        """Whether this command is NSFW. If true, the command will only be available in NSFW channels."""
        settings = self.resolve_settings()
        return settings.is_nsfw if not isinstance(settings.is_nsfw, xuanqiao.UndefinedType) else False

    @property
    def instances(self) -> t.Mapping[xuanqiao.Snowflake | None, xuanqiao.PartialCommand]:
        """A mapping of guild IDs to command instances. None corresponds to the global instance, if any."""
        return self._instances

    @property
    def display_name(self) -> str:
        """The display name of this command. This is what is shown in the Discord client.

        !!! note
            Slash commands can also be mentioned, see [SlashCommand.make_mention][xuanqiao.command.command.SlashCommand.make_mention].
        """
        return self.name

    def register_instance(
        self,
        instance: xuanqiao.PartialCommand,
        guild: xuanqiao.SnowflakeishOr[xuanqiao.PartialGuild] | xuanqiao.UndefinedType = xuanqiao.UNDEFINED,
    ) -> None:
        self._instances[xuanqiao.Snowflake(guild) if guild else None] = instance

    async def handle_exception(self, ctx: Context[ClientT], exc: Exception) -> None:
        try:
            if self.error_handler is not None:
                await ctx.injection_ctx.call_with_async_di(self.error_handler, ctx, exc)
            else:
                raise exc
        except Exception as exc:
            if self.plugin:
                await self.plugin.handle_exception(ctx, exc)
            else:
                await self.client.on_error(ctx, exc)

    def resolve_settings(self) -> CommandSettings:
        """Resolve all settings that apply to this command."""
        if self._plugin:
            settings = self._plugin.resolve_settings()
        elif self._client:
            settings = self._client.cmd_settings
        else:
            settings = CommandSettings.default()
        return settings.apply(
            CommandSettings(
                autodefer=self._autodefer,
                default_permissions=self._default_permissions,
                is_nsfw=self._is_nsfw,
                integration_types=self._integration_types,
                invocation_contexts=self._invocation_contexts,
            )
        )

    def resolve_concurrency_limiter(self) -> ConcurrencyLimiterProto[ClientT] | None:
        """Resolve the concurrency limiter for this command."""
        if self._concurrency_limiter is not None:
            return self._concurrency_limiter
        if self._plugin:
            return self._plugin.resolve_concurrency_limiter()
        if self._client:
            return self._client.concurrency_limiter
        return None

    def resolve_hooks(self) -> list[HookT[ClientT]]:
        upstream_hooks = self.plugin.resolve_hooks() if self.plugin else self.client.hooks
        return [*upstream_hooks, *self._hooks]

    def resolve_post_hooks(self) -> list[PostHookT[ClientT]]:
        upstream_hooks = self.plugin.resolve_post_hooks() if self.plugin else self.client.post_hooks
        return [*upstream_hooks, *self._post_hooks]

    async def publish(
        self, guild: xuanqiao.SnowflakeishOr[xuanqiao.PartialGuild] | None = None
    ) -> xuanqiao.PartialCommand:
        """Publish this command to the given guild, or globally if no guild is provided.

        Parameters
        ----------
        guild : xuanqiao.Snowflakeish | None
            The guild to publish this command to. If None, publish globally.

        Returns
        -------
        xuanqiao.PartialCommand
            The published command.
        """
        if self.client.application is None:
            msg = "Cannot publish command without a client."
            raise RuntimeError(msg)
        kwargs = self.to_dict()
        created: xuanqiao.PartialCommand
        try:
            if self.command_type is xuanqiao.CommandType.SLASH:
                created = await self.client.rest.create_slash_command(self.client.application, **kwargs)
            else:
                created = await self.client.rest.create_context_menu_command(
                    self.client.application, type=self.command_type, **kwargs
                )
        except Exception as e:
            raise GlobalCommandPublishFailedError(self, f"Failed to publish command '{self.display_name}'") from e
        self._instances[xuanqiao.Snowflake(guild) if guild else None] = created
        return created

    async def unpublish(self, guild: xuanqiao.SnowflakeishOr[xuanqiao.PartialGuild] | None = None) -> None:
        """Unpublish this command from the given guild, or globally if no guild is provided.

        Parameters
        ----------
        guild : xuanqiao.Snowflakeish | None
            The guild to unpublish this command from. If None, unpublish globally.
        """
        if command := self._instances.pop(xuanqiao.Snowflake(guild) if guild else None, None):
            await command.delete()

    @abc.abstractmethod
    def _get_context(
        self, interaction: xuanqiao.CommandInteraction, command: CallableCommandProto[ClientT]
    ) -> Context[ClientT]:
        """Create a context object from an interaction."""

    @abc.abstractmethod
    async def invoke(
        self, interaction: xuanqiao.CommandInteraction, *args: t.Any, **kwargs: t.Any
    ) -> asyncio.Future[ResponseBuilderT] | None:
        """Invoke this command with the given interaction.

        Parameters
        ----------
        interaction : xuanqiao.CommandInteraction
            The interaction to invoke this command with.
        args : tuple[Any]
            The positional arguments to pass to the callback.
        kwargs : dict[str, Any]
            The keyword arguments to pass to the callback.

        Returns
        -------
        None | asyncio.Future[ResponseBuilderT]
            If this is a REST client, returns the response builder.

        Raises
        ------
        RuntimeError
            If this command has not been added to a client.
        """

    def to_dict(self) -> dict[str, t.Any]:
        return {
            "name": self.name,
            "nsfw": self.is_nsfw,
            "default_member_permissions": self.default_permissions,
            "name_localizations": self.name_localizations,
            "integration_types": self.integration_types,
            "invocation_contexts": self.invocation_contexts,
        }

    @abc.abstractmethod
    def build(self, id: xuanqiao.Snowflake | xuanqiao.UndefinedType = xuanqiao.UNDEFINED) -> BuilderT:
        """Create a builder out of this command.

        Parameters
        ----------
        id : xuanqiao.Snowflake | xuanqiao.UndefinedType
            The ID of the command, if it already exists.
            If provided, this will edit the existing command, otherwise it will create a new one.
        """

    def client_include_hook(self, client: ClientT) -> None:
        """Called when the client requests the command be added to it."""
        self._client = client
        self.client.add_command(self)

    def client_remove_hook(self, client: ClientT) -> None:
        """Called when the client requests the command be removed from it."""
        self.client.remove_command(self)
        self._client = None

    def plugin_include_hook(self, plugin: PluginBase[ClientT]) -> None:
        """Called when the plugin requests the command be added to it."""
        self._plugin = plugin
        self._plugin.add_command(self)

    def request_command_locale(self) -> None:
        """Request the locale for this command."""
        if self.name_localizations or self._client is None:
            return
        if not self._client.provided_locales or not self._client.command_locale_provider:
            return
        name_locales: dict[xuanqiao.Locale, str] = {}
        for locale in self._client.provided_locales:
            request = CommandLocaleRequest(self, locale, self.name)
            resp = self._client.command_locale_provider(request)
            if resp.name is not None:
                name_locales[locale] = resp.name
        self.name_localizations = name_locales

    async def _handle_pre_hooks(self, command: CallableCommandProto[ClientT], ctx: Context[ClientT]) -> bool:
        """Handle all pre-execution hooks for a command.

        Returns
        -------
        bool
            Whether the command should be aborted.
        """
        aborted = False
        try:
            hooks = command.resolve_hooks()
            for hook in hooks:
                res = await ctx.injection_ctx.call_with_async_di(hook, ctx)
                res = t.cast("HookResult | None", res)
                if res and res.abort:
                    aborted = True
        except Exception as e:
            aborted = True
            await command.handle_exception(ctx, e)
        return aborted

    async def _handle_post_hooks(self, command: CallableCommandProto[ClientT], ctx: Context[ClientT]) -> None:
        """Handle all post-execution hooks for a command, and release the concurrency limiter if applicable."""
        try:
            post_hooks = command.resolve_post_hooks()
            for hook in post_hooks:
                await ctx.injection_ctx.call_with_async_di(hook, ctx)
        except Exception as e:
            await command.handle_exception(ctx, e)
        finally:
            if (limiter := command.resolve_concurrency_limiter()) is not None:
                limiter.release(ctx)

    async def _handle_callback(
        self, command: CallableCommandProto[ClientT], ctx: Context[ClientT], *args: t.Any, **kwargs: t.Any
    ) -> None:
        """Handle the callback of a command. Invoke all hooks and the callback, and handle any exceptions."""
        injection_ctx = await self.client.create_overriding_ctx_for_command(ctx)
        ctx.injection_ctx = injection_ctx
        max_concurrency = command.resolve_concurrency_limiter()
        if max_concurrency is not None and max_concurrency.is_exhausted(ctx):
            return await command.handle_exception(
                ctx, MaxConcurrencyReachedError(max_concurrency, max_concurrency.limit)
            )
        try:
            if max_concurrency is not None:
                await max_concurrency.acquire(ctx)
            if await self._handle_pre_hooks(command, ctx):
                return None
            await injection_ctx.call_with_async_di(command.callback, ctx, *args, **kwargs)
        except Exception as e:
            ctx.has_command_failed = True
            await command.handle_exception(ctx, e)
        finally:
            await self._handle_post_hooks(command, ctx)


@attr.define(slots=True, kw_only=True)
class CallableCommandBase(CommandBase[ClientT, BuilderT], CallableCommandProto[ClientT]):
    """A top-level command that can be called directly. Note that this does not include subcommands, as those are options."""

    callback: CommandCallbackT[ClientT]
    "The callback to invoke when this command is called."
    _invoke_task: asyncio.Task[t.Any] | None = attr.field(init=False, default=None, repr=False)

    def reset_all_limiters(self, context: Context[ClientT]) -> None:
        """Reset all limiter hooks for this command.

        Parameters
        ----------
        context : Context
            The context to reset the limiters for.
        """
        limiters: t.Generator[LimiterProto[ClientT], None, None] = (
            t.cast("LimiterProto[ClientT]", lim) for lim in self.resolve_hooks() if isinstance(lim, LimiterProto)
        )
        for limiter in limiters:
            limiter.reset(context)

    async def __call__(self, ctx: Context[ClientT], *args: t.Any, **kwargs: t.Any) -> None:
        await self.callback(ctx, *args, **kwargs)

    async def invoke(
        self, interaction: xuanqiao.CommandInteraction, *args: t.Any, **kwargs: t.Any
    ) -> asyncio.Future[ResponseBuilderT] | None:
        ctx = self._get_context(interaction, self)
        if self.autodefer.should_autodefer:
            ctx.start_autodefer(self.autodefer)
        self._invoke_task = asyncio.create_task(self._handle_callback(self, ctx, *args, **kwargs))
        if self.client.is_rest:
            return ctx.resp_builder
        return None


ParentT = t.TypeVar("ParentT")


@attr.define(slots=True, kw_only=True)
class SubCommandBase(
    OptionBase[ClientT],
    HasErrorHandler[ClientT],
    Hookable[ClientT],
    HasConcurrencyLimiter[ClientT],
    t.Generic[ClientT, ParentT],
):
    """An abstract base class for all slash subcommands and subgroups."""

    _error_handler: ErrorHandlerCallbackT[ClientT] | None = attr.field(default=None, init=False)
    _concurrency_limiter: ConcurrencyLimiterProto[ClientT] | None = attr.field(default=None, init=False)
    _hooks: list[HookT[ClientT]] = attr.field(factory=t.cast("t.Callable[[], list[HookT[ClientT]]]", list), init=False)
    _post_hooks: list[PostHookT[ClientT]] = attr.field(
        factory=t.cast("t.Callable[[], list[PostHookT[ClientT]]]", list), init=False
    )
    _parent: ParentT | None = attr.field(default=None, init=False, alias="parent")
    "The parent of this subcommand or subgroup."

    @property
    @abc.abstractmethod
    def display_name(self) -> str:
        """The display name of this command. This is what is shown in the Discord client.

        !!! note
            Slash commands can also be mentioned, see [SlashCommand.make_mention][xuanqiao.command.command.SlashCommand.make_mention].
        """

    @property
    def error_handler(self) -> ErrorHandlerCallbackT[ClientT] | None:
        """The error handler for this object."""
        return self._error_handler

    @error_handler.setter
    def error_handler(self, callback: ErrorHandlerCallbackT[ClientT] | None) -> None:
        """Set the error handler for this object."""
        self._error_handler = callback

    @property
    def concurrency_limiter(self) -> ConcurrencyLimiterProto[ClientT] | None:
        """The concurrency limiter for this object."""
        return self._concurrency_limiter

    @concurrency_limiter.setter
    def concurrency_limiter(self, limiter: ConcurrencyLimiterProto[ClientT] | None) -> None:
        """Set the concurrency limiter for this object."""
        self._concurrency_limiter = limiter

    @property
    def hooks(self) -> t.MutableSequence[HookT[ClientT]]:
        """The pre-execution hooks for this object."""
        return self._hooks

    @property
    def post_hooks(self) -> t.MutableSequence[PostHookT[ClientT]]:
        """The post-execution hooks for this object."""
        return self._post_hooks

    @property
    def parent(self) -> ParentT:
        """The parent of this subcommand or subgroup."""
        if self._parent is None:
            msg = f"Subcommand '{self.name}' was not included in a parent, '{type(self).__name__}.parent' cannot be accessed until it is included in a parent."
            raise RuntimeError(msg)
        return self._parent

    def set_parent(self, parent: ParentT) -> None:
        """Set the parent of this subcommand or subgroup."""
        self._parent = parent

    def reset_all_limiters(self, context: Context[ClientT]) -> None:
        """Reset all limiter hooks for this command.

        Parameters
        ----------
        context : Context
            The context to reset the limiters for.
        """
        limiters: t.Generator[LimiterProto[ClientT], None, None] = (
            t.cast("LimiterProto[ClientT]", lim) for lim in self.resolve_hooks() if isinstance(lim, LimiterProto)
        )
        for limiter in limiters:
            limiter.reset(context)
