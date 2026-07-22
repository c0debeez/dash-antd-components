from __future__ import annotations

from pathlib import Path
from urllib.parse import urlsplit

from dash import ALL, Dash, Input, Output, State, ctx, dcc, html, no_update
from flask import has_request_context, request

import dash_antd_components as dac

from .catalog import CATEGORY_ICONS, CATEGORY_TITLES, PAGES, PAGES_BY_KEY
from .documents import demo_card, document_search_index, render_document
from .examples import DEMOS, register_callbacks
from .i18n import category_title, normalize_locale, page_title, text

ROOT = Path(__file__).resolve().parents[1]

SIDEBAR_MENU_THEME = {
    "darkItemBg": "#111d35",
    "darkPopupBg": "#111d35",
    "darkSubMenuItemBg": "#0c172b",
}


def _sidebar_items(app, locale="zh-cn"):
    groups = []
    for category in CATEGORY_TITLES:
        pages = sorted((page for page in PAGES if page.category == category), key=lambda item: item.order)
        groups.append(
            {
                "key": f"group-{category}",
                "label": category_title(category, locale, CATEGORY_TITLES),
                "icon": dac.Icon(icon=CATEGORY_ICONS[category]),
                "children": [
                    {
                        "key": page.key,
                        "label": page_title(page, locale),
                        "href": app.get_relative_path(f"/components/{page.key}"),
                    }
                    for page in pages
                ],
            }
        )
    return [
        {
            "key": "overview",
            "label": text("overview", locale),
            "icon": dac.Icon(icon="DashboardOutlined"),
            "href": app.get_relative_path("/"),
        },
        *groups,
    ]


def _breadcrumb(app, key=None, locale="zh-cn"):
    items = [
        {
            "key": "home",
            "title": dac.Space([dac.Icon(icon="DashboardOutlined"), text("overview", locale)], size="small"),
            "href": app.get_relative_path("/"),
        }
    ]
    if key and key in PAGES_BY_KEY:
        page = PAGES_BY_KEY[key]
        items.extend(
            [
                {
                    "key": page.category,
                    "title": dac.Space(
                        [
                            dac.Icon(icon=CATEGORY_ICONS[page.category]),
                            category_title(page.category, locale, CATEGORY_TITLES),
                        ],
                        size="small",
                    ),
                },
                {
                    "key": key,
                    "title": dac.Space([dac.Icon(icon=page.icon), page_title(page, locale)], size="small"),
                },
            ]
        )
    return items


def _overview(locale="zh-cn"):
    return html.Div(
        [
            dac.Title("Dash Ant Design", level=2),
            dac.Paragraph(text("overview_description", locale), type="secondary"),
            dac.Empty(description=text("overview_empty", locale), className="py-24"),
        ],
        className="mx-auto w-full max-w-[1680px]",
    )


def _requested_example_id():
    if not has_request_context():
        return None
    candidates = [request.path]
    if request.referrer:
        candidates.append(urlsplit(request.referrer).path)
    for path in candidates:
        if "/examples/" in path:
            return path.rstrip("/").rsplit("/", 1)[-1]
    return None


def _find_component(component, component_id):
    if getattr(component, "id", None) == component_id:
        return component
    children = getattr(component, "children", None)
    if not isinstance(children, (list, tuple)):
        children = [children] if children is not None else []
    for child in children:
        match = _find_component(child, component_id)
        if match is not None:
            return match
    return None


def _index_string():
    return r"""<!DOCTYPE html>
<html>
  <head>
    {%metas%}<title>{%title%}</title>{%favicon%}{%css%}
    <script>
      (() => {
        try {
          const value = JSON.parse(localStorage.getItem('usage-preferences') || 'null');
          const dark = value?.theme === 'dark';
          document.documentElement.classList.toggle('dark', dark);
          document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
          document.documentElement.lang = value?.locale === 'en-us' ? 'en-us' : 'zh-cn';
        } catch (_) {}
      })();
    </script>
    <style>
      :root{--scroll:#eaeaea;--usage-layout-bg:#f5f5f5}
      :root.dark{--scroll:#424242;--usage-layout-bg:#000}
      *{scrollbar-width:thin;scrollbar-color:var(--scroll) transparent;overscroll-behavior-x:contain}
      html,body{height:100%;overflow:hidden;background:var(--usage-layout-bg)}
      :root .ant-layout{--ant-layout-body-bg:var(--usage-layout-bg);background:var(--usage-layout-bg)}
    </style>
  </head>
  <body>{%app_entry%}
    <footer>{%config%}{%scripts%}{%renderer%}</footer></body>
</html>"""


def create_app():
    app = Dash(
        __name__,
        assets_folder=str(ROOT / "assets"),
        update_title="",
        suppress_callback_exceptions=True,
        title="Dash Ant Design 组件文档",
    )
    app.index_string = _index_string()
    app.layout = dac.StyleProvider(
        html.Div(
            [
                dac.TopProgress(id="usage-top-progress"),
                dac.ConfigProvider(
                    dac.Layout(
                        [
                            dcc.Location(id="usage-location", refresh="callback-nav"),
                            dcc.Store(
                                id="usage-preferences",
                                data={"theme": "light", "locale": "zh-cn"},
                                storage_type="local",
                            ),
                            dac.Sider(
                                html.Div(
                                    [
                                        html.Div(
                                            [
                                                html.Img(
                                                    src=app.get_asset_url("dash-ant-design-logo.svg"),
                                                    className="size-10 shrink-0",
                                                ),
                                                html.Div(
                                                    [
                                                        html.Span("Dash", className="font-bold text-white"),
                                                        html.Span("Ant Design", className="font-medium text-blue-300"),
                                                    ],
                                                    className=(
                                                        "flex items-baseline gap-1.5 whitespace-nowrap "
                                                        "[.ant-layout-sider-collapsed_&]:hidden"
                                                    ),
                                                ),
                                            ],
                                            className="flex h-16 items-center gap-3 px-5",
                                        ),
                                        dac.Menu(
                                            id="usage-sidebar-menu",
                                            items=_sidebar_items(app, "zh-cn"),
                                            mode="inline",
                                            theme="dark",
                                            defaultSelectedKeys=["overview"],
                                            defaultOpenKeys=[],
                                            triggerSubMenuAction="click",
                                            className=(
                                                "min-h-0 flex-1 overflow-x-hidden overflow-y-auto border-0 "
                                                "bg-transparent px-2 pb-16"
                                            ),
                                        ),
                                        html.Div(
                                            dac.Tooltip(
                                                dac.Button(
                                                    id="usage-sider-trigger",
                                                    type="text",
                                                    block=True,
                                                    icon=dac.Icon(icon="MenuFoldOutlined"),
                                                    onClick={"function": "layout.toggleSider"},
                                                    className=(
                                                        "h-12 justify-center bg-transparent text-slate-400 "
                                                        "hover:text-white ml-6"
                                                    ),
                                                ),
                                                id="usage-sider-tooltip",
                                                title=text("collapse_menu", "zh-cn"),
                                                placement="right",
                                            ),
                                            className=(
                                                "absolute bottom-0 left-0 w-full border-0 border-t border-solid "
                                                "border-white/10 bg-[#111d35] p-2"
                                            ),
                                        ),
                                    ],
                                    className="relative flex h-screen min-h-0 flex-col overflow-hidden",
                                ),
                                id="usage-sider",
                                width=250,
                                collapsedWidth=80,
                                collapsed=False,
                                collapsible=True,
                                trigger=None,
                                persistence=True,
                                persisted_props=["collapsed"],
                                persistence_type="local",
                                className="h-screen overflow-hidden",
                                style={"background": "#111d35"},
                            ),
                            dac.Layout(
                                [
                                    dac.Header(
                                        [
                                            dac.Breadcrumb(
                                                id="page-header",
                                                items=_breadcrumb(app, locale="zh-cn"),
                                                className="min-w-0",
                                            ),
                                            dac.Space(
                                                [
                                                    dac.Tooltip(
                                                        dac.Space(
                                                            [
                                                                dac.Button(
                                                                    id="usage-search-button-mobile",
                                                                    icon=dac.Icon(icon="SearchOutlined"),
                                                                    type="text",
                                                                    onClick={"function": "search.open"},
                                                                    className=(
                                                                        "!h-9 !w-9 justify-center border border-solid "
                                                                        "border-slate-200 md:!hidden dark:border-[#424242]"
                                                                    ),
                                                                ),
                                                                dac.Button(
                                                                    html.Div(
                                                                        [
                                                                            html.Span(
                                                                                text("search_short", "zh-cn"),
                                                                                id="usage-search-label",
                                                                                className=(
                                                                                    "min-w-0 flex-1 truncate text-left "
                                                                                    "text-slate-400"
                                                                                ),
                                                                            ),
                                                                            html.Kbd(
                                                                                "Ctrl K",
                                                                                className=(
                                                                                    "shrink-0 rounded border border-solid "
                                                                                    "ml-2 border-slate-200 bg-slate-50"
                                                                                    "py-0.5 text-xs text-slate-400 "
                                                                                    "dark:border-[#424242] "
                                                                                    "dark:bg-[#1f1f1f]"
                                                                                ),
                                                                            ),
                                                                        ],
                                                                        className=(
                                                                            "flex min-w-0 flex-1 items-center "
                                                                            "justify-between "
                                                                            "gap-2 overflow-hidden"
                                                                        ),
                                                                    ),
                                                                    id="usage-search-button",
                                                                    icon=dac.Icon(icon="SearchOutlined"),
                                                                    type="text",
                                                                    onClick={"function": "search.open"},
                                                                    className=(
                                                                        "!hidden !h-9 !w-72 justify-start overflow-hidden "
                                                                        "border border-solid "
                                                                        "border-slate-200 md:!inline-flex "
                                                                        "dark:border-[#424242]"
                                                                    ),
                                                                ),
                                                            ],
                                                            size=0,
                                                        ),
                                                        id="usage-search-tooltip",
                                                        title=text("search_tooltip", "zh-cn"),
                                                    ),
                                                    dac.Tooltip(
                                                        dac.Button(
                                                            id="usage-language-trigger",
                                                            icon=dac.Icon(icon="TranslationOutlined"),
                                                            shape="circle",
                                                            type="text",
                                                        ),
                                                        id="usage-language-tooltip",
                                                        title=text("language_tooltip", "zh-cn"),
                                                    ),
                                                    dac.Dropdown(
                                                        dac.Button(
                                                            id="usage-theme-trigger",
                                                            icon=dac.Icon(icon="SunOutlined"),
                                                            shape="circle",
                                                            type="text",
                                                        ),
                                                        id="usage-theme-menu",
                                                        menu={
                                                            "items": [
                                                                {
                                                                    "key": "theme-light",
                                                                    "icon": dac.Icon(icon="SunOutlined"),
                                                                    "label": text("light_theme", "zh-cn"),
                                                                },
                                                                {
                                                                    "key": "theme-dark",
                                                                    "icon": dac.Icon(icon="MoonOutlined"),
                                                                    "label": text("dark_theme", "zh-cn"),
                                                                },
                                                            ]
                                                        },
                                                        trigger=["click"],
                                                    ),
                                                ],
                                                align="center",
                                            ),
                                        ],
                                        id="usage-header",
                                        className=(
                                            "z-[1200] flex h-16 items-center justify-between border-0 border-b "
                                            "border-solid border-slate-200 bg-white/80 px-5 backdrop-blur-xl "
                                            "dark:border-[#303030] dark:bg-[#141414]/80"
                                        ),
                                    ),
                                    dac.Content(
                                        html.Main(id="usage-content", children=_overview()),
                                        className="min-h-0 flex-1 overflow-y-auto bg-slate-50 p-5 md:p-8 dark:bg-[#0f0f0f]",
                                    ),
                                ],
                                className="h-screen min-w-0",
                            ),
                            dac.Modal(
                                [
                                    dac.Input(
                                        id="usage-search-query",
                                        value="",
                                        placeholder=text("search_placeholder", "zh-cn"),
                                        allowClear=True,
                                        autoFocus=True,
                                        debounce=150,
                                        size="large",
                                        className="!h-10 w-full",
                                    ),
                                    dac.Menu(
                                        id="usage-search-results",
                                        items=[
                                            {
                                                "key": item["key"],
                                                "label": item["label"],
                                                "extra": item["category"],
                                            }
                                            for item in document_search_index(app.get_relative_path, "zh-cn")[:8]
                                        ],
                                        selectable=True,
                                        className="mt-3 max-h-[420px] overflow-y-auto border-0",
                                    ),
                                ],
                                id="usage-search-modal",
                                title=text("search_title", "zh-cn"),
                                open=False,
                                footer=None,
                                width=640,
                            ),
                            dac.Modal(
                                [
                                    dac.Title("Python", level=5),
                                    dac.Prism(
                                        id="usage-demo-code-prism",
                                        language="python",
                                        code="",
                                        showLineNumbers=True,
                                        copyable=True,
                                        wrapLongLines=True,
                                    ),
                                    html.Div(
                                        [
                                            dac.Title("JavaScript", level=5),
                                            dac.Prism(
                                                id="usage-demo-js-prism",
                                                language="javascript",
                                                code="",
                                                showLineNumbers=True,
                                                copyable=True,
                                            ),
                                        ],
                                        id="usage-demo-js-section",
                                        hidden=True,
                                    ),
                                ],
                                id="usage-demo-code-modal",
                                title=text("code_title", "zh-cn"),
                                open=False,
                                footer=None,
                                width=900,
                            ),
                        ],
                        className="h-screen overflow-hidden",
                    ),
                    id="usage-config-provider",
                    locale="zh-cn",
                    theme={
                        "components": {
                            "Menu": SIDEBAR_MENU_THEME,
                        }
                    },
                ),
            ],
            className="contents",
        ),
        layer=True,
    )

    _register_app_callbacks(app)
    register_callbacks(app)
    return app


def _register_app_callbacks(app):  # noqa: C901
    @app.callback(
        Output("usage-content", "children"),
        Output("usage-sider", "hidden"),
        Output("usage-header", "hidden"),
        Output("usage-location", "pathname"),
        Input("usage-location", "pathname"),
        Input("usage-location", "hash"),
        Input("usage-preferences", "data"),
        running=[(Output("usage-top-progress", "spinning"), True, False)],
    )
    def render_route(pathname, hash_value, preferences):
        locale = normalize_locale(preferences)
        path = (pathname or "/").rstrip("/") or "/"
        if path == "/":
            return _overview(locale), False, False, no_update
        if "/examples/" in path:
            demo_id = path.rsplit("/", 1)[-1]
            demo = DEMOS.get(demo_id)
            if demo:
                return (
                    html.Div(
                        demo_card(demo, app.get_relative_path, locale),
                        className="mx-auto w-full max-w-5xl p-6",
                    ),
                    True,
                    True,
                    no_update,
                )
        if "/components/" in path:
            key = path.rsplit("/", 1)[-1]
            if key in PAGES_BY_KEY:
                return render_document(key, app.get_relative_path, locale), False, False, no_update
        if path.endswith("/components") and hash_value:
            legacy_key = hash_value.lstrip("#")
            page_key = DEMOS[legacy_key].page if legacy_key in DEMOS else legacy_key
            if page_key in PAGES_BY_KEY:
                return (
                    render_document(page_key, app.get_relative_path, locale),
                    False,
                    False,
                    app.get_relative_path(f"/components/{page_key}"),
                )
        return (
            dac.Result(status="404", title="404", subTitle=text("not_found", locale)),
            False,
            False,
            no_update,
        )

    @app.callback(
        Output("usage-sidebar-menu", "activeKey"),
        Output("usage-sidebar-menu", "selectedKeys"),
        Output("usage-sidebar-menu", "openKeys"),
        Output("page-header", "items"),
        Input("usage-location", "pathname"),
        Input("usage-location", "hash"),
        Input("usage-sider", "collapsed"),
        Input("usage-preferences", "data"),
    )
    def sync_navigation(pathname, hash_value, collapsed, preferences):
        locale = normalize_locale(preferences)
        path = (pathname or "/").rstrip("/")
        if "/components/" in path:
            key = path.rsplit("/", 1)[-1]
        elif path.endswith("/components") and hash_value:
            legacy_key = hash_value.lstrip("#")
            key = DEMOS[legacy_key].page if legacy_key in DEMOS else legacy_key
        else:
            key = "overview"
        if key not in PAGES_BY_KEY:
            key = "overview"
        open_keys = [] if collapsed or key == "overview" else [f"group-{PAGES_BY_KEY[key].category}"]
        return key, [key], open_keys, _breadcrumb(app, None if key == "overview" else key, locale)

    app.clientside_callback(
        """function(activeKey, languageClicks, current) {
            const value = Object.assign({theme:'light', locale:'zh-cn'}, current || {});
            const triggered = dash_clientside.callback_context.triggered_id;
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-light') value.theme = 'light';
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-dark') value.theme = 'dark';
            if (triggered === 'usage-language-trigger') {
                value.locale = value.locale === 'en-us' ? 'zh-cn' : 'en-us';
            }
            document.documentElement.classList.toggle('dark', value.theme === 'dark');
            document.documentElement.style.colorScheme = value.theme;
            return value;
        }""",
        Output("usage-preferences", "data"),
        Input("usage-theme-menu", "activeKey"),
        Input("usage-language-trigger", "n_clicks"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        """function(value) {
            value = Object.assign({theme:'light', locale:'zh-cn'}, value || {});
            const dark = value.theme === 'dark';
            const english = value.locale === 'en-us';
            document.documentElement.lang = value.locale;
            document.title = english ? 'Dash Ant Design Documentation' : 'Dash Ant Design 组件文档';
            const theme = {
                components: {Menu: {
                    darkItemBg: '#111d35',
                    darkPopupBg: '#111d35',
                    darkSubMenuItemBg: '#0c172b'
                }}
            };
            if (dark) theme.algorithm = 'dark';
            return [
                theme,
                dark ? 'dark' : 'light',
                dark ? 'dark' : 'light',
                {namespace:'dash_antd_components',type:'Icon',props:{
                    icon: dark ? 'MoonOutlined' : 'SunOutlined'
                }},
                value.locale
            ];
        }""",
        Output("usage-config-provider", "theme"),
        Output("usage-demo-code-prism", "theme"),
        Output("usage-demo-js-prism", "theme"),
        Output("usage-theme-trigger", "icon"),
        Output("usage-config-provider", "locale"),
        Input("usage-preferences", "data"),
    )

    @app.callback(
        Output("usage-sidebar-menu", "items"),
        Output("usage-search-label", "children"),
        Output("usage-search-tooltip", "title"),
        Output("usage-language-tooltip", "title"),
        Output("usage-language-trigger", "aria-label"),
        Output("usage-theme-menu", "menu"),
        Output("usage-search-query", "placeholder"),
        Output("usage-search-modal", "title"),
        Output("usage-sider-tooltip", "title"),
        Input("usage-preferences", "data"),
    )
    def localize_chrome(preferences):
        locale = normalize_locale(preferences)
        return (
            _sidebar_items(app, locale),
            text("search_short", locale),
            text("search_tooltip", locale),
            text("language_tooltip", locale),
            text("language_tooltip", locale),
            {
                "items": [
                    {
                        "key": "theme-light",
                        "icon": dac.Icon(icon="SunOutlined"),
                        "label": text("light_theme", locale),
                    },
                    {
                        "key": "theme-dark",
                        "icon": dac.Icon(icon="MoonOutlined"),
                        "label": text("dark_theme", locale),
                    },
                ]
            },
            text("search_placeholder", locale),
            text("search_title", locale),
            text("collapse_menu", locale),
        )

    app.clientside_callback(
        """function(collapsed) {
            return {namespace:'dash_antd_components',type:'Icon',props:{
                icon: collapsed ? 'MenuUnfoldOutlined' : 'MenuFoldOutlined'
            }};
        }""",
        Output("usage-sider-trigger", "icon"),
        Input("usage-sider", "collapsed"),
    )

    @app.callback(
        Output("usage-search-results", "items"),
        Input("usage-search-query", "value"),
        Input("usage-preferences", "data"),
    )
    def search_results(value, preferences):
        locale = normalize_locale(preferences)
        search_index = document_search_index(app.get_relative_path, locale)
        query = (value or "").strip().lower()
        matches = [item for item in search_index if not query or query in item["keywords"]][:12]
        if not matches:
            return [{"key": "__empty", "label": text("search_empty", locale), "disabled": True}]
        return [
            {
                "key": item["key"],
                "label": item["label"],
                "extra": item["category"],
            }
            for item in matches
        ]

    @app.callback(
        Output("usage-location", "href"),
        Output("usage-search-modal", "open"),
        Output("usage-search-query", "value"),
        Input("usage-search-results", "n_clicks"),
        State("usage-search-results", "activeKey"),
        prevent_initial_call=True,
    )
    def open_search_result(_, active_key):
        if active_key not in PAGES_BY_KEY:
            return no_update, no_update, no_update
        return app.get_relative_path(f"/components/{active_key}"), False, ""

    @app.callback(
        Output("usage-demo-code-modal", "open"),
        Output("usage-demo-code-modal", "title"),
        Output("usage-demo-code-prism", "code"),
        Output("usage-demo-js-prism", "code"),
        Output("usage-demo-js-section", "hidden"),
        Output({"type": "usage-demo-more", "index": ALL}, "selectedKeys"),
        Input({"type": "usage-demo-more", "index": ALL}, "selectedKeys"),
        Input("usage-demo-code-modal", "n_cancels"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )
    def show_code(_selected_keys, _cancel, preferences):
        locale = normalize_locale(preferences)
        triggered = ctx.triggered_id
        unchanged_dropdowns = [no_update for _ in _selected_keys]
        if triggered == "usage-demo-code-modal":
            return False, no_update, no_update, no_update, no_update, [[] for _ in _selected_keys]
        if not isinstance(triggered, dict):
            return no_update, no_update, no_update, no_update, no_update, unchanged_dropdowns
        demo_id = triggered.get("index")
        selected = ctx.triggered[0].get("value") or []
        demo = DEMOS.get(demo_id)
        if "code" not in selected or demo is None:
            return no_update, no_update, no_update, no_update, no_update, unchanged_dropdowns
        return (
            True,
            f"{demo.title_for(locale)} · {text('code_title', locale)}",
            demo.python_source_for(locale),
            demo.javascript_source_for(locale),
            not bool(demo.javascript_source_for(locale)),
            [[] for _ in _selected_keys],
        )
