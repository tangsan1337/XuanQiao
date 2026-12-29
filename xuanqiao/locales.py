# Copyright (c) 2026-present, TangSan
# SPDX-License-Identifier: MIT

"""Discord locales accepted in API payloads."""

# mypy: disable-error-code="override"

from __future__ import annotations

__all__: typing.Sequence[str] = ("Locale",)

import enum
import typing


class _LocaleMeta(enum.EnumMeta):
    """Allow unknown locale strings to pass through unchanged."""

    @typing.overload
    def __call__(cls, value: object, names: None = None) -> Locale: ...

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
    ) -> Locale | type[enum.Enum]:
        try:
            if names is None:
                result = super().__call__(value, *args, **kwargs)  # type: ignore[call-overload]
            else:
                result = super().__call__(value, names, *args, **kwargs)  # type: ignore[call-overload]
        except ValueError:
            if names is not None or args or kwargs:
                raise
            return typing.cast("Locale", value)
        return typing.cast("Locale | type[enum.Enum]", result)


@typing.final
class Locale(str, enum.Enum, metaclass=_LocaleMeta):  # noqa: UP042
    """Locale codes used by Discord users, guilds and localised commands."""

    def __str__(self) -> str:
        return str(self.value)

    def __format__(self, format_spec: str) -> str:
        return str.__format__(str(self), format_spec)

    ID = "id"
    """Indonesian."""

    DA = "da"
    """Danish."""

    DE = "de"
    """German."""

    EN_GB = "en-GB"
    """English (United Kingdom)."""

    EN_US = "en-US"
    """English (United States)."""

    ES_ES = "es-ES"
    """Spanish (Spain)."""

    ES_LATAM = "es-419"
    """Spanish (Latin America)."""

    FR = "fr"
    """French."""

    HR = "hr"
    """Croatian."""

    IT = "it"
    """Italian."""

    LT = "lt"
    """Lithuanian."""

    HU = "hu"
    """Hungarian."""

    NL = "nl"
    """Dutch."""

    NO = "no"
    """Norwegian."""

    PL = "pl"
    """Polish."""

    PT_BR = "pt-BR"
    """Portuguese (Brazil)."""

    RO = "ro"
    """Romanian."""

    FI = "fi"
    """Finnish."""

    SV_SE = "sv-SE"
    """Swedish."""

    VI = "vi"
    """Vietnamese."""

    TR = "tr"
    """Turkish."""

    CS = "cs"
    """Czech."""

    EL = "el"
    """Greek."""

    BG = "bg"
    """Bulgarian."""

    RU = "ru"
    """Russian."""

    UK = "uk"
    """Ukrainian."""

    HI = "hi"
    """Hindi."""

    TH = "th"
    """Thai."""

    ZH_CN = "zh-CN"
    """Chinese (China)."""

    JA = "ja"
    """Japanese."""

    ZH_TW = "zh-TW"
    """Chinese (Taiwan)."""

    KO = "ko"
    """Korean."""
