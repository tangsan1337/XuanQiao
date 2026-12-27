# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: command.__init__."""

from __future__ import annotations

from .message import MessageCommand
from .message import message_command
from .option import AttachmentOption
from .option import AttachmentParams
from .option import BoolOption
from .option import BoolParams
from .option import ChannelOption
from .option import ChannelParams
from .option import ColorOption
from .option import ColorParams
from .option import ColourOption
from .option import ColourParams
from .option import EmojiOption
from .option import EmojiParams
from .option import FloatOption
from .option import FloatParams
from .option import IntOption
from .option import IntParams
from .option import MemberOption
from .option import MemberParams
from .option import MentionableOption
from .option import MentionableParams
from .option import RoleOption
from .option import RoleParams
from .option import StrOption
from .option import StrParams
from .option import UserOption
from .option import UserParams
from .slash import SlashCommand
from .slash import SlashCommandLike
from .slash import SlashGroup
from .slash import SlashSubCommand
from .slash import SlashSubGroup
from .slash import slash_command
from .slash import slash_subcommand
from .user import UserCommand
from .user import user_command

__all__ = (
    "AttachmentOption",
    "AttachmentParams",
    "BoolOption",
    "BoolParams",
    "ChannelOption",
    "ChannelParams",
    "ColorOption",
    "ColorParams",
    "ColourOption",
    "ColourParams",
    "EmojiOption",
    "EmojiParams",
    "FloatOption",
    "FloatParams",
    "IntOption",
    "IntParams",
    "MemberOption",
    "MemberParams",
    "MentionableOption",
    "MentionableParams",
    "MessageCommand",
    "RoleOption",
    "RoleParams",
    "SlashCommand",
    "SlashCommandLike",
    "SlashGroup",
    "SlashSubCommand",
    "SlashSubGroup",
    "StrOption",
    "StrParams",
    "UserCommand",
    "UserOption",
    "UserParams",
    "message_command",
    "slash_command",
    "slash_subcommand",
    "user_command",
)
