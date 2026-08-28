from typing import Any, cast

from dash import Dash

import dash_antd_components as dac
from docs.i18n import document_text
from docs.ui.app import (
    ANTD_VERSION,
    CLAUDE_MCP_COMMAND,
    CODEX_MCP_COMMAND,
    HEADER_ICON_CLASS,
    LIBRARY_VERSION,
    _direction_switch_icon,
    _language_switch_icon,
    _overview,
    _sidebar_items,
    _theme_switch_icon,
)


def test_overview_displays_library_and_antd_versions():
    overview = _overview("en-us")
    header = overview.children[0]
    version_description = header.children[2].children

    assert f"dash-ant-design {LIBRARY_VERSION}" in version_description
    assert f"Ant Design {ANTD_VERSION}" in version_description


def test_overview_documents_mcp_setup_and_usage():
    overview = _overview("en-us")
    overview_children = cast(list[Any], overview.children)
    mcp_section = cast(Any, next(child for child in overview_children if getattr(child, "id", None) == "overview-mcp"))

    assert mcp_section.children[2].children[0].children[1].code == CODEX_MCP_COMMAND
    assert mcp_section.children[2].children[1].children[1].code == CLAUDE_MCP_COMMAND
    assert "Button" in mcp_section.children[5].children[1].code
    assert "dash-antd-components-docs MCP" in mcp_section.children[5].children[1].code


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
        "group-extensions-tools",
    ]
    chart_group = extension_group["children"][0]
    content_group = extension_group["children"][1]
    tools_group = extension_group["children"][2]

    assert [item["key"] for item in chart_group["children"]] == ["echarts", "g2", "infographic", "s2"]
    assert [item["key"] for item in content_group["children"]] == ["fragment", "markdown", "prism"]
    assert [item["key"] for item in tools_group["children"]] == [
        "countdown",
        "count-up",
        "dnd-kit",
        "event-source",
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
