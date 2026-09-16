# ruff: noqa: E501

"""Root Dash documentation layout."""

from __future__ import annotations

from dash import Dash, dcc, html

import dash_antd_components as dac

from ...callbacks import register_callbacks
from ...metadata import LIBRARY_VERSION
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
from .common import aria as _aria
from .common import (
    data_attributes as _data,
)
from .overview import _overview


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
    <style>:root{--scroll:#eaeaea;--usage-layout-bg:#f5f5f5} :root.dark{--scroll:#424242;--usage-layout-bg:#111825} *{scrollbar-width:thin;scrollbar-color:var(--scroll) transparent;overscroll-behavior-x:contain} html,body{height:100%;overflow:hidden;background:var(--usage-layout-bg)} :root .ant-layout{--ant-layout-body-bg:var(--usage-layout-bg);background:var(--usage-layout-bg)} :root.usage-standalone #usage-sider,:root.usage-standalone #usage-header{display:none!important} :root #usage-content[data-route-ready="false"]{visibility:hidden} :root.usage-standalone #usage-content-scroll{padding-top:1.25rem!important}</style>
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
                                            dac.Menu(
                                                id="usage-sidebar-menu",
                                                items=_sidebar_items(app, "zh-cn"),
                                                mode="inline",
                                                defaultSelectedKeys=["overview"],
                                                defaultOpenKeys=[],
                                                triggerSubMenuAction="click",
                                                className=(
                                                    "min-h-0 flex-1 overflow-x-hidden overflow-y-auto border-0 "
                                                    "bg-transparent px-2 pb-4 ![scrollbar-width:none] "
                                                    "[&::-webkit-scrollbar]:!hidden"
                                                ),
                                            ),
                                            html.Div(
                                                dac.Tooltip(
                                                    dac.Button(
                                                        id="usage-sider-trigger",
                                                        type="text",
                                                        shape="circle",
                                                        icon=dac.Icon(
                                                            icon="left-outlined", style={"width": 12, "height": 12}
                                                        ),
                                                        className=(
                                                            "h-6! w-6! min-w-6! p-0! bg-white! "
                                                            "hover:bg-[#f6f8fb]! dark:bg-[#1b2738]! "
                                                            "dark:hover:bg-[#26374c]! "
                                                            "text-gray-500 dark:text-gray-300 "
                                                            "shadow-[0_2px_8px_-2px_rgba(0,0,0,0.05),0_1px_4px_-1px_rgba(25,15,15,0.07),0_0_1px_0_rgba(0,0,0,0.08)] "
                                                            "dark:shadow-[0_2px_8px_-2px_rgba(0,0,0,0.4),0_1px_4px_-1px_rgba(0,0,0,0.24),0_0_0_1px_rgba(255,255,255,0.14)]"
                                                        ),
                                                    ),
                                                    id="usage-sider-tooltip",
                                                    title=text("collapse_menu", "zh-cn"),
                                                    placement="right",
                                                ),
                                                className="absolute -right-3 top-2 z-[1210]",
                                            ),
                                        ],
                                        className="relative flex h-full min-h-0 flex-col",
                                    ),
                                    id="usage-sider",
                                    width=280,
                                    collapsedWidth=80,
                                    breakpoint="md",
                                    collapsed=False,
                                    collapsible=True,
                                    trigger=None,
                                    theme="light",
                                    persistence=True,
                                    persisted_props=["collapsed"],
                                    persistence_type="local",
                                    className=(
                                        "mt-16! h-[calc(100vh-4rem)]! "
                                        "border-r border-solid border-[#e7ebf0] "
                                        "bg-[#f8fafc]! dark:border-[#2d3e55] dark:bg-[#101723]!"
                                    ),
                                ),
                                dac.Layout(
                                    [
                                        dac.Header(
                                            [
                                                dac.Link(
                                                    [
                                                        html.Img(
                                                            src=app.get_asset_url("images/logo.svg"),
                                                            className="size-8 shrink-0",
                                                        ),
                                                        html.Span(
                                                            "Dash Ant Design",
                                                            className=(
                                                                "hidden whitespace-nowrap text-lg font-semibold "
                                                                "text-gray-900 lg:inline dark:text-gray-100 pointer-events-none"
                                                            ),
                                                        ),
                                                    ],
                                                    id="usage-home-link",
                                                    href=app.get_relative_path("/"),
                                                    className=(
                                                        "flex shrink-0 items-center gap-2 "
                                                        "text-inherit! hover:text-inherit! hover:no-underline!"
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
                                                            suffix=html.Kbd(
                                                                "Ctrl K",
                                                                className=(
                                                                    "hidden min-w-12 rounded-md border border-solid "
                                                                    "border-[#dce2e9] bg-[#f5f7fa] px-1.5 py-0.5 "
                                                                    "text-center font-mono text-[11px] font-medium "
                                                                    "leading-4 text-[#6f7d90] md:inline "
                                                                    "dark:border-[#3a4c65] dark:bg-[#26364b] "
                                                                    "dark:text-[#b8c5d5]"
                                                                ),
                                                            ),
                                                            className=(
                                                                "h-10! w-full rounded-full! border-[#dce2e9]! "
                                                                "bg-white/90! px-3.5! "
                                                                "shadow-[0_1px_2px_rgba(15,23,42,0.04)]! "
                                                                "transition-[border-color,background-color,box-shadow]! "
                                                                "duration-200! hover:border-[#b9c9db]! hover:bg-white! "
                                                                "focus-within:border-[#1677ff]! "
                                                                "focus-within:bg-white! "
                                                                "focus-within:shadow-[0_0_0_3px_rgba(22,119,255,0.12)]! "
                                                                "dark:border-[#3a4c65]! dark:bg-[#1b2738]! "
                                                                "dark:hover:border-[#5b7695]! "
                                                                "dark:hover:bg-[#202e42]! "
                                                                "dark:focus-within:border-[#6f9dfe]! "
                                                                "dark:focus-within:bg-[#1b2738]! "
                                                                "dark:focus-within:shadow-[0_0_0_3px_rgba(111,157,254,0.16)]! "
                                                                "[&_.ant-input]:bg-transparent! "
                                                                "[&_.ant-input]:text-sm [&_.ant-input]:font-medium "
                                                                "[&_.ant-input-prefix]:me-2.5! "
                                                                "[&_.ant-input-prefix]:text-[#7d8998] "
                                                                "dark:[&_.ant-input-prefix]:text-[#94a6bb] "
                                                                "[&_.ant-input-suffix]:ms-2! "
                                                                "[&_.ant-input-clear-icon]:text-[#8995a5]! "
                                                                "dark:[&_.ant-input-clear-icon]:text-[#94a6bb]! "
                                                                "[&_.ant-input::placeholder]:font-normal "
                                                                "[&_.ant-input::placeholder]:text-[#8b96a5] "
                                                                "dark:[&_.ant-input::placeholder]:text-[#8292a6]"
                                                            ),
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
                                                                "z-[1300] overflow-hidden rounded-xl border "
                                                                "border-solid border-[#dce2e9] bg-white/98 "
                                                                "shadow-[0_12px_32px_rgba(15,23,42,0.14)] "
                                                                "dark:border-[#3a4c65] dark:bg-[#1b2738]/98 "
                                                                "dark:shadow-[0_16px_40px_rgba(0,0,0,0.38)]"
                                                            ),
                                                        ),
                                                    ],
                                                    id="usage-search-container",
                                                    className=(
                                                        "relative z-10 hidden min-w-0 flex-1 "
                                                        "md:absolute md:left-1/2 md:top-1/2 md:block "
                                                        "md:w-[min(34rem,42vw)] md:-translate-x-1/2 "
                                                        "md:-translate-y-1/2 xl:w-[min(36rem,38vw)]"
                                                    ),
                                                ),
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
                                                                    "!p-0"
                                                                ),
                                                                style=HEADER_ICON_BUTTON_STYLE,
                                                                **_aria(
                                                                    label=text("search_tooltip", "zh-cn"),
                                                                    controls="usage-search-container",
                                                                    expanded=False,
                                                                ),
                                                            ),
                                                            id="usage-search-tooltip",
                                                            title=text("search_tooltip", "zh-cn"),
                                                        ),
                                                        dac.Badge(
                                                            id="usage-header-library-version",
                                                            count=f"v{LIBRARY_VERSION}",
                                                            title=f"dash-antd-components {LIBRARY_VERSION}",
                                                            className=(
                                                                "usage-header-version shrink-0 whitespace-nowrap max-sm:hidden"
                                                            ),
                                                            style={"marginRight": 4},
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
                                                "fixed inset-x-0 top-0 z-[1200] "
                                                "backdrop-blur-[6px] bg-white/90! dark:bg-[#101723]/90! "
                                                "flex h-16 items-center gap-2 "
                                                "justify-between border-b border-solid "
                                                "border-[rgba(5,5,5,0.08)] px-3 md:px-5 "
                                                "dark:border-[rgba(111,157,254,0.14)]"
                                            ),
                                        ),
                                        dac.Content(
                                            [
                                                dac.Breadcrumb(
                                                    id="page-header",
                                                    items=_breadcrumb(app, locale="zh-cn"),
                                                    className=(
                                                        "mb-5 min-w-0 overflow-hidden whitespace-nowrap "
                                                        "[&_ol]:!flex-nowrap [&_ol]:overflow-hidden "
                                                        "[&_ol>li]:min-w-0 "
                                                        "[&_.ant-breadcrumb-link]:block "
                                                        "[&_.ant-breadcrumb-link]:truncate"
                                                    ),
                                                ),
                                                dac.HappyProvider(
                                                    html.Main(
                                                        id="usage-content",
                                                        children=_overview(get_relative_path=app.get_relative_path),
                                                        **_data(route_ready="false"),
                                                    ),
                                                    id="usage-happy-provider",
                                                    disabled=True,
                                                ),
                                            ],
                                            id="usage-content-scroll",
                                            className=(
                                                "min-h-0 flex-1 overflow-y-auto bg-[#f5f7fa] p-5 "
                                                "pt-[calc(4rem+15px)]! md:p-8 dark:bg-[#111825]"
                                            ),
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
