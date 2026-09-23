# ruff: noqa: E501

"""Root Dash documentation layout."""

from __future__ import annotations

from dash import Dash, dcc, html

import dash_antd_components as dac

from ...callbacks import register_callbacks
from ...metadata import LIBRARY_VERSION
from ...utils.i18n import text
from .chrome import (
    breadcrumb,
    direction_switch_icon,
    language_switch_icon,
    search_items,
    sidebar_items,
    theme_menu,
    theme_switch_icon,
)
from .common import (
    CLIENT_ERROR_SINK_ID,
    CLIENT_ERROR_STORE_ID,
    ERROR_FRAGMENT_ID,
    HEADER_ICON_BUTTON_STYLE,
    LIGHT_THEME,
)
from .common import aria as _aria
from .common import (
    data_attributes as _data,
)
from .overview import overview


def index_string():
    return r"""<!DOCTYPE html>
<html>
  <head>
    {%metas%}<title>{%title%}</title>{%favicon%}{%css%}
    <script>
      (() => {
        try {
          const storageKey = 'preferences';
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
                    const storedTheme = localStorage.theme === 'dark'
                        ? 'dark'
                        : localStorage.theme === 'light'
                            ? 'light'
                            : null;
                    const value = Object.assign(
            {theme: 'system', compact: false, happy: false, direction: 'ltr'},
            stored || {},
            {locale: storedLocale || (browserLocale?.startsWith('en') ? 'en-us' : 'zh-cn')}
          );
          if (!storedLocale) localStorage.setItem(storageKey, JSON.stringify(value));
                    const theme = storedTheme || value.theme;
                    const dark = theme === 'dark' || (
                        theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches
                    );
          const compact = Boolean(value?.compact);
          const happy = Boolean(value?.happy);
                    document.documentElement.classList.toggle('dark', dark);
                    document.documentElement.classList.toggle('light', !dark);
                    document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
                    document.documentElement.style.backgroundColor = dark ? '#111825' : '#f5f5f5';
          document.documentElement.classList.toggle('compact', compact);
          document.documentElement.classList.toggle('happy-work', happy);
          document.documentElement.lang = value.locale;
          document.documentElement.dir = value?.direction === 'rtl' ? 'rtl' : 'ltr';
          document.documentElement.classList.toggle(
            'usage-standalone',
            window.location.pathname.includes('/examples/')
          );
        } catch (_) {}
      })();
    </script>
    <style>:root{--scroll:#eaeaea;--layout-bg:#f5f5f5;--sider-bg:#f8fafc;--sider-menu-text:rgba(0,0,0,.88);--sider-menu-hover:rgba(0,0,0,.06);--sider-menu-selected:#e6f4ff;--sider-menu-selected-text:#1677ff} @media(prefers-color-scheme:dark){:root{--scroll:#424242;--layout-bg:#111825;--sider-bg:#101723;--sider-menu-text:rgba(255,255,255,.85);--sider-menu-hover:rgba(255,255,255,.08);--sider-menu-selected:rgba(22,104,220,.24);--sider-menu-selected-text:#6f9dfe}} :root.light{--scroll:#eaeaea;--layout-bg:#f5f5f5;--sider-bg:#f8fafc;--sider-menu-text:rgba(0,0,0,.88);--sider-menu-hover:rgba(0,0,0,.06);--sider-menu-selected:#e6f4ff;--sider-menu-selected-text:#1677ff} :root.dark{--scroll:#424242;--layout-bg:#111825;--sider-bg:#101723;--sider-menu-text:rgba(255,255,255,.85);--sider-menu-hover:rgba(255,255,255,.08);--sider-menu-selected:rgba(22,104,220,.24);--sider-menu-selected-text:#6f9dfe} *{scrollbar-width:thin;scrollbar-color:var(--scroll) transparent;overscroll-behavior-x:contain} html,body,#react-entry-point{height:100%;overflow:hidden;background:var(--layout-bg)} :root .ant-layout{--ant-layout-body-bg:var(--layout-bg);background:var(--layout-bg)} #sider{height:calc(100vh - 4rem)!important} #sider>.ant-layout-sider-children{height:100%} #sider #sidebar-menu{height:100%;background:var(--sider-bg)!important} :root[lang="en-us"] [data-locale]:not([data-locale="en-us"]),:root[lang="zh-cn"] [data-locale]:not([data-locale="zh-cn"]){visibility:hidden} #sidebar-menu .ant-menu-item,#sidebar-menu .ant-menu-submenu-title{color:var(--sider-menu-text)} #sidebar-menu .ant-menu-item:not(.ant-menu-item-disabled):hover,#sidebar-menu .ant-menu-submenu-title:not(.ant-menu-item-disabled):hover{background:var(--sider-menu-hover)!important} #sidebar-menu .ant-menu-item-selected{color:var(--sider-menu-selected-text)!important;background:var(--sider-menu-selected)!important} :root.usage-standalone #sider,:root.usage-standalone #header{display:none!important} :root #content[data-route-ready="false"]{visibility:hidden} :root.usage-standalone #content-scroll{padding-top:1.25rem!important}</style>
  </head>
  <body>
  {%app_entry%}
   <footer>{%config%}{%scripts%}{%renderer%}</footer></body>
</html>"""


def configure_dash(app: Dash) -> None:
    """Configure the shared Dash extension layout and callbacks."""
    app.index_string = index_string()
    app.layout = dac.StyleProvider(
        html.Div(
            [
                dac.TopProgress(id="top-progress"),
                dac.ConfigProvider(
                    dac.App(
                        dac.Layout(
                            [
                                dcc.Location(id="location", refresh="callback-nav"),
                                dcc.Store(
                                    id="preferences",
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
                                    id="locale",
                                    data="zh-cn",
                                ),
                                dcc.Store(
                                    id="route",
                                    data={"kind": "overview", "key": None},
                                ),
                                dac.Sider(
                                    html.Div(
                                        [
                                            dac.Menu(
                                                id="sidebar-menu",
                                                items=sidebar_items(app, "zh-cn"),
                                                **{"data-locale": "zh-cn"},
                                                mode="inline",
                                                defaultSelectedKeys=["overview"],
                                                defaultOpenKeys=[],
                                                triggerSubMenuAction="click",
                                                className=(
                                                    "min-h-0 flex-1 overflow-x-hidden overflow-y-auto border-0 "
                                                    "bg-transparent! text-[#1f1f1f]! dark:text-[#e6ecf4]! "
                                                    "![scrollbar-width:none] "
                                                    "[&::-webkit-scrollbar]:!hidden"
                                                ),
                                            ),
                                            html.Div(
                                                dac.Tooltip(
                                                    dac.Button(
                                                        id="sider-trigger",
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
                                                    id="sider-tooltip",
                                                    title=text("collapse_menu", "zh-cn"),
                                                    placement="right",
                                                ),
                                                className="absolute -right-3 top-2 z-1210",
                                            ),
                                        ],
                                        className="relative flex h-full min-h-0 flex-col",
                                    ),
                                    id="sider",
                                    theme="light",
                                    **{"data-locale": "zh-cn"},
                                    width=280,
                                    collapsedWidth=80,
                                    breakpoint="md",
                                    collapsed=False,
                                    collapsible=True,
                                    trigger=None,
                                    persistence=True,
                                    persisted_props=["collapsed"],
                                    persistence_type="local",
                                    className=(
                                        "mt-16! h-[calc(100vh-4rem)]! "
                                        "border-r border-solid border-[#e7ebf0] "
                                        "bg-[#f8fafc]! text-[#1f1f1f]! "
                                        "dark:border-[#2d3e55] dark:bg-[#101723]! dark:text-[#e6ecf4]!"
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
                                                    id="home-link",
                                                    href=app.get_relative_path("/"),
                                                    className=(
                                                        "flex shrink-0 items-center gap-2 "
                                                        "text-inherit! hover:text-inherit! hover:no-underline!"
                                                    ),
                                                ),
                                                html.Div(
                                                    [
                                                        dac.Input(
                                                            id="search-query",
                                                            value="",
                                                            placeholder=text("search_placeholder", "zh-cn"),
                                                            **{"data-locale": "zh-cn"},
                                                            allowClear=True,
                                                            autoFocus=False,
                                                            debounce=150,
                                                            prefix=dac.Icon(
                                                                id="search-input-icon",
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
                                                                id="search-results",
                                                                items=search_items(app, "zh-cn"),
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
                                                            id="search-results-panel",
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
                                                    id="search-container",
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
                                                                id="search-button-mobile",
                                                                icon=dac.Icon(
                                                                    icon="search-outlined",
                                                                    style={"fontSize": 16, "width": 16, "height": 16},
                                                                ),
                                                                type="text",
                                                                className=(
                                                                    "!inline-flex !h-8 !w-8 !items-center !justify-center !p-0"
                                                                ),
                                                                style=HEADER_ICON_BUTTON_STYLE,
                                                                **_aria(
                                                                    label=text("search_tooltip", "zh-cn"),
                                                                    controls="search-container",
                                                                    expanded=False,
                                                                ),
                                                            ),
                                                            id="search-tooltip",
                                                            title=text("search_tooltip", "zh-cn"),
                                                        ),
                                                        dac.Badge(
                                                            id="header-library-version",
                                                            count=f"v{LIBRARY_VERSION}",
                                                            title=f"dash-antd-components {LIBRARY_VERSION}",
                                                            className=(
                                                                "usage-header-version shrink-0 whitespace-nowrap max-sm:hidden"
                                                            ),
                                                            style={"marginRight": 4},
                                                        ),
                                                        dac.Tooltip(
                                                            dac.Button(
                                                                id="language-trigger",
                                                                icon=language_switch_icon(),
                                                                type="text",
                                                                className="h-8! w-8! px-3.75! py-0!",
                                                                style=HEADER_ICON_BUTTON_STYLE,
                                                            ),
                                                            id="language-tooltip",
                                                            title=text("language_tooltip", "zh-cn"),
                                                        ),
                                                        dac.Tooltip(
                                                            dac.Button(
                                                                id="direction-trigger",
                                                                icon=direction_switch_icon(),
                                                                type="text",
                                                                className="h-8! w-8! px-3.75! py-0!",
                                                                style=HEADER_ICON_BUTTON_STYLE,
                                                            ),
                                                            id="direction-tooltip",
                                                            title=text("direction_ltr_tooltip", "zh-cn"),
                                                        ),
                                                        dac.Dropdown(
                                                            dac.Button(
                                                                id="theme-trigger",
                                                                icon=theme_switch_icon(),
                                                                type="text",
                                                                className="h-8! w-8! px-3.75! py-0!",
                                                                style=HEADER_ICON_BUTTON_STYLE,
                                                            ),
                                                            id="theme-menu",
                                                            menu=theme_menu("zh-cn", "system"),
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
                                                        "md:[&_#search-button-mobile]:!hidden "
                                                        "[&_.ant-btn]:!inline-flex "
                                                        "[&_.ant-btn]:!h-8 "
                                                        "[&_.ant-btn]:!w-8 "
                                                        "[&_.ant-btn]:!items-center "
                                                        "[&_.ant-btn]:!justify-center "
                                                        "[&_.ant-btn]:!p-0"
                                                    ),
                                                ),
                                            ],
                                            id="header",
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
                                                    items=breadcrumb(app, locale="zh-cn"),
                                                    **{"data-locale": "zh-cn"},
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
                                                        id="content",
                                                        children=overview(get_relative_path=app.get_relative_path),
                                                        **_data(route_ready="false"),
                                                    ),
                                                    id="happy-provider",
                                                    disabled=True,
                                                ),
                                            ],
                                            id="content-scroll",
                                            className=(
                                                "mt-16! h-[calc(100vh-4rem)]! min-h-0 flex-none overflow-y-auto "
                                                "bg-[#f5f7fa] p-5 pt-5! md:p-8 md:pt-8! dark:bg-[#111825]"
                                            ),
                                        ),
                                    ],
                                    className="relative h-screen min-w-0",
                                ),
                                dac.Modal(
                                    [
                                        dac.Title("Python", level=5),
                                        dac.Prism(
                                            id="demo-code-prism",
                                            language="python",
                                            code="",
                                            showLineNumbers=True,
                                            copyable=True,
                                            wrapLongLines=True,
                                            theme="system",
                                            style={"overscrollBehavior": "auto"},
                                        ),
                                        html.Div(
                                            [
                                                dac.Title("JavaScript", level=5),
                                                dac.Prism(
                                                    id="demo-js-prism",
                                                    language="javascript",
                                                    code="",
                                                    showLineNumbers=True,
                                                    copyable=True,
                                                    wrapLongLines=True,
                                                    theme="system",
                                                    style={"overscrollBehavior": "auto"},
                                                ),
                                            ],
                                            id="demo-js-section",
                                            hidden=True,
                                        ),
                                    ],
                                    id="demo-code-modal",
                                    title=text("code_title", "zh-cn"),
                                    open=False,
                                    footer=None,
                                    width=900,
                                    rootClassName="demo-code-modal",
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
                                            "flex": 1,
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
                    id="config-provider",
                    direction="ltr",
                    locale="zh-cn",
                    theme=LIGHT_THEME,
                ),
            ],
        ),
        layer=True,
    )

    register_callbacks(app)
