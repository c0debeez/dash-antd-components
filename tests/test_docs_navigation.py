from typing import Any, cast

from dash import Dash

import dash_antd_components as dac
from docs.src.i18n import document_text
from docs.src.layouts.app import (
    ANTD_VERSION,
    CLAUDE_MCP_COMMAND,
    CODEX_MCP_COMMAND,
    GEMINI_MCP_COMMAND,
    HEADER_ICON_CLASS,
    LIBRARY_VERSION,
    MCP_AGENT_GUIDES,
    OPENCODE_MCP_COMMAND,
    _direction_switch_icon,
    _language_switch_icon,
    _overview,
    _sidebar_items,
    _theme_switch_icon,
)


def _component_by_id(component, component_id: str):
    if getattr(component, "id", None) == component_id:
        return component
    children = getattr(component, "children", None)
    if not isinstance(children, list):
        children = [children] if children is not None else []
    for child in children:
        found = _component_by_id(child, component_id)
        if found is not None:
            return found
    return None


def test_overview_displays_library_and_antd_versions():
    overview = _overview("en-us")
    header = overview.children[0]
    version_description = header.children[2].children

    assert f"dash-ant-design {LIBRARY_VERSION}" in version_description
    assert f"Ant Design {ANTD_VERSION}" in version_description


def test_overview_documents_mcp_setup_and_usage():
    overview = _overview("en-us")
    agent_select = cast(Any, _component_by_id(overview, "overview-mcp-agent"))
    agent_data = cast(Any, _component_by_id(overview, "overview-mcp-agent-data"))
    command = cast(Any, _component_by_id(overview, "overview-mcp-command"))
    docs_link = cast(Any, _component_by_id(overview, "overview-mcp-agent-docs"))
    prompt = cast(Any, _component_by_id(overview, "overview-mcp-prompt"))

    assert agent_select.value == "codex"
    assert [option["value"] for option in agent_select.options] == ["codex", "claude", "gemini", "opencode"]
    assert command.code == CODEX_MCP_COMMAND
    assert agent_data.data["claude"]["command"] == CLAUDE_MCP_COMMAND
    assert agent_data.data["gemini"]["command"] == GEMINI_MCP_COMMAND
    assert agent_data.data["opencode"]["command"] == OPENCODE_MCP_COMMAND
    assert docs_link.href == MCP_AGENT_GUIDES["codex"]["docsUrl"]
    assert "Button" in prompt.code
    assert "dash-antd-components-docs MCP" in prompt.code


def test_overview_localizes_every_mcp_agent_guide():
    for locale in ("zh-cn", "en-us"):
        overview = _overview(locale)
        agent_data = cast(Any, _component_by_id(overview, "overview-mcp-agent-data"))

        assert set(agent_data.data) == set(MCP_AGENT_GUIDES)
        assert all(guide["description"] for guide in agent_data.data.values())
        assert all(guide["docsUrl"].startswith("https://") for guide in agent_data.data.values())


def test_sider_document_describes_current_state_props():
    for locale in ("zh-cn", "en-us"):
        description = document_text("document.layout.block-2", locale)
        assert "n_collapses" not in description
        assert "n_breakpoints" not in description
        assert "collapseType" in description
        assert "breakpointBroken" in description


def test_extension_pages_are_grouped_in_nested_sidebar_sections():
    app = Dash(__name__)
    extension_group = next(item for item in _sidebar_items(app) if item["key"] == "group-extensions")

    assert [item["key"] for item in extension_group["children"]] == [
        "group-extensions-charts",
        "group-extensions-content",
        "group-extensions-communication",
        "group-extensions-tools",
    ]
    chart_group = extension_group["children"][0]
    content_group = extension_group["children"][1]
    communication_group = extension_group["children"][2]
    tools_group = extension_group["children"][3]

    assert [item["key"] for item in chart_group["children"]] == ["g2", "infographic", "s2"]
    assert [item["key"] for item in content_group["children"]] == ["fragment", "lottie", "markdown", "prism"]
    assert [item["key"] for item in communication_group["children"]] == ["event-source", "socket-io"]
    assert [item["key"] for item in tools_group["children"]] == [
        "countdown",
        "count-up",
        "dnd-kit",
        "img-crop",
        "top-progress",
    ]


def test_chrome_switch_icons_use_icon_components():
    language_icon = _language_switch_icon()
    theme_icon = _theme_switch_icon()
    direction_icon = _direction_switch_icon("rtl")

    assert isinstance(language_icon, dac.Icon)
    assert language_icon.className == HEADER_ICON_CLASS
    assert language_icon.style == {"fontSize": 20}
    assert language_icon.children.className == "btn-inner relative h-5 w-5"
    assert isinstance(theme_icon, dac.Icon)
    assert theme_icon.className == HEADER_ICON_CLASS
    assert theme_icon.icon == "highlight-outlined"
    assert theme_icon.style == {"fontSize": 16}
    assert isinstance(direction_icon, dac.Icon)
    assert direction_icon.className == HEADER_ICON_CLASS
    assert direction_icon.icon == "swap-outlined"
    assert direction_icon.style == {"fontSize": 16, "transform": "scaleX(-1)"}
