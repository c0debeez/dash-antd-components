# ruff: noqa: E501

"""Root Dash documentation layout."""

from __future__ import annotations

from dash import Dash, dcc, html

import dash_antd_components as dac

from ...callbacks import register_callbacks
from ...metadata import ANTD_VERSION, DASH_VERSION, FASTAPI_VERSION
from ...utils.i18n import text
from .chrome import (
    _breadcrumb,
    _direction_switch_icon,
    _language_switch_icon,
    _search_items,
    _sidebar_items,
    _theme_menu,
    _theme_switch_icon,
)
from .common import (
    CLIENT_ERROR_SINK_ID,
    CLIENT_ERROR_STORE_ID,
    ERROR_FRAGMENT_ID,
    FONT_FAMILY,
    HEADER_ICON_BUTTON_STYLE,
)
from .common import (
    aria as _aria,
)
from .common import (
    data_attributes as _data,
)
from .overview import _overview


def _technology_badges(app: Dash):
    button_class = "h-8! w-8! p-0!"
    icon_class = "size-4 shrink-0"
    icon_style = {"fontSize": 16}
    return dac.Flex(
        [
            dac.Tooltip(
                dac.Button(
                    id="usage-dash-version",
                    type="text",
                    icon=dac.Icon(
                        html.Span(
                            [
                                html.Img(
                                    src=app.get_asset_url("images/plotly-mark-black.svg"),
                                    alt="",
                                    className="size-full dark:hidden!",
                                ),
                                html.Img(
                                    src=app.get_asset_url("images/plotly-mark-white.svg"),
                                    alt="",
                                    className="hidden! size-full dark:block!",
                                ),
                            ],
                            className="block size-full",
                        ),
                        className=icon_class,
                        style=icon_style,
                    ),
                    href="https://dash.plotly.com/",
                    target="_blank",
                    **_aria(label=f"Dash {DASH_VERSION}"),
                    className=button_class,
                ),
                id="usage-dash-version-tooltip",
                title=f"Dash {DASH_VERSION}",
                placement="bottom",
            ),
            dac.Tooltip(
                dac.Button(
                    id="usage-fastapi-version",
                    type="text",
                    icon=dac.Icon(
                        html.Img(
                            src=app.get_asset_url("images/fastapi.svg"),
                            alt="",
                            className="size-full",
                        ),
                        className=icon_class,
                        style=icon_style,
                    ),
                    href="https://fastapi.tiangolo.com/",
                    target="_blank",
                    **_aria(label=f"FastAPI {FASTAPI_VERSION}"),
                    className=button_class,
                ),
                id="usage-fastapi-version-tooltip",
                title=f"FastAPI {FASTAPI_VERSION}",
                placement="bottom",
            ),
            dac.Tooltip(
                dac.Button(
                    id="usage-antd-version",
                    type="text",
                    icon=dac.Icon(
                        html.Img(
                            src=app.get_asset_url("images/ant-design-logo.svg"),
                            alt="",
                            className="size-full",
                        ),
                        className=icon_class,
                        style=icon_style,
                    ),
                    href="https://ant.design/",
                    target="_blank",
                    **_aria(label=f"Ant Design {ANTD_VERSION}"),
                    className=button_class,
                ),
                id="usage-antd-version-tooltip",
                title=f"Ant Design {ANTD_VERSION}",
                placement="bottom",
            ),
        ],
        id="usage-build-info",
        gap=4,
        align="center",
        className="hidden shrink-0 xl:flex",
    )


def _index_string():
    return r"""<!DOCTYPE html>
<html>
  <head>
    {%metas%}<title>{%title%}</title>{%favicon%}{%css%}
    <script>
      (() => {
        try {
          const storageKey = 'usage-preferences';
          let stored = null;
          try {
            stored = JSON.parse(localStorage.getItem(storageKey) || 'null');
          } catch (_) {
            localStorage.removeItem(storageKey);
          }
          const storedLocale = stored?.locale === 'en-us' || stored?.locale === 'zh-cn'
            ? stored.locale
            : null;
          const browserLanguages = navigator.languages?.length
            ? navigator.languages
            : [navigator.language || 'zh-cn'];
          const browserLocale = browserLanguages
            .map((locale) => String(locale).toLowerCase())
            .find((locale) => /^(en|zh)(-|$)/.test(locale));
          const value = Object.assign(
            {theme: 'system', compact: false, happy: false, direction: 'ltr'},
            stored || {},
            {locale: storedLocale || (browserLocale?.startsWith('en') ? 'en-us' : 'zh-cn')}
          );
          if (!storedLocale) localStorage.setItem(storageKey, JSON.stringify(value));
          const selectedTheme = value?.theme || 'system';
          const compact = Boolean(value?.compact);
          const happy = Boolean(value?.happy);
          const dark = selectedTheme === 'dark' || (
            selectedTheme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches
          );
          document.documentElement.classList.toggle('dark', dark);
          document.documentElement.classList.toggle('light', !dark);
          document.documentElement.classList.toggle('compact', compact);
          document.documentElement.classList.toggle('happy-work', happy);
          document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
          document.documentElement.lang = value.locale;
          document.documentElement.dir = value?.direction === 'rtl' ? 'rtl' : 'ltr';
          document.documentElement.classList.toggle(
            'usage-standalone',
            window.location.pathname.includes('/examples/')
          );
        } catch (_) {}
      })();
    </script>
    <style>:root{--scroll:#eaeaea;--usage-layout-bg:#f5f5f5} :root.dark{--scroll:#424242;--usage-layout-bg:#000} *{scrollbar-width:thin;scrollbar-color:var(--scroll) transparent;overscroll-behavior-x:contain} html,body{height:100%;overflow:hidden;background:var(--usage-layout-bg)} :root .ant-layout{--ant-layout-body-bg:var(--usage-layout-bg);background:var(--usage-layout-bg)} :root.usage-standalone #usage-sider,:root.usage-standalone #usage-header{display:none!important} :root #usage-content[data-route-ready="false"]{visibility:hidden} :root.usage-standalone #usage-content-scroll{padding-top:1.25rem!important}</style>
  </head>
  <body>
  {%app_entry%}
   <footer>{%config%}{%scripts%}{%renderer%}</footer></body>
</html>"""


def configure_dash(app: Dash) -> None:
    """Configure the shared Dash extension layout and callbacks."""
    app.index_string = _index_string()
    app.layout = dac.StyleProvider(
        html.Div(
            [
                dac.TopProgress(id="usage-top-progress"),
                dac.ConfigProvider(
                    dac.App(
                        dac.Layout(
                            [
                                dcc.Location(id="usage-location", refresh="callback-nav"),
                                dcc.Store(
                                    id="usage-preferences",
                                    data={
                                        "theme": "system",
                                        "compact": False,
                                        "happy": False,
                                        "locale": "zh-cn",
                                        "direction": "ltr",
                                    },
                                    storage_type="local",
                                ),
                                dcc.Store(
                                    id="usage-locale",
                                    data="zh-cn",
                                ),
                                dcc.Store(
                                    id="usage-route",
                                    data={"kind": "overview", "key": None},
                                ),
                                dac.Sider(
                                    html.Div(
                                        [
                                            html.Div(
                                                [
                                                    html.Img(
                                                        src=app.get_asset_url("images/logo.svg"),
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
                                                theme="dark",
                                                mode="inline",
                                                defaultSelectedKeys=["overview"],
                                                defaultOpenKeys=[],
                                                triggerSubMenuAction="click",
                                                className=(
                                                    "min-h-0 flex-1 overflow-x-hidden overflow-y-auto border-0 "
                                                    "bg-transparent px-2 pb-16 ![scrollbar-width:none] "
                                                    "[&::-webkit-scrollbar]:!hidden"
                                                ),
                                            ),
                                            html.Div(
                                                dac.Tooltip(
                                                    dac.Button(
                                                        id="usage-sider-trigger",
                                                        type="text",
                                                        block=True,
                                                        icon=dac.Icon(icon="menu-fold-outlined"),
                                                        className=(
                                                            "h-12 justify-center bg-transparent text-slate-400 hover:text-white ml-4"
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
                                    width=280,
                                    collapsedWidth=80,
                                    collapsed=False,
                                    collapsible=True,
                                    trigger=None,
                                    theme="dark",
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
                                                    className=(
                                                        "min-w-0 flex-1 overflow-hidden whitespace-nowrap "
                                                        "[&_ol]:!flex-nowrap [&_ol]:overflow-hidden "
                                                        "[&_ol>li]:min-w-0 "
                                                        "[&_.ant-breadcrumb-link]:block "
                                                        "[&_.ant-breadcrumb-link]:truncate"
                                                    ),
                                                ),
                                                html.Div(
                                                    [
                                                        dac.Input(
                                                            id="usage-search-query",
                                                            value="",
                                                            placeholder=text("search_placeholder", "zh-cn"),
                                                            allowClear=True,
                                                            autoFocus=False,
                                                            debounce=150,
                                                            prefix=dac.Icon(
                                                                id="usage-search-input-icon",
                                                                icon="search-outlined",
                                                                className="max-md:hidden",
                                                                style={"fontSize": 16, "width": 16, "height": 16},
                                                            ),
                                                            className="w-full",
                                                        ),
                                                        html.Div(
                                                            dac.Menu(
                                                                id="usage-search-results",
                                                                items=_search_items(app, "zh-cn"),
                                                                activeKey="button",
                                                                selectedKeys=["button"],
                                                                selectable=True,
                                                                className=(
                                                                    "max-h-[360px] overflow-x-hidden overflow-y-auto "
                                                                    "border-0 px-2 py-2 "
                                                                    "[&_.ant-menu-item]:!my-0.5 "
                                                                    "[&_.ant-menu-item]:!h-10 "
                                                                    "[&_.ant-menu-item]:!leading-10"
                                                                ),
                                                            ),
                                                            id="usage-search-results-panel",
                                                            hidden=True,
                                                            className=(
                                                                "absolute left-0 right-0 top-[calc(100%+8px)] "
                                                                "z-[1300] overflow-hidden rounded-lg border "
                                                                "border-solid border-slate-200 bg-white shadow-xl "
                                                                "dark:border-[#303030] dark:bg-[#141414]"
                                                            ),
                                                        ),
                                                    ],
                                                    id="usage-search-container",
                                                    className=(
                                                        "relative z-10 hidden min-w-0 flex-1 "
                                                        "md:absolute md:left-1/2 md:top-1/2 md:block "
                                                        "md:w-[min(34rem,38vw)] md:-translate-x-1/2 "
                                                        "md:-translate-y-1/2 xl:w-[min(28rem,30vw)]"
                                                    ),
                                                ),
                                                _technology_badges(app),
                                                dac.Space(
                                                    [
                                                        dac.Tooltip(
                                                            dac.Button(
                                                                id="usage-search-button-mobile",
                                                                icon=dac.Icon(
                                                                    icon="search-outlined",
                                                                    style={"fontSize": 16, "width": 16, "height": 16},
                                                                ),
                                                                type="text",
                                                                className=(
                                                                    "!inline-flex !h-8 !w-8 !items-center !justify-center "
                                                                    "!-translate-y-[3px] !p-0"
                                                                ),
                                                                **_aria(
                                                                    label=text("search_tooltip", "zh-cn"),
                                                                    controls="usage-search-container",
                                                                    expanded=False,
                                                                ),
                                                            ),
                                                            id="usage-search-tooltip",
                                                            title=text("search_tooltip", "zh-cn"),
                                                        ),
                                                        dac.Tooltip(
                                                            dac.Button(
                                                                id="usage-language-trigger",
                                                                icon=_language_switch_icon(),
                                                                type="text",
                                                                className="h-8! w-8! px-3.75! py-0!",
                                                                style=HEADER_ICON_BUTTON_STYLE,
                                                            ),
                                                            id="usage-language-tooltip",
                                                            title=text("language_tooltip", "zh-cn"),
                                                        ),
                                                        dac.Tooltip(
                                                            dac.Button(
                                                                id="usage-direction-trigger",
                                                                icon=_direction_switch_icon(),
                                                                type="text",
                                                                className="h-8! w-8! px-3.75! py-0!",
                                                                style=HEADER_ICON_BUTTON_STYLE,
                                                            ),
                                                            id="usage-direction-tooltip",
                                                            title=text("direction_ltr_tooltip", "zh-cn"),
                                                        ),
                                                        dac.Dropdown(
                                                            dac.Button(
                                                                id="usage-theme-trigger",
                                                                icon=_theme_switch_icon(),
                                                                type="text",
                                                                className="h-8! w-8! px-3.75! py-0!",
                                                                style=HEADER_ICON_BUTTON_STYLE,
                                                            ),
                                                            id="usage-theme-menu",
                                                            menu=_theme_menu("zh-cn", "system"),
                                                            placement="bottomRight",
                                                            trigger=["hover"],
                                                        ),
                                                    ],
                                                    align="center",
                                                    className=(
                                                        "shrink-0 "
                                                        "[&_.ant-space-item]:flex "
                                                        "[&_.ant-space-item]:h-8 "
                                                        "[&_.ant-space-item]:items-center "
                                                        "md:[&_#usage-search-button-mobile]:!hidden "
                                                        "[&_.ant-btn]:!inline-flex "
                                                        "[&_.ant-btn]:!h-8 "
                                                        "[&_.ant-btn]:!w-8 "
                                                        "[&_.ant-btn]:!items-center "
                                                        "[&_.ant-btn]:!justify-center "
                                                        "[&_.ant-btn]:!p-0"
                                                    ),
                                                ),
                                            ],
                                            id="usage-header",
                                            className=(
                                                "usage-glass-header relative z-[1200] "
                                                "flex h-16 shrink-0 items-center gap-2 "
                                                "justify-between border-0 border-b "
                                                "border-solid border-slate-200 bg-white/70 px-3 shadow-sm md:px-5 "
                                                "dark:border-[#303030] dark:bg-[#141414]/70"
                                            ),
                                        ),
                                        dac.Content(
                                            dac.HappyProvider(
                                                html.Main(
                                                    id="usage-content",
                                                    children=_overview(get_relative_path=app.get_relative_path),
                                                    **_data(route_ready="false"),
                                                ),
                                                id="usage-happy-provider",
                                                disabled=True,
                                            ),
                                            id="usage-content-scroll",
                                            className=("min-h-0 flex-1 overflow-y-auto bg-slate-50 p-5 md:p-8 dark:bg-[#0f0f0f]"),
                                        ),
                                    ],
                                    className="relative h-screen min-w-0",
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
                                            theme="system",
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
                                                    theme="system",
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
                                    rootClassName="usage-demo-code-modal",
                                    style={"top": 0, "paddingBottom": 0},
                                    styles={
                                        "mask": {"top": "4rem"},
                                        "wrapper": {
                                            "top": "4rem",
                                            "height": "calc(100vh - 4rem)",
                                            "padding": "1.5rem 0",
                                            "overflow": "hidden",
                                            "boxSizing": "border-box",
                                        },
                                        "container": {
                                            "display": "flex",
                                            "maxHeight": "calc(100vh - 7rem)",
                                            "flexDirection": "column",
                                            "overflow": "hidden",
                                        },
                                        "body": {
                                            "minHeight": 0,
                                            "overflowY": "auto",
                                        },
                                    },
                                ),
                                dcc.Store(id=CLIENT_ERROR_STORE_ID),
                                html.Div(id=CLIENT_ERROR_SINK_ID, hidden=True),
                                dac.Fragment(id=ERROR_FRAGMENT_ID),
                            ],
                            className="h-screen overflow-hidden",
                        ),
                        component="div",
                    ),
                    id="usage-config-provider",
                    direction="ltr",
                    locale="zh-cn",
                    theme={
                        "token": {
                            "fontFamily": FONT_FAMILY,
                        }
                    },
                ),
            ],
        ),
        layer=True,
    )

    register_callbacks(app)
