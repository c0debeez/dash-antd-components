"""Shared IDs and small helpers for the documentation shell."""

from __future__ import annotations

from typing import Any, Literal, TypeAlias

ERROR_FRAGMENT_ID = "usage-error-messages"
CLIENT_ERROR_STORE_ID = "usage-client-error"
CLIENT_ERROR_SINK_ID = "usage-client-error-sink"
ERROR_MESSAGE_MAX_COUNT = 3
ERROR_MESSAGE_MAX_LENGTH = 240
FONT_FAMILY = "AlibabaSans, sans-serif"
HEADER_ICON_CLASS = "flex h-5 w-5 items-center justify-center"
HEADER_ICON_BUTTON_STYLE = {"verticalAlign": "middle"}
PrismTheme: TypeAlias = Literal["light", "dark", "system"]


def aria(**attributes: Any) -> dict[str, Any]:
    return {f"aria-{name.replace('_', '-')}": value for name, value in attributes.items()}


def data_attributes(**attributes: Any) -> dict[str, Any]:
    return {f"data-{name.replace('_', '-')}": value for name, value in attributes.items()}
