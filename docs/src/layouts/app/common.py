"""Shared IDs and small helpers for the documentation shell."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from dash_antd_components.ConfigProvider import ConfigProvider

ERROR_FRAGMENT_ID = "usage-error-messages"
CLIENT_ERROR_STORE_ID = "client-error"
CLIENT_ERROR_SINK_ID = "usage-client-error-sink"
ERROR_MESSAGE_MAX_COUNT = 3
ERROR_MESSAGE_MAX_LENGTH = 240
FONT_FAMILY = "AlibabaSans, sans-serif"
LIGHT_THEME: ConfigProvider.Theme = {
    "token": {
        "fontFamily": FONT_FAMILY,
        "colorPrimary": "#1677ff",
        "colorBgBase": "#ffffff",
        "colorBgLayout": "#f5f5f5",
        "colorBgContainer": "#ffffff",
        "colorBgElevated": "#ffffff",
        "colorBorder": "#d9d9d9",
        "colorBorderSecondary": "#f0f0f0",
        "colorText": "rgba(0,0,0,0.88)",
        "colorTextSecondary": "rgba(0,0,0,0.65)",
    }
}
DARK_THEME: ConfigProvider.Theme = {
    "token": {
        "fontFamily": FONT_FAMILY,
        "colorPrimary": "#1668dc",
        "colorBgBase": "#101723",
        "colorBgLayout": "#111825",
        "colorBgContainer": "#172131",
        "colorBgElevated": "#1b2738",
        "colorBorder": "#3a4c65",
        "colorBorderSecondary": "#2d3e55",
        "colorText": "#e6ecf4",
        "colorTextSecondary": "#aab9cb",
    }
}
HEADER_ICON_CLASS = "flex h-5 w-5 items-center justify-center"
HEADER_ICON_BUTTON_STYLE = {"verticalAlign": "middle"}


def aria(**attributes: Any) -> dict[str, Any]:
    return {f"aria-{name.replace('_', '-')}": value for name, value in attributes.items()}


def data_attributes(**attributes: Any) -> dict[str, Any]:
    return {f"data-{name.replace('_', '-')}": value for name, value in attributes.items()}
