"""Root Dash documentation layout."""

from __future__ import annotations

from typing import Any, cast

from dash import Dash, dcc, html

import dash_antd_components as dac

from ...callbacks import register_callbacks
from ...metadata import LIBRARY_VERSION
from ...utils.i18n import text
from ...utils.theme import DOCS_LIGHT_THEME
from .app_shell import (
    breadcrumb,
    chrome_labels,
    direction_switch_icon,
    language_switch_icon,
    navigation_index,
    search_items,
    sidebar_items,
    sidebar_labels,
    theme_menu,
    theme_switch_icon,
)
from .common import (
    CLIENT_ERROR_SINK_ID,
    CLIENT_ERROR_STORE_ID,
    ERROR_FRAGMENT_ID,
    HEADER_ICON_BUTTON_STYLE,
)
from .common import aria as _aria
from .common import (
    data_attributes as _data,
)
from .overview import overview


def index_string():
    return r"""<!DOCTYPE html>
<html class="bg-white dark:bg-[#0d1117]">
  <head>
    {%metas%}<title>{%title%}</title>{%favicon%}{%css%}
    <script>
      (() => {
        try {
          const storageKey = 'preferences';
          window.__docsSite = JSON.parse(document.getElementById('docs-site-config')?.textContent || '{}');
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
            {locale: window.__docsSite.locale || storedLocale || (browserLocale?.startsWith('en') ? 'en-us' : 'zh-cn')}
          );
          if (window.__docsSite.locale || !storedLocale) localStorage.setItem(storageKey, JSON.stringify(value));
                    const theme = storedTheme || value.theme;
                    const dark = theme === 'dark' || (
                        theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches
                    );
          const compact = Boolean(value?.compact);
          const happy = Boolean(value?.happy);
                    document.documentElement.classList.toggle('dark', dark);
                    document.documentElement.classList.toggle('light', !dark);
                    document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
          document.documentElement.classList.toggle('compact', compact);
          document.documentElement.classList.toggle('happy-work', happy);
          document.documentElement.lang = value.locale;
          document.documentElement.dataset.initialChromeLocale = value.locale;
          const revealChrome = () => {
            const ids = ['sidebar-menu', 'search-query', 'page-header'];
            const locale = document.documentElement.lang;
            if (!ids.every((id) => document.getElementById(id)?.dataset.locale === locale)) {
              return false;
            }
            delete document.documentElement.dataset.initialChromeLocale;
            return true;
          };
          if (!revealChrome()) {
            const observer = new MutationObserver(() => {
              if (revealChrome()) observer.disconnect();
            });
            observer.observe(document.documentElement, {attributes: true, childList: true, subtree: true});
          }
          document.documentElement.dir = value?.direction === 'rtl' ? 'rtl' : 'ltr';
          document.documentElement.classList.toggle(
            'usage-standalone',
            window.location.pathname.includes('/examples/')
          );
        } catch (_) {}
      })();
    </script>
    <style>html,body,#react-entry-point{height:100%;overflow:hidden;overscroll-behavior-x:contain} :root[lang="en-us"] [data-locale]:not([data-locale="en-us"]),:root[lang="zh-cn"] [data-locale]:not([data-locale="zh-cn"]){visibility:hidden!important} #usage-layout{display:flex;flex-direction:row;height:100vh;min-height:0;overflow:hidden} #sider{transition:width .2s,flex-basis .2s,min-width .2s,max-width .2s!important} #sider>.ant-layout-sider-children{height:100%} #sidebar-menu .ant-menu-item-icon{display:inline-flex;align-items:center;justify-content:center;width:1em;min-width:1em;height:1em} :root.usage-standalone #sider,:root.usage-standalone #header{display:none!important} :root #content[data-route-ready="false"]{visibility:hidden} :root.usage-standalone #content-scroll{padding-top:1.25rem!important}</style>
    <style>:root{--usage-header-height:4rem;--layout-bg:#ffffff} @media(prefers-color-scheme:dark){:root{--layout-bg:#0d1117}} :root.light{--layout-bg:#ffffff} :root.dark{--layout-bg:#0d1117} #usage-layout>.ant-layout{min-width:0;flex:1;height:100vh} :root:not([data-initial-chrome-locale]) #react-entry-point [data-locale]{visibility:visible!important}</style>
  </head>
  <body class="bg-white dark:bg-[#0d1117]">
  {%app_entry%}
   <footer>{%config%}{%scripts%}{%renderer%}</footer></body>
</html>"""


def configure_dash(app: Dash, *, dev_tools: bool = False) -> None:
    """Configure the shared Dash extension layout and callbacks."""
    app.index_string = index_string()
    app.layout = dac.StyleProvider(
        html.Div(
            [
                dac.LoadingBar(id="loading-bar"),
                dac.Transition(
                    id="docs-theme-transition",
                    mode="view",
                    effect="circular",
                    duration=450,
                    style={"display": "none"},
                ),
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
                                dcc.Store(id="sidebar-collapse-state", data=False, storage_type="local"),
                                dcc.Store(id="sidebar-labels", data=sidebar_labels(app)),
                                dcc.Store(id="chrome-labels", data=chrome_labels()),
                                dcc.Store(id="navigation-index", data=navigation_index(app, api_docs_enabled=dev_tools)),
                                dcc.Store(
                                    id="route",
                                    data={"kind": "overview", "key": None, "initial_path": "/"},
                                ),
                                dac.Sider(
                                    html.Div(
                                        [
                                            dac.Menu(
                                                id="sidebar-menu",
                                                items=sidebar_items(app, "zh-cn"),
                                                **cast(Any, {"data-locale": "zh-cn"}),
                                                style={
                                                    "height": "100%",
                                                    "minHeight": 0,
                                                    "flex": "1 1 0%",
                                                    "overflowX": "hidden",
                                                    "overflowY": "auto",
                                                },
                                                mode="inline",
                                                defaultSelectedKeys=["overview"],
                                                defaultOpenKeys=[],
                                                triggerSubMenuAction="click",
                                                className=(
                                                    "border-0 dark:bg-[#10151c]! "
                                                    "dark:text-[#b1bac4]! "
                                                    "dark:[&_.ant-menu-sub]:bg-[#10151c]! "
                                                    "dark:[&_.ant-menu-item]:text-[#b1bac4]! "
                                                    "dark:[&_.ant-menu-submenu-title]:text-[#b1bac4]! "
                                                    "dark:[&_.ant-menu-item-selected]:bg-[#172940]! "
                                                    "dark:[&_.ant-menu-item-selected]:text-[#79b8ff]! "
                                                    "![scrollbar-width:none] "
                                                    "[&::-webkit-scrollbar]:!hidden"
                                                ),
                                            ),
                                            html.Div(
                                                dac.Tooltip(
                                                    dac.Button(
                                                        id="sider-trigger",
                                                        type="text",
                                                        shape="default",
                                                        icon=dac.Icon(
                                                            icon="menu-fold-outlined",
                                                            style={
                                                                "fontSize": 14,
                                                            },
                                                        ),
                                                        **cast(
                                                            dict[str, Any],
                                                            {
                                                                "aria-label": text("collapse_menu", "zh-cn"),
                                                                "aria-expanded": "true",
                                                                "aria-controls": "sidebar-menu",
                                                            },
                                                        ),
                                                    ),
                                                    id="sider-tooltip",
                                                    title=text("collapse_menu", "zh-cn"),
                                                    placement="right",
                                                ),
                                                className="absolute -end-3.5 top-1.5 z-1210",
                                            ),
                                        ],
                                        className="relative flex h-full min-h-0 flex-col",
                                        style={
                                            "height": "100%",
                                            "minHeight": 0,
                                            "display": "flex",
                                            "flexDirection": "column",
                                            "position": "relative",
                                        },
                                    ),
                                    id="sider",
                                    theme="light",
                                    style={
                                        "height": "calc(100vh - var(--usage-header-height))",
                                        "marginTop": "var(--usage-header-height)",
                                    },
                                    width=280,
                                    collapsedWidth=80,
                                    breakpoint="md",
                                    collapsed=False,
                                    collapsible=True,
                                    trigger=None,
                                    className=(
                                        "border-r border-solid border-[#e4e8ec] "
                                        "bg-white! dark:border-[#262e38] dark:bg-[#10151c]!"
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
                                                                "lg:inline pointer-events-none"
                                                            ),
                                                        ),
                                                        dac.Badge(
                                                            id="header-library-version",
                                                            count=LIBRARY_VERSION,
                                                            title=f"dash-antd-components {LIBRARY_VERSION}",
                                                            className="usage-header-version hidden shrink-0 lg:inline-block",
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
                                                        html.Div(
                                                            [
                                                                dac.BorderBeam(
                                                                    dac.Input(
                                                                        id="search-query",
                                                                        value="",
                                                                        placeholder=text(
                                                                            "search_placeholder",
                                                                            "zh-cn",
                                                                        ),
                                                                        **cast(
                                                                            Any,
                                                                            {"data-locale": "zh-cn"},
                                                                        ),
                                                                        allowClear=True,
                                                                        autoFocus=False,
                                                                        debounce=250,
                                                                        prefix=dac.Icon(
                                                                            id="search-input-icon",
                                                                            icon="search-outlined",
                                                                            className="max-md:hidden",
                                                                            style={
                                                                                "fontSize": 16,
                                                                                "width": 16,
                                                                                "height": 16,
                                                                            },
                                                                        ),
                                                                        suffix=html.Kbd(
                                                                            "",
                                                                            id="search-shortcut",
                                                                            className=(
                                                                                "hidden min-w-12 rounded-md border border-solid "
                                                                                "border-[#e4e8ec] bg-[#f0f3f6] px-1.5 py-0.5 "
                                                                                "dark:border-[#30363d] dark:bg-[#1c232d] "
                                                                                "text-center font-mono text-[11px] font-medium "
                                                                                "leading-4 md:inline"
                                                                            ),
                                                                        ),
                                                                        className=(
                                                                            "h-10! w-full rounded-full! px-3.5! "
                                                                            "border-[#c8cfd7]! hover:border-[#8c959f]! "
                                                                            "focus-within:border-[#1677ff]! "
                                                                            "bg-[#f7f8f9]! hover:bg-white! "
                                                                            "focus-within:bg-white! "
                                                                            "dark:border-[#30363d]! dark:bg-[#161b22]! "
                                                                            "dark:hover:border-[#6e7681]! "
                                                                            "dark:hover:bg-[#161b22]! "
                                                                            "dark:focus-within:bg-[#161b22]! "
                                                                            "dark:focus-within:border-[#58a6ff]! "
                                                                            "dark:[&_.ant-input]:text-[#e6edf3]! "
                                                                            "dark:[&_.ant-input::placeholder]:text-[#8b949e]! "
                                                                            "[&_.ant-input]:text-sm "
                                                                            "[&_.ant-input]:font-medium "
                                                                            "[&_.ant-input-prefix]:me-2.5! "
                                                                            "[&_.ant-input-suffix]:ms-2! "
                                                                            "[&_.ant-input::placeholder]:font-normal"
                                                                        ),
                                                                    ),
                                                                    id="search-beam",
                                                                    color=[
                                                                        {"color": "#2f54eb", "percent": 0},
                                                                        {"color": "#722ed1", "percent": 44},
                                                                        {"color": "#ff85c0", "percent": 100},
                                                                    ],
                                                                    count=1,
                                                                    duration=8,
                                                                    # Avoid lighting both edges of the 40px input.
                                                                    size=32,
                                                                    lineWidth=1,
                                                                    outset=0,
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
                                                                            "border-0 px-2 py-2 dark:bg-[#161b22]! "
                                                                            "dark:[&_.ant-menu-item]:text-[#b1bac4]! "
                                                                            "dark:[&_.ant-menu-item-selected]:bg-[#172940]! "
                                                                            "dark:[&_.ant-menu-item-selected]:text-[#79b8ff]! "
                                                                            "[&_.ant-menu-item]:!my-0.5 "
                                                                            "[&_.ant-menu-item]:!h-10 "
                                                                            "[&_.ant-menu-item]:!leading-10"
                                                                        ),
                                                                    ),
                                                                    id="search-results-panel",
                                                                    hidden=True,
                                                                    className=(
                                                                        "absolute left-0 right-0 top-[calc(100%+8px)] "
                                                                        "z-[1300] overflow-hidden rounded-lg border border-solid "
                                                                        "border-[#f0f0f0] bg-white shadow-lg "
                                                                        "dark:border-[#30363d] dark:bg-[#161b22]"
                                                                    ),
                                                                ),
                                                            ],
                                                            className="relative flex h-10 min-w-0 flex-1 items-center",
                                                        ),
                                                    ],
                                                    id="search-container",
                                                    className=(
                                                        "relative z-10 hidden h-10 min-w-0 flex-1 items-center gap-3 "
                                                        "md:absolute md:left-1/2 md:top-1/2 md:flex "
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
                                                                    style={
                                                                        "fontSize": 16,
                                                                        "width": 16,
                                                                        "height": 16,
                                                                    },
                                                                ),
                                                                type="text",
                                                                className=(
                                                                    "!inline-flex !h-8 !w-8 !items-center !justify-center !p-0"
                                                                ),
                                                                style=HEADER_ICON_BUTTON_STYLE,
                                                                **_aria(
                                                                    label=text(
                                                                        "search_tooltip",
                                                                        "zh-cn",
                                                                    ),
                                                                    controls="search-container",
                                                                    expanded=False,
                                                                ),
                                                            ),
                                                            id="search-tooltip",
                                                            title=text(
                                                                "search_tooltip",
                                                                "zh-cn",
                                                            ),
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
                                                            title=text(
                                                                "language_tooltip",
                                                                "zh-cn",
                                                            ),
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
                                                            title=text(
                                                                "direction_ltr_tooltip",
                                                                "zh-cn",
                                                            ),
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
                                                        dac.Tooltip(
                                                            dac.Button(
                                                                id="header-api-docs",
                                                                href=app.get_relative_path("/docs"),
                                                                type="text",
                                                                icon=dac.Icon(
                                                                    html.Span(
                                                                        style={
                                                                            "display": "block",
                                                                            "width": "1em",
                                                                            "height": "1em",
                                                                            "backgroundColor": "currentColor",
                                                                            "maskImage": f"url({app.get_asset_url('images/api-docs.svg')})",
                                                                            "maskSize": "contain",
                                                                            "maskRepeat": "no-repeat",
                                                                            "maskPosition": "center",
                                                                        },
                                                                        **cast(Any, {"aria-hidden": "true"}),
                                                                    ),
                                                                    style={"fontSize": 20},
                                                                ),
                                                                className="h-8! w-8! px-3.75! py-0!",
                                                                style=HEADER_ICON_BUTTON_STYLE,
                                                                **cast(
                                                                    Any,
                                                                    {
                                                                        "aria-label": text("openapi_title", "zh-cn"),
                                                                        "aria-current": "false",
                                                                    },
                                                                ),
                                                            ),
                                                            id="header-api-tooltip",
                                                            title=text("openapi_title", "zh-cn"),
                                                        )
                                                        if dev_tools
                                                        else None,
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
                                                        "[&_.ant-btn]:!p-0 "
                                                        "dark:[&_.ant-btn]:text-[#b1bac4]!"
                                                    ),
                                                ),
                                            ],
                                            id="header",
                                            style={"height": "var(--usage-header-height)"},
                                            className=(
                                                "fixed inset-x-0 top-0 z-[900] "
                                                "flex items-center gap-2 "
                                                "justify-between border-b border-solid "
                                                "border-[#e4e8ec] px-3 md:px-5 "
                                                "dark:border-[#262e38]! "
                                                "dark:text-[#e6edf3]!"
                                            ),
                                        ),
                                        dac.Content(
                                            [
                                                dac.Breadcrumb(
                                                    id="page-header",
                                                    items=breadcrumb(app, locale="zh-cn"),
                                                    **cast(Any, {"data-locale": "zh-cn"}),
                                                    className=(
                                                        "mb-5 min-w-0 overflow-hidden whitespace-nowrap "
                                                        "[&_ol]:!flex-nowrap [&_ol]:overflow-hidden "
                                                        "[&_ol>li]:min-w-0 "
                                                        "[&_.ant-breadcrumb-link]:block "
                                                        "[&_.ant-breadcrumb-link]:truncate"
                                                    ),
                                                ),
                                                dac.HappyProvider(
                                                    html.Div(
                                                        [
                                                            html.Div(
                                                                [
                                                                    dac.Skeleton(
                                                                        active=True,
                                                                        paragraph={"rows": 2},
                                                                        style={"marginBottom": 32},
                                                                    ),
                                                                    dac.Skeleton(
                                                                        active=True,
                                                                        paragraph={"rows": 5},
                                                                        style={"marginBottom": 32},
                                                                    ),
                                                                    dac.Skeleton(
                                                                        active=True,
                                                                        paragraph={"rows": 4},
                                                                    ),
                                                                ],
                                                                id="document-placeholder",
                                                                role="status",
                                                                style={
                                                                    "width": "100%",
                                                                    "maxWidth": 1024,
                                                                    "margin": "0 auto",
                                                                    "minHeight": "60vh",
                                                                },
                                                                **cast(dict[str, Any], {"aria-label": "Loading document"}),
                                                            ),
                                                            html.Main(
                                                                id="content",
                                                                hidden=True,
                                                                children=overview(get_relative_path=app.get_relative_path),
                                                                **_data(route_ready="false", rendered_locale="zh-cn"),
                                                            ),
                                                        ],
                                                        style={"width": "100%"},
                                                    ),
                                                    id="happy-provider",
                                                    disabled=True,
                                                ),
                                            ],
                                            id="content-scroll",
                                            style={
                                                "height": "100vh",
                                            },
                                            className=(
                                                "min-h-0 flex-none overflow-y-auto "
                                                "bg-white px-5 py-5 md:px-8 md:py-8 dark:bg-[#0d1117]"
                                            ),
                                        ),
                                    ],
                                    className=("relative h-screen min-w-0 dark:bg-[#0d1117]!"),
                                ),
                                dac.Modal(
                                    [
                                        dac.Title("Python", level=5),
                                        dac.Highlight(
                                            id="demo-code-highlight",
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
                                                dac.Highlight(
                                                    id="demo-js-highlight",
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
                            id="usage-layout",
                            hasSider=True,
                            className="dark:bg-[#0d1117]!",
                            style={"height": "100vh", "minHeight": 0, "overflow": "hidden"},
                        ),
                        component="div",
                    ),
                    id="config-provider",
                    theme=DOCS_LIGHT_THEME,
                    direction="ltr",
                    locale="zh-cn",
                ),
            ],
        ),
        layer=True,
    )

    register_callbacks(app, dev_tools=dev_tools)
