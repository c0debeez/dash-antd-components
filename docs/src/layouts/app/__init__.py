"""Documentation application layout package."""

from ...callbacks.app.errors import handle_callback_error
from ...metadata import ANTD_VERSION, DASH_VERSION, FASTAPI_VERSION, LIBRARY_VERSION
from .app_shell import (
    direction_switch_icon,
    language_switch_icon,
    sidebar_items,
    theme_switch_icon,
)
from .common import HEADER_ICON_CLASS
from .overview import (
    CLAUDE_MCP_COMMAND,
    CODEX_MCP_COMMAND,
    GEMINI_MCP_COMMAND,
    MCP_AGENT_GUIDES,
    OPENCODE_MCP_COMMAND,
    overview,
)
from .root import configure_dash

__all__ = [
    "ANTD_VERSION",
    "CLAUDE_MCP_COMMAND",
    "CODEX_MCP_COMMAND",
    "DASH_VERSION",
    "FASTAPI_VERSION",
    "GEMINI_MCP_COMMAND",
    "HEADER_ICON_CLASS",
    "LIBRARY_VERSION",
    "MCP_AGENT_GUIDES",
    "OPENCODE_MCP_COMMAND",
    "configure_dash",
    "direction_switch_icon",
    "handle_callback_error",
    "language_switch_icon",
    "overview",
    "sidebar_items",
    "theme_switch_icon",
]
