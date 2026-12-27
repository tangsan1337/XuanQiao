# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: errors."""

from __future__ import annotations

import typing as t

if t.TYPE_CHECKING:
    import xuanqiao
    from xuanqiao.command.abc.concurrency_limiting import ConcurrencyLimiterProto
    from xuanqiao.command.abc.limiter import LimiterProto
    from xuanqiao.command.abc.option import ConverterOption


class FrameworkError(Exception):
    """Base exception for all Command errors."""


class AutocompleteError(FrameworkError):
    """An error occurred while trying to autocomplete a command."""


class CommandInvokeError(FrameworkError):
    """An error occurred while trying to invoke a command."""


class ExtensionError(FrameworkError):
    """A base exception for all extension errors."""


class ExtensionLoadError(ExtensionError):
    """An error occurred while trying to load an extension."""


class ExtensionUnloadError(ExtensionError):
    """An error occurred while trying to unload an extension."""


class InteractionResponseError(FrameworkError):
    """Base exception for all interaction response errors."""


class HookAbortError(FrameworkError):
    """Raised when a built-in hook aborts the execution of a command."""


class GuildOnlyError(HookAbortError):
    """Raised when a command is invoked outside of a guild and a
    [`guild_only`][xuanqiao.command.utils.hooks.guild_only] hook is present.
    """


class NotOwnerError(HookAbortError):
    """Raised when a command is invoked by a non-owner and a
    [`owner_only`][xuanqiao.command.utils.hooks.owner_only] hook is present.
    """


class DMOnlyError(HookAbortError):
    """Raised when a command is invoked outside of a DM and a
    [`dm_only`][xuanqiao.command.utils.hooks.dm_only] hook is present.
    """


class InvokerMissingPermissionsError(HookAbortError):
    """Raised when a command is invoked by a user without the
    required permissions set by a [`has_permissions`][xuanqiao.command.utils.hooks.has_permissions] hook.

    Attributes
    ----------
    missing_permissions : xuanqiao.Permissions
        The permissions that the invoker is missing.
    """

    def __init__(self, missing_permissions: xuanqiao.Permissions, *args: t.Any) -> None:
        self.missing_permissions = missing_permissions
        super().__init__(*args)


class BotMissingPermissionsError(HookAbortError):
    """Raised when a command is invoked and the bot is missing the
    required permissions set by a [`bot_has_permissions`][xuanqiao.command.utils.hooks.bot_has_permissions] hook.

    Attributes
    ----------
    missing_permissions : xuanqiao.Permissions
        The permissions that the bot is missing.
    """

    def __init__(self, missing_permissions: xuanqiao.Permissions, *args: t.Any) -> None:
        self.missing_permissions = missing_permissions
        super().__init__(*args)


class NoResponseIssuedError(InteractionResponseError):
    """Raised when no response was issued by a command.
    Interactions must be responded to or deferred within 3 seconds to avoid this error.

    `command` tries to automatically defer responses when possible, so this error should rarely occur, unless autodefer is disabled.
    """


class ResponseAlreadyIssuedError(InteractionResponseError):
    """Raised when a response was already issued to an interaction.
    Interactions can only be issued one initial response, every other response should be a followup.

    Note that certain actions can only be done in an initial response, such as sending modals or builders.
    """


class UnderCooldownError(FrameworkError):
    """Raised when a built-in ratelimiter is acquired while it is exhausted, and the
    `wait` parameter is set to `False`.

    Attributes
    ----------
    limiter : xuanqiao.command.abc.limiter.LimiterProto
        The limiter that was rate limited.
    retry_after : float
        The amount of time in seconds until the command is off cooldown.
    """

    def __init__(self, limiter: LimiterProto[t.Any], retry_after: float, *args: t.Any) -> None:
        self.retry_after = retry_after
        self.limiter = limiter
        super().__init__(*args)


class MaxConcurrencyReachedError(FrameworkError):
    """Raised when a built-in concurrency limiter is acquired while it is exhausted.

    Attributes
    ----------
    limiter : xuanqiao.command.abc.concurrency_limiting.ConcurrencyLimiterProto
        The limiter that was exhausted.
    max_concurrency : int
        The maximum amount of concurrent instances of the command that reached max concurrency.
    """

    def __init__(self, limiter: ConcurrencyLimiterProto[t.Any], max_concurrency: int, *args: t.Any) -> None:
        self.max_concurrency = max_concurrency
        self.limiter = limiter
        super().__init__(*args)


class CommandPublishFailedError(FrameworkError):
    """Raised when a set of commands could not be published to Discord."""


class GlobalCommandPublishFailedError(CommandPublishFailedError):
    """Raised when a command could not be published to Discord."""


class GuildCommandPublishFailedError(CommandPublishFailedError):
    """Raised when a set of commands could not be published to a guild.

    Attributes
    ----------
    guild_id : xuanqiao.Snowflake
        The guild that commands could not be published to.
    """

    def __init__(self, guild_id: xuanqiao.Snowflake, *args: t.Any) -> None:
        self.guild_id = guild_id
        super().__init__(*args)


class OptionConverterFailureError(FrameworkError):
    """Raised when an option converter fails to convert a value.

    Attributes
    ----------
    option : xuanqiao.command.abc.option.ConverterOption
        The option that failed to convert the value.
    value : t.Any
        The value that failed to be converted.
    """

    def __init__(self, option: ConverterOption[t.Any, t.Any, t.Any, t.Any], value: t.Any, *args: t.Any) -> None:
        self.option = option
        self.value = value
        super().__init__(*args)
