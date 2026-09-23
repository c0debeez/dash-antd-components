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
    configure_dash,
    direction_switch_icon,
    language_switch_icon,
    overview,
    sidebar_items,
    theme_switch_icon,
)
from docs.src.layouts.app.overview import technology_badges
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


def test_header_displays_library_version_before_language_switch():
    app = Dash(__name__)
    configure_dash(app)
    header = cast(Any, _component_by_id(app.layout, "header"))
    controls = header.children[2].children
    badge = cast(Any, _component_by_id(header, "header-library-version"))

    assert isinstance(badge, dac.Badge)
    assert cast(Any, badge).count == f"v{LIBRARY_VERSION}"
    assert controls[1] is badge
    assert controls[2].children.id == "language-trigger"
    assert "bg-white/90!" in header.className
    assert "backdrop-blur-[6px]" in header.className
    assert "fixed inset-x-0 top-0" in header.className
    assert "border-[rgba(5,5,5,0.08)]" in header.className
    assert "dark:border-[rgba(111,157,254,0.14)]" in header.className
    assert _component_by_id(header, "usage-menu-trigger") is None
    assert isinstance(header.children[0], dac.Link)
    assert header.children[0].href == app.get_relative_path("/")
    assert header.children[0].children[0].src.endswith("/assets/images/logo.svg")
    assert header.children[0].children[1].children == "Dash Ant Design"
    search_input = header.children[1].children[0]
    assert "rounded-full!" in search_input.className
    assert "dark:bg-[#1b2738]!" in search_input.className
    assert "dark:focus-within:border-[#6f9dfe]!" in search_input.className
    assert search_input.suffix.children == "Ctrl K"
    content_scroll = cast(Any, _component_by_id(app.layout, "content-scroll"))
    assert content_scroll.children[0].id == "page-header"
    assert "pt-[calc(4rem+15px)]!" in content_scroll.className


def test_demo_code_modal_scrolls_and_wraps_long_lines():
    app = Dash(__name__)
    configure_dash(app)
    modal = cast(Any, _component_by_id(app.layout, "demo-code-modal"))
    python_prism = cast(Any, _component_by_id(modal, "demo-code-prism"))
    javascript_prism = cast(Any, _component_by_id(modal, "demo-js-prism"))

    assert modal.styles["body"] == {"flex": 1, "minHeight": 0, "overflowY": "auto"}
    for prism in (python_prism, javascript_prism):
        assert prism.wrapLongLines is True
        assert prism.style["overscrollBehavior"] == "auto"


def test_sider_uses_light_theme_and_edge_collapse_control():
    app = Dash(__name__)
    configure_dash(app)
    sider = cast(Any, _component_by_id(app.layout, "sider"))
    menu = cast(Any, _component_by_id(sider, "sidebar-menu"))
    edge_control = sider.children.children[1]

    assert sider.theme == "light"
    assert getattr(menu, "theme", None) is None
    edge_button = edge_control.children.children
    assert edge_button.id == "sider-trigger"
    assert edge_button.type == "text"
    assert edge_button.shape == "circle"
    assert "h-6! w-6! min-w-6!" in edge_button.className
    assert "shadow-[0_2px_8px_-2px_rgba(0,0,0,0.05)" in edge_button.className
    assert "pt-8" not in menu.className
    assert len(sider.children.children) == 2
    assert "mt-16!" in sider.className


def test_overview_displays_library_version_before_dash():
    overview_layout = overview("en-us")
    header = overview_layout.children[0]
    build_info = header.children[2]
    library_button = cast(Any, _component_by_id(header, "usage-library-version"))

    assert build_info.children[0].children.id == "usage-library-version"
    assert build_info.children[1].children.id == "usage-dash-version"
    assert isinstance(library_button, dac.Button)
    assert library_button.children == f"dash-antd-components {LIBRARY_VERSION}"


def test_overview_displays_backend_and_frontend_build_versions():
    badges = technology_badges()
    library_button = cast(Any, _component_by_id(badges, "usage-library-version"))
    dash_badge = cast(Any, _component_by_id(badges, "usage-dash-version"))
    fastapi_badge = cast(Any, _component_by_id(badges, "usage-fastapi-version"))
    antd_badge = cast(Any, _component_by_id(badges, "usage-antd-version"))
    library_tooltip = cast(Any, _component_by_id(badges, "usage-library-version-tooltip"))
    dash_tooltip = cast(Any, _component_by_id(badges, "usage-dash-version-tooltip"))
    fastapi_tooltip = cast(Any, _component_by_id(badges, "usage-fastapi-version-tooltip"))
    antd_tooltip = cast(Any, _component_by_id(badges, "usage-antd-version-tooltip"))

    assert isinstance(library_button, dac.Button)
    assert isinstance(library_tooltip, dac.Tooltip)
    assert library_button.children == f"dash-antd-components {LIBRARY_VERSION}"
    assert library_tooltip.title == f"dash-antd-components {LIBRARY_VERSION}"
    assert isinstance(dash_badge, dac.Button)
    assert isinstance(fastapi_badge, dac.Button)
    assert isinstance(antd_badge, dac.Button)
    assert isinstance(dash_tooltip, dac.Tooltip)
    assert isinstance(fastapi_tooltip, dac.Tooltip)
    assert isinstance(antd_tooltip, dac.Tooltip)
    assert dash_badge.children == f"Dash {DASH_VERSION}"
    assert fastapi_badge.children == f"FastAPI {FASTAPI_VERSION}"
    assert antd_badge.children == f"Ant Design {ANTD_VERSION}"
    assert dash_tooltip.title == f"Dash {DASH_VERSION}"
    assert fastapi_tooltip.title == f"FastAPI {FASTAPI_VERSION}"
    assert antd_tooltip.title == f"Ant Design {ANTD_VERSION}"
    assert library_button.type == dash_badge.type == fastapi_badge.type == antd_badge.type == "text"
    assert isinstance(library_button.icon, dac.Icon)
    assert isinstance(dash_badge.icon, dac.Icon)
    assert isinstance(fastapi_badge.icon, dac.Icon)
    assert isinstance(antd_badge.icon, dac.Icon)
    assert library_button.icon.children.src.endswith("/assets/images/logo.svg")
    assert dash_badge.icon.children.children[0].src.endswith("/assets/images/plotly-mark-black.svg")
    assert dash_badge.icon.children.children[1].src.endswith("/assets/images/plotly-mark-white.svg")
    assert dash_badge.icon.children.children[0].className == "size-full dark:hidden!"
    assert dash_badge.icon.children.children[1].className == "hidden! size-full dark:block!"
    assert fastapi_badge.icon.children.src.endswith("/assets/images/fastapi.svg")
    assert antd_badge.icon.children.src.endswith("/assets/images/ant-design-logo.svg")
    assert {
        library_button.icon.className,
        dash_badge.icon.className,
        fastapi_badge.icon.className,
        antd_badge.icon.className,
    } == {"size-4 shrink-0"}
    assert dash_badge.icon.style["fontSize"] == 16
    assert fastapi_badge.icon.style["fontSize"] == 16
    assert antd_badge.icon.style["fontSize"] == 16
    assert dash_badge.href == "https://dash.plotly.com/"
    assert fastapi_badge.href == "https://fastapi.tiangolo.com/"
    assert antd_badge.href == "https://ant.design/"


def test_overview_documents_mcp_setup_and_usage():
    overview_layout = overview("en-us")
    agent_select = cast(Any, _component_by_id(overview_layout, "overview-mcp-agent"))
    agent_data = cast(Any, _component_by_id(overview_layout, "overview-mcp-agent-data"))
    command = cast(Any, _component_by_id(overview_layout, "overview-mcp-command"))
    prompt = cast(Any, _component_by_id(overview_layout, "overview-mcp-prompt"))

    assert agent_select.value == "codex"
    assert [option["value"] for option in agent_select.options] == ["codex", "claude", "gemini", "opencode"]
    assert command.code == CODEX_MCP_COMMAND
    assert agent_data.data["claude"]["command"] == CLAUDE_MCP_COMMAND
    assert agent_data.data["gemini"]["command"] == GEMINI_MCP_COMMAND
    assert agent_data.data["opencode"]["command"] == OPENCODE_MCP_COMMAND
    assert "Button" in prompt.code
    assert "dash-antd-components-docs MCP" in prompt.code


def test_overview_localizes_every_mcp_agent_guide():
    for locale in ("zh-cn", "en-us"):
        overview_layout = overview(locale)
        agent_data = cast(Any, _component_by_id(overview_layout, "overview-mcp-agent-data"))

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


def test_extension_pages_are_flat_sidebar_items():
    app = Dash(__name__)
    extension_group = next(item for item in sidebar_items(app) if item["key"] == "group-extensions")

    assert [item["key"] for item in extension_group["children"]] == [
        "chart",
        "infographic",
        "sheet",
        "fragment",
        "lottie",
        "pdf",
        "markdown",
        "prism",
        "countdown",
        "count-up",
        "dnd-kit",
        "event-source",
        "socket-io",
        "img-crop",
        "top-progress",
    ]
    assert all("children" not in item for item in extension_group["children"])


def test_initial_chrome_tracks_the_language_of_localized_content():
    app = Dash(__name__)
    configure_dash(app)
    cast(Any, _component_by_id(app.layout, "sidebar-menu"))
    search = cast(Any, _component_by_id(app.layout, "search-query"))

    assert getattr(search, "data-locale") == "zh-cn"
    callback = next(
        value
        for key, value in app.callback_map.items()
        if "sidebar-menu.items" in key and "search-query.data-locale" in key
    )
    assert callback["inputs"] == [{"id": "locale", "property": "data"}]
    breadcrumb_callback = next(value for key, value in app.callback_map.items() if "page-header.items" in key)
    assert breadcrumb_callback["inputs"] == [
        {"id": "route", "property": "data"},
        {"id": "locale", "property": "data"},
    ]


def test_chrome_switch_icons_use_icon_components():
    language_icon = language_switch_icon()
    theme_icon = theme_switch_icon()
    direction_icon = direction_switch_icon("rtl")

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
