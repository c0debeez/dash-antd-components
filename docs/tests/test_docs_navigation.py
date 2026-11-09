from inspect import unwrap
from typing import Any, cast

from dash import Dash, no_update
from src.layouts.app import (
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
from src.layouts.app.app_shell import chrome_labels, sidebar_labels
from src.layouts.app.overview import technology_badges
from src.utils.i18n import document_text
from src.utils.theme import DOCS_DARK_THEME, DOCS_LIGHT_THEME

import dash_antd_components as dac

from .component_helpers import component_props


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


def test_document_loading_uses_skeleton_and_loading_bar_for_route_and_locale_updates():
    app = Dash(__name__)
    configure_dash(app)
    placeholder = cast(Any, _component_by_id(app.layout, "document-placeholder"))
    content = cast(Any, _component_by_id(app.layout, "content"))

    assert all(isinstance(item, dac.Skeleton) for item in component_props(placeholder)["children"])
    assert _component_by_id(app.layout, "document-spin") is None
    assert isinstance(_component_by_id(app.layout, "loading-bar"), dac.LoadingBar)
    assert content.hidden is True
    assert "display" not in placeholder.style
    route_callback = next(item for item in app._callback_list if "content.children" in item["output"])
    assert route_callback["running"] == {
        "running": {
            "loading-bar.spinning": True,
            "document-placeholder.hidden": False,
            "content.hidden": True,
        },
        "runningOff": {
            "loading-bar.spinning": False,
            "document-placeholder.hidden": True,
            "content.hidden": False,
        },
    }


def test_initial_navigation_avoids_redundant_server_responses():
    app = Dash(__name__)
    configure_dash(app)
    navigation = next(item for item in app._callback_list if "sidebar-menu.activeKey" in item["output"])
    localization = next(item for item in app._callback_list if "language-trigger.icon" in item["output"])
    assert navigation["clientside_function"]
    assert localization["clientside_function"]
    assert "language-trigger.icon" not in app.callback_map
    for output in ("route.data", "search-results.items", "page-header.items", "direction-tooltip.title"):
        callback = next(item for item in app._callback_list if output in item["output"])
        assert callback["clientside_function"]

    render = next(unwrap(callback["callback"]) for key, callback in app.callback_map.items() if "content.data-route-ready" in key)
    route = {"kind": "overview", "key": None}
    assert render(route, "zh-cn", "false", "zh-cn") == (no_update, "overview", "zh-cn")
    assert render(route, "en-us", "false", "zh-cn")[0] is not no_update
    assert render(route, "zh-cn", "overview", "zh-cn") == (no_update, no_update, no_update)


def test_api_documentation_uses_an_icon_only_header_button():
    app = Dash(__name__)
    configure_dash(app, dev_tools=True)
    button = _component_by_id(app.layout, "header-api-docs")
    assert _component_by_id(_component_by_id(app.layout, "sider"), "header-api-docs") is None
    props = component_props(button)
    assert props["href"] == app.get_relative_path("/docs")
    assert not props.get("children")
    icon = component_props(props["icon"])
    assert component_props(icon["children"])["style"]["maskImage"] == f"url({app.get_asset_url('images/api-docs.svg')})"
    assert component_props(icon["children"])["style"]["backgroundColor"] == "currentColor"
    assert props["aria-label"] == "API 文档"
    for locale, title in (("zh-cn", "API 文档"), ("en-us", "API Documentation")):
        items = sidebar_items(app, locale)
        assert all(item["key"] != "openapi" for item in items)
        assert all(child["key"] != "openapi" for item in items for child in item.get("children", []))
        assert sidebar_labels(app)[locale]["openapi"] == title


def test_header_displays_library_version_next_to_brand_and_centers_search():
    app = Dash(__name__)
    configure_dash(app, dev_tools=True)
    header = cast(Any, _component_by_id(app.layout, "header"))
    controls = component_props(component_props(header)["children"][2])["children"]
    version = cast(Any, _component_by_id(header, "header-library-version"))
    search_container = cast(Any, _component_by_id(header, "search-container"))

    assert component_props(component_props(header)["children"][0])["children"][2] is version
    assert isinstance(version, dac.Badge)
    assert component_props(version)["count"] == LIBRARY_VERSION
    assert len(component_props(search_container)["children"]) == 1
    assert component_props(controls[1])["children"].id == "language-trigger"
    assert component_props(controls[-1])["children"].id == "header-api-docs"
    assert component_props(component_props(controls[-1])["children"])["type"] == "text"
    assert "items-center" in search_container.className
    assert "md:top-1/2" in search_container.className
    assert "md:-translate-y-1/2" in search_container.className
    assert "fixed inset-x-0 top-0" in header.className
    assert "border-[#e4e8ec]" in header.className
    assert "dark:border-[#262e38]!" in header.className
    assert "bg-white/85!" not in header.className
    assert "dark:bg-[#0d1117]/85!" not in header.className
    assert "dark:text-[#e6edf3]!" in header.className
    layout = cast(Any, _component_by_id(app.layout, "usage-layout"))
    assert "dark:bg-[#0d1117]!" in layout.className
    assert any("dark:bg-[#0d1117]!" in getattr(child, "className", "") for child in component_props(layout)["children"])
    assert _component_by_id(header, "usage-menu-trigger") is None
    assert isinstance(component_props(header)["children"][0], dac.Link)
    assert component_props(header)["children"][0].href == app.get_relative_path("/")
    assert component_props(component_props(header)["children"][0])["children"][0].src.endswith("/assets/images/logo.svg")
    assert (
        component_props(component_props(component_props(header)["children"][0])["children"][1])["children"] == "Dash Ant Design"
    )
    search_input = cast(Any, _component_by_id(header, "search-query"))
    assert "rounded-full!" in search_input.className
    assert "dark:border-[#30363d]! dark:bg-[#161b22]!" in search_input.className
    assert "dark:focus-within:border-[#58a6ff]!" in search_input.className
    assert component_props(search_input.suffix)["id"] == "search-shortcut"
    beam = cast(Any, _component_by_id(header, "search-beam"))
    assert isinstance(beam, dac.BorderBeam)
    assert component_props(beam)["children"] is search_input
    from src.layouts.other.border_beam.layout import GRADIENT_PALETTES

    assert component_props(beam)["color"] == GRADIENT_PALETTES["nebula"]
    assert component_props(beam)["count"] == 1
    assert component_props(beam)["size"] == 32
    content_scroll = cast(Any, _component_by_id(app.layout, "content-scroll"))
    assert component_props(content_scroll)["children"][0].id == "page-header"
    assert content_scroll.style["height"] == "100vh"
    assert "marginTop" not in content_scroll.style
    assert "bg-white" in content_scroll.className
    assert "dark:bg-[#0d1117]" in content_scroll.className
    assert "pt-5!" not in content_scroll.className


def test_demo_code_modal_scrolls_and_wraps_long_lines():
    app = Dash(__name__)
    configure_dash(app)
    modal = cast(Any, _component_by_id(app.layout, "demo-code-modal"))
    python_highlight = cast(Any, _component_by_id(modal, "demo-code-highlight"))
    javascript_highlight = cast(Any, _component_by_id(modal, "demo-js-highlight"))

    assert modal.styles["body"] == {"flex": 1, "minHeight": 0, "overflowY": "auto"}
    for highlight in (python_highlight, javascript_highlight):
        assert highlight.wrapLongLines is True
        assert highlight.style["overscrollBehavior"] == "auto"


def test_sider_uses_light_theme_and_edge_collapse_control():
    app = Dash(__name__)
    configure_dash(app)
    sider = cast(Any, _component_by_id(app.layout, "sider"))
    menu = cast(Any, _component_by_id(sider, "sidebar-menu"))
    edge_control = component_props(component_props(sider)["children"])["children"][-1]

    assert sider.theme == "light"
    assert getattr(menu, "theme", None) is None
    edge_button = component_props(component_props(edge_control)["children"])["children"]
    assert edge_button.id == "sider-trigger"
    assert edge_button.type == "text"
    assert edge_button.shape == "default"
    assert getattr(edge_button, "aria-controls") == "sidebar-menu"
    assert getattr(edge_button, "aria-expanded") == "true"
    assert "-end-3.5" in edge_control.className
    assert "dark:border-[#262e38] dark:bg-[#10151c]!" in sider.className
    assert "dark:bg-[#10151c]!" in menu.className
    assert "dark:[&_.ant-menu-sub]:bg-[#10151c]!" in menu.className
    assert "dark:[&_.ant-menu-item-selected]:bg-[#172940]!" in menu.className
    assert "dark:[&_.ant-menu-item-selected]:text-[#79b8ff]!" in menu.className
    assert "pt-8" not in menu.className
    assert len(component_props(component_props(sider)["children"])["children"]) == 2
    assert sider.style["height"] == "calc(100vh - var(--usage-header-height))"
    assert menu.style["height"] == "100%"
    assert cast(Any, _component_by_id(app.layout, "usage-layout")).hasSider is True


def test_config_provider_uses_dark_layout_theme_tokens():
    app = Dash(__name__)
    configure_dash(app)
    provider = cast(Any, _component_by_id(app.layout, "config-provider"))
    assert provider.theme == DOCS_LIGHT_THEME

    preference_script = next(script for script in app._inline_scripts if "const theme = dark" in script)
    assert "theme.algorithm = algorithms" in preference_script
    assert '"colorBgContainer": "#161b22"' in preference_script
    assert '"colorBgLayout": "#0d1117"' in preference_script
    assert '"colorBgLayout": "#ffffff"' in preference_script
    assert '"lightSiderBg": "#10151c"' in preference_script
    assert '"darkItemSelectedBg": "#172940"' in preference_script


def test_document_palette_text_contrast():
    def luminance(color):
        channels = [int(color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4 for value in channels]
        return sum(value * weight for value, weight in zip(linear, (0.2126, 0.7152, 0.0722), strict=True))

    for theme, keyword in ((DOCS_LIGHT_THEME, "#a6264c"), (DOCS_DARK_THEME, "#f0a4bc")):
        tokens = theme.get("token", {})
        pairs = [
            (tokens["colorText"], tokens["colorBgLayout"]),
            (tokens["colorTextSecondary"], tokens["colorBgLayout"]),
            (tokens["colorText"], tokens["colorInfoBg"]),
            (keyword, tokens["colorBgContainer"]),
        ]
        for foreground, background in pairs:
            lighter, darker = sorted((luminance(foreground), luminance(background)), reverse=True)
            assert (lighter + 0.05) / (darker + 0.05) >= 4.5


def test_overview_displays_dash_version_before_backend_versions():
    overview_layout = overview("en-us")
    header = component_props(overview_layout)["children"][0]
    build_info = _component_by_id(header, "build-info")
    library_button = _component_by_id(header, "usage-library-version")

    assert library_button is None
    assert "Dash, Ant Design, and FastAPI" in component_props(component_props(header)["children"][2])["children"]
    assert build_info is not None
    assert component_props(component_props(build_info)["children"][0])["children"].id == "usage-dash-version"
    assert component_props(component_props(build_info)["children"][1])["children"].id == "usage-fastapi-version"


def test_overview_displays_backend_and_frontend_build_versions():
    badges = technology_badges()
    library_button = _component_by_id(badges, "usage-library-version")
    dash_badge = cast(Any, _component_by_id(badges, "usage-dash-version"))
    fastapi_badge = cast(Any, _component_by_id(badges, "usage-fastapi-version"))
    antd_badge = cast(Any, _component_by_id(badges, "usage-antd-version"))
    dash_tooltip = cast(Any, _component_by_id(badges, "usage-dash-version-tooltip"))
    fastapi_tooltip = cast(Any, _component_by_id(badges, "usage-fastapi-version-tooltip"))
    antd_tooltip = cast(Any, _component_by_id(badges, "usage-antd-version-tooltip"))

    assert library_button is None
    assert isinstance(dash_badge, dac.Button)
    assert isinstance(fastapi_badge, dac.Button)
    assert isinstance(antd_badge, dac.Button)
    assert isinstance(dash_tooltip, dac.Tooltip)
    assert isinstance(fastapi_tooltip, dac.Tooltip)
    assert isinstance(antd_tooltip, dac.Tooltip)
    assert component_props(dash_badge)["children"] == f"Dash {DASH_VERSION}"
    assert component_props(fastapi_badge)["children"] == f"FastAPI {FASTAPI_VERSION}"
    assert component_props(antd_badge)["children"] == f"Ant Design {ANTD_VERSION}"
    assert component_props(dash_tooltip)["title"] == f"Dash {DASH_VERSION}"
    assert component_props(fastapi_tooltip)["title"] == f"FastAPI {FASTAPI_VERSION}"
    assert component_props(antd_tooltip)["title"] == f"Ant Design {ANTD_VERSION}"
    assert (
        component_props(dash_badge)["type"]
        == component_props(fastapi_badge)["type"]
        == component_props(antd_badge)["type"]
        == "text"
    )
    assert isinstance(component_props(dash_badge)["icon"], dac.Icon)
    assert isinstance(component_props(fastapi_badge)["icon"], dac.Icon)
    assert isinstance(component_props(antd_badge)["icon"], dac.Icon)
    assert component_props(component_props(component_props(dash_badge)["icon"])["children"])["children"][0].src.endswith(
        "/assets/images/plotly-mark-black.svg"
    )
    assert component_props(component_props(component_props(dash_badge)["icon"])["children"])["children"][1].src.endswith(
        "/assets/images/plotly-mark-white.svg"
    )
    assert (
        component_props(component_props(component_props(dash_badge)["icon"])["children"])["children"][0].className
        == "size-full dark:hidden!"
    )
    assert (
        component_props(component_props(component_props(dash_badge)["icon"])["children"])["children"][1].className
        == "hidden! size-full dark:block!"
    )
    assert component_props(component_props(component_props(fastapi_badge)["icon"])["children"])["src"].endswith(
        "/assets/images/fastapi.svg"
    )
    assert component_props(component_props(component_props(antd_badge)["icon"])["children"])["src"].endswith(
        "/assets/images/ant-design-logo.svg"
    )
    assert {
        component_props(component_props(dash_badge)["icon"])["className"],
        component_props(component_props(fastapi_badge)["icon"])["className"],
        component_props(component_props(antd_badge)["icon"])["className"],
    } == {"size-4 shrink-0"}
    assert component_props(component_props(dash_badge)["icon"])["style"]["fontSize"] == 16
    assert component_props(component_props(fastapi_badge)["icon"])["style"]["fontSize"] == 16
    assert component_props(component_props(antd_badge)["icon"])["style"]["fontSize"] == 16
    assert component_props(dash_badge)["href"] == "https://dash.plotly.com/"
    assert component_props(fastapi_badge)["href"] == "https://fastapi.tiangolo.com/"
    assert component_props(antd_badge)["href"] == "https://ant.design/"


def test_overview_documents_mcp_setup_and_usage():
    overview_layout = overview("en-us")
    agent_select = cast(Any, _component_by_id(overview_layout, "overview-mcp-agent"))
    agent_data = cast(Any, _component_by_id(overview_layout, "overview-mcp-agent-data"))
    command = cast(Any, _component_by_id(overview_layout, "overview-mcp-command"))
    prompt = cast(Any, _component_by_id(overview_layout, "overview-mcp-prompt"))

    assert agent_select.value == "codex"
    assert [option["value"] for option in agent_select.options] == [
        "codex",
        "claude",
        "gemini",
        "opencode",
    ]
    assert command.code == CODEX_MCP_COMMAND
    assert agent_data.data["claude"]["command"] == CLAUDE_MCP_COMMAND
    assert agent_data.data["gemini"]["command"] == GEMINI_MCP_COMMAND
    assert agent_data.data["opencode"]["command"] == OPENCODE_MCP_COMMAND
    assert "Button" in prompt.code
    assert "dash-antd-components-docs MCP" in prompt.code
    assert prompt.language == "plain"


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


def test_extension_sidebar_excludes_removed_pdf_viewer():
    app = Dash(__name__)
    items = sidebar_items(app)
    extension_group = next(item for item in items if item["key"] == "group-extensions")

    assert [item["key"] for item in extension_group["children"]] == [
        "chart",
        "infographic",
        "sheet",
        "fragment",
        "lottie",
        "audio-player",
        "video-player",
        "markdown",
        "highlight",
        "countdown",
        "count-up",
        "dnd-kit",
        "event-source",
        "socket-io",
        "img-crop",
        "loading-bar",
        "slider-captcha",
        "transition",
    ]
    assert not any(item["key"] == "group-ecosystem" for item in items)
    assert all("children" not in item for item in extension_group["children"])
    assert not any(item["key"] == "pdf" for item in extension_group["children"])


def test_initial_chrome_tracks_the_language_of_localized_content():
    app = Dash(__name__)
    configure_dash(app)
    cast(Any, _component_by_id(app.layout, "sidebar-menu"))
    search = cast(Any, _component_by_id(app.layout, "search-query"))

    assert getattr(search, "data-locale") == "zh-cn"
    callback = next(value for key, value in app.callback_map.items() if "search-query.data-locale" in key)
    assert callback["inputs"] == [{"id": "locale", "property": "data"}]
    menu_callback = next(value for key, value in app.callback_map.items() if "sidebar-menu.items" in key)
    assert menu_callback["inputs"] == [{"id": "locale", "property": "data"}]
    breadcrumb_callback = next(value for key, value in app.callback_map.items() if "page-header.items" in key)
    assert breadcrumb_callback["inputs"] == [
        {"id": "route", "property": "data"},
        {"id": "locale", "property": "data"},
    ]


def test_sidebar_translations_keep_menu_keys_stable():
    app = Dash(__name__)
    labels = sidebar_labels(app)
    chrome = chrome_labels()
    assert labels["zh-cn"].keys() == labels["en-us"].keys()
    assert labels["zh-cn"]["overview"] != labels["en-us"]["overview"]
    assert labels["zh-cn"]["group-extensions"] != labels["en-us"]["group-extensions"]
    assert "group-ecosystem" not in labels["zh-cn"]
    assert chrome["zh-cn"].keys() == chrome["en-us"].keys()


def test_chrome_switch_icons_use_icon_components():
    language_icon = language_switch_icon()
    theme_icon = theme_switch_icon()
    direction_icon = direction_switch_icon("rtl")

    assert isinstance(language_icon, dac.Icon)
    assert component_props(language_icon)["className"] == HEADER_ICON_CLASS
    assert component_props(language_icon)["style"] == {"fontSize": 20}
    assert component_props(component_props(language_icon)["children"])["className"] == "btn-inner relative h-5 w-5"
    assert isinstance(theme_icon, dac.Icon)
    assert component_props(theme_icon)["className"] == HEADER_ICON_CLASS
    assert component_props(theme_icon)["icon"] == "highlight-outlined"
    assert component_props(theme_icon)["style"] == {"fontSize": 16}
    assert isinstance(direction_icon, dac.Icon)
    assert component_props(direction_icon)["className"] == HEADER_ICON_CLASS
    assert component_props(direction_icon)["icon"] == "swap-outlined"
    assert component_props(direction_icon)["style"] == {"fontSize": 16, "transform": "scaleX(-1)"}
