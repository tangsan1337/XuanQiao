# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Command framework module: command.option.__init__."""

from __future__ import annotations

from .attachment import AttachmentOption
from .attachment import AttachmentParams
from .bool import BoolOption
from .bool import BoolParams
from .channel import ChannelOption
from .channel import ChannelParams
from .custom import ColorOption
from .custom import ColorParams
from .custom import ColourOption
from .custom import ColourParams
from .custom import EmojiOption
from .custom import EmojiParams
from .custom import MemberOption
from .custom import MemberParams
from .float import FloatOption
from .float import FloatParams
from .int import IntOption
from .int import IntParams
from .mentionable import MentionableOption
from .mentionable import MentionableParams
from .role import RoleOption
from .role import RoleParams
from .str import StrOption
from .str import StrParams
from .user import UserOption
from .user import UserParams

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
    "RoleOption",
    "RoleParams",
    "StrOption",
    "StrParams",
    "UserOption",
    "UserParams",
)
