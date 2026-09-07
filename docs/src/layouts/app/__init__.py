"""Documentation application layout package."""

from ...callbacks.app.errors import handle_callback_error
from ...metadata import ANTD_VERSION, DASH_VERSION, FASTAPI_VERSION, LIBRARY_VERSION
from .chrome import (
    _direction_switch_icon,
    _language_switch_icon,
    _sidebar_items,
    _theme_switch_icon,
)
from .common import HEADER_ICON_CLASS
from .overview import (
    CLAUDE_MCP_COMMAND,
    CODEX_MCP_COMMAND,
    GEMINI_MCP_COMMAND,
    MCP_AGENT_GUIDES,
    OPENCODE_MCP_COMMAND,
    _overview,
)
from .root import configure_dash

__all__ = [
    "CLAUDE_MCP_COMMAND",
    "CODEX_MCP_COMMAND",
    "GEMINI_MCP_COMMAND",
    "MCP_AGENT_GUIDES",
    "OPENCODE_MCP_COMMAND",
    "HEADER_ICON_CLASS",
    "ANTD_VERSION",
    "DASH_VERSION",
    "FASTAPI_VERSION",
    "LIBRARY_VERSION",
    "_direction_switch_icon",
    "_language_switch_icon",
    "_overview",
    "_sidebar_items",
    "_theme_switch_icon",
    "configure_dash",
    "handle_callback_error",
]
