from typing import Any, cast

from dash import Dash

import dash_antd_components as dac
from docs.src.layouts.app import (
    ANTD_VERSION,
    CLAUDE_MCP_COMMAND,
    CODEX_MCP_COMMAND,
    DASH_VERSION,
    FASTAPI_VERSION,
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
from docs.src.layouts.app.root import _technology_badges
from docs.src.utils.i18n import document_text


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


def test_header_displays_backend_and_frontend_build_versions():
    badges = _technology_badges(Dash(__name__))
    dash_badge = cast(Any, _component_by_id(badges, "usage-dash-version"))
    fastapi_badge = cast(Any, _component_by_id(badges, "usage-fastapi-version"))
    antd_badge = cast(Any, _component_by_id(badges, "usage-antd-version"))
    dash_tooltip = cast(Any, _component_by_id(badges, "usage-dash-version-tooltip"))
    fastapi_tooltip = cast(Any, _component_by_id(badges, "usage-fastapi-version-tooltip"))
    antd_tooltip = cast(Any, _component_by_id(badges, "usage-antd-version-tooltip"))

    assert isinstance(dash_badge, dac.Button)
    assert isinstance(fastapi_badge, dac.Button)
    assert isinstance(antd_badge, dac.Button)
    assert isinstance(dash_tooltip, dac.Tooltip)
    assert isinstance(fastapi_tooltip, dac.Tooltip)
    assert isinstance(antd_tooltip, dac.Tooltip)
    assert getattr(dash_badge, "children", None) is None
    assert getattr(fastapi_badge, "children", None) is None
    assert getattr(antd_badge, "children", None) is None
    assert dash_tooltip.title == f"Dash {DASH_VERSION}"
    assert fastapi_tooltip.title == f"FastAPI {FASTAPI_VERSION}"
    assert antd_tooltip.title == f"Ant Design {ANTD_VERSION}"
    assert dash_badge.type == fastapi_badge.type == antd_badge.type == "text"
    assert isinstance(dash_badge.icon, dac.Icon)
    assert isinstance(fastapi_badge.icon, dac.Icon)
    assert isinstance(antd_badge.icon, dac.Icon)
    assert dash_badge.icon.children.children[0].src.endswith("/assets/images/plotly-mark-black.svg")
    assert dash_badge.icon.children.children[1].src.endswith("/assets/images/plotly-mark-white.svg")
    assert dash_badge.icon.children.children[0].className == "size-full dark:hidden!"
    assert dash_badge.icon.children.children[1].className == "hidden! size-full dark:block!"
    assert fastapi_badge.icon.children.src.endswith("/assets/images/fastapi.svg")
    assert antd_badge.icon.children.src.endswith("/assets/images/ant-design-logo.svg")
    assert {dash_badge.icon.className, fastapi_badge.icon.className, antd_badge.icon.className} == {"size-4 shrink-0"}
    assert dash_badge.icon.style["fontSize"] == 16
    assert fastapi_badge.icon.style["fontSize"] == 16
    assert antd_badge.icon.style["fontSize"] == 16
    assert dash_badge.href == "https://dash.plotly.com/"
    assert fastapi_badge.href == "https://fastapi.tiangolo.com/"
    assert antd_badge.href == "https://ant.design/"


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
