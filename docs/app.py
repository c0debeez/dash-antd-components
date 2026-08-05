# ruff: noqa: E501

from __future__ import annotations

import base64
import json
import logging
import sys
from pathlib import Path
from typing import Any, Literal, TypeAlias
from uuid import uuid4

from dash import ALL, ClientsideFunction, Dash, Input, Output, State, ctx, dcc, html, no_update, set_props

import dash_antd_components as dac

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "docs"

from .catalog import CATEGORY_ICONS, CATEGORY_TITLES, COMPONENT_NAME_MAPPINGS, PAGES, PAGES_BY_KEY
from .documents import demo_card, document_search_index, render_document
from .examples import DEMOS, register_callbacks
from .i18n import category_title, normalize_locale, page_title, text

ROOT = Path(__file__).resolve().parents[1]
LOGGER = logging.getLogger(__name__)
ERROR_FRAGMENT_ID = "usage-error-messages"
CLIENT_ERROR_STORE_ID = "usage-client-error"
CLIENT_ERROR_SINK_ID = "usage-client-error-sink"
ERROR_MESSAGE_MAX_COUNT = 3
ERROR_MESSAGE_MAX_LENGTH = 240
PrismTheme: TypeAlias = Literal["light", "dark", "system"]

FONT_FAMILY = (
    "AlibabaSans, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, "
    "'Helvetica Neue', Arial, 'Noto Sans', sans-serif, 'Apple Color Emoji', "
    "'Segoe UI Emoji', 'Segoe UI Symbol', 'Noto Color Emoji'"
)
THEME_SWITCH_SVG = """<svg width="1em" height="1em" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg"><g fill-rule="evenodd"><g fill-rule="nonzero"><path d="M7.02 3.635l12.518 12.518a1.863 1.863 0 010 2.635l-1.317 1.318a1.863 1.863 0 01-2.635 0L3.068 7.588A2.795 2.795 0 117.02 3.635zm2.09 14.428a.932.932 0 110 1.864.932.932 0 010-1.864zm-.043-9.747L7.75 9.635l9.154 9.153 1.318-1.317-9.154-9.155zM3.52 12.473c.514 0 .931.417.931.931v.932h.932a.932.932 0 110 1.864h-.932v.931a.932.932 0 01-1.863 0l-.001-.931h-.93a.932.932 0 010-1.864h.93v-.932c0-.514.418-.931.933-.931zm15.374-3.727a1.398 1.398 0 110 2.795 1.398 1.398 0 010-2.795zM4.385 4.953a.932.932 0 000 1.317l2.046 2.047L7.75 7 5.703 4.953a.932.932 0 00-1.318 0zM14.701.36a.932.932 0 01.931.932v.931h.932a.932.932 0 010 1.864h-.933l.001.932a.932.932 0 11-1.863 0l-.001-.932h-.93a.932.932 0 110-1.864h.93v-.931a.932.932 0 01.933-.932z"></path></g></g></svg>"""
THEME_SWITCH_MASK = "data:image/svg+xml;base64," + base64.b64encode(THEME_SWITCH_SVG.encode()).decode()
DIRECTION_SWITCH_SVG = """<svg viewBox="0 0 20 20" width="20" height="20" fill="currentColor" xmlns="http://www.w3.org/2000/svg"><path d="m14.6961816 11.6470802.0841184.0726198 2 2c.2662727.2662727.2904793.682876.0726198.9764816l-.0726198.0841184-2 2c-.2929.2929-.7677.2929-1.0606 0-.2662727-.2662727-.2904793-.682876-.0726198-.9764816l.0726198-.0841184.7196-.7197h-10.6893c-.41421 0-.75-.3358-.75-.75 0-.3796833.28215688-.6934889.64823019-.7431531l.10176981-.0068469h10.6893l-.7196-.7197c-.2929-.2929-.2929-.7677 0-1.0606.2662727-.2662727.682876-.2904793.9764816-.0726198zm-8.1961616-8.6470802c.30667 0 .58246.18671.69635.47146l3.00003 7.50004c.1538.3845-.0333.821-.41784.9749-.38459.1538-.82107-.0333-.9749-.4179l-.81142-2.0285h-2.98445l-.81142 2.0285c-.15383.3846-.59031.5717-.9749.4179-.38458-.1539-.57165-.5904-.41781-.9749l3-7.50004c.1139-.28475.38968-.47146.69636-.47146zm8.1961616 1.14705264.0841184.07261736 2 2c.2662727.26626364.2904793.68293223.0726198.97654222l-.0726198.08411778-2 2c-.2929.29289-.7677.29289-1.0606 0-.2662727-.26626364-.2904793-.68293223-.0726198-.97654222l.0726198-.08411778.7196-.7196675h-3.6893c-.4142 0-.75-.3357925-.75-.7500025 0-.3796925.2821653-.69348832.6482323-.74315087l.1017677-.00684663h3.6893l-.7196-.7196725c-.2929-.29289-.2929-.76777 0-1.06066.2662727-.26626364.682876-.29046942.9764816-.07261736zm-8.1961616 1.62238736-.89223 2.23056h1.78445z"></path></svg>"""
DIRECTION_SWITCH_MASK = "data:image/svg+xml;base64," + base64.b64encode(DIRECTION_SWITCH_SVG.encode()).decode()


def _aria(**attributes: Any) -> dict[str, Any]:
    return {f"aria-{name.replace('_', '-')}": value for name, value in attributes.items()}


def _data(**attributes: Any) -> dict[str, Any]:
    return {f"data-{name.replace('_', '-')}": value for name, value in attributes.items()}


def _callback_error_content(error):
    detail = " ".join(str(error).split()) or error.__class__.__name__
    if len(detail) > ERROR_MESSAGE_MAX_LENGTH:
        detail = f"{detail[: ERROR_MESSAGE_MAX_LENGTH - 1]}…"
    return f"操作失败：{detail}"


def _handle_callback_error(error):
    LOGGER.error(
        "Unhandled Dash callback error",
        exc_info=(type(error), error, error.__traceback__),
    )
    set_props(
        ERROR_FRAGMENT_ID,
        {
            "children": dac.Message(
                content=_callback_error_content(error),
                type="error",
                duration=6,
                maxCount=ERROR_MESSAGE_MAX_COUNT,
                messageKey=f"usage-callback-error-{uuid4().hex}",
                n_messages=1,
            )
        },
    )


def _language_switch_icon(locale="zh-cn"):
    english = normalize_locale(locale) == "en-us"
    return html.Div(
        [
            html.Span(
                "En" if english else "中",
                className=(
                    "absolute left-0 top-0 z-20 flex h-4 min-w-4 items-center justify-center "
                    "border border-solid border-black bg-black px-0.5 text-[10px] font-semibold "
                    "leading-none text-white dark:border-white dark:bg-white dark:text-black"
                ),
            ),
            html.Span(
                "中" if english else "En",
                className=(
                    "absolute bottom-0 right-0 z-10 flex h-3 min-w-3.5 items-center justify-center "
                    "border border-solid border-current bg-white px-px text-[8px] font-medium "
                    "leading-none dark:bg-[#141414]"
                ),
            ),
        ],
        className="btn-inner relative h-5 w-5",
    )


def _theme_switch_icon():
    mask = f"url('{THEME_SWITCH_MASK}')"
    return html.Span(
        className="block size-4 bg-current",
        style={
            "WebkitMaskImage": mask,
            "maskImage": mask,
            "WebkitMaskPosition": "center",
            "maskPosition": "center",
            "WebkitMaskRepeat": "no-repeat",
            "maskRepeat": "no-repeat",
            "WebkitMaskSize": "contain",
            "maskSize": "contain",
        },
        **_aria(hidden=True),
    )


def _direction_switch_icon(direction="ltr"):
    mask = f"url('{DIRECTION_SWITCH_MASK}')"
    return html.Span(
        className="block size-4 bg-current",
        style={
            "WebkitMaskImage": mask,
            "maskImage": mask,
            "WebkitMaskPosition": "center",
            "maskPosition": "center",
            "WebkitMaskRepeat": "no-repeat",
            "maskRepeat": "no-repeat",
            "WebkitMaskSize": "contain",
            "maskSize": "contain",
            "transform": "scaleX(-1)" if direction == "rtl" else "scaleX(1)",
        },
        **_aria(hidden=True),
    )


def _theme_menu(locale="zh-cn", theme="system", compact=False, happy=False):
    current_theme = theme if theme in {"system", "light", "dark"} else "system"
    items = [
        ("theme-system", "SyncOutlined", "system_theme"),
        ("theme-light", "SunOutlined", "light_theme"),
        ("theme-dark", "MoonOutlined", "dark_theme"),
    ]
    menu_items = [
        {
            "key": key,
            "icon": dac.Icon(icon=icon),
            "label": html.Span(
                [
                    html.Span(text(label_key, locale), className="usage-theme-menu-label-text"),
                    dac.Badge(status="processing") if key == f"theme-{current_theme}" else None,
                ],
                className="inline-flex items-center gap-2",
            ),
        }
        for key, icon, label_key in items
    ]
    menu_items.extend(
        [
            {"type": "divider"},
            {
                "key": "theme-compact",
                "icon": dac.Icon(icon="CompressOutlined"),
                "label": html.Span(
                    [
                        html.Span(text("compact_theme", locale), className="usage-theme-menu-label-text"),
                        dac.Badge(status="processing") if compact else None,
                    ],
                    className="inline-flex items-center gap-2",
                ),
            },
            {"type": "divider"},
            {
                "key": "theme-happy",
                "icon": dac.Icon(icon="SmileOutlined"),
                "label": html.Span(
                    [
                        html.Span(text("happy_theme", locale), className="usage-theme-menu-label-text"),
                        dac.Badge(status="processing") if happy else None,
                    ],
                    className="inline-flex items-center gap-2",
                ),
            },
        ]
    )
    return {
        "style": {"overflowX": "hidden"},
        "items": menu_items,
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
                        "label": (
                            dac.Space(
                                [
                                    page_title(page, locale),
                                    dac.Tag(text("deprecated", locale), color="red"),
                                ],
                                size="small",
                            )
                            if page.key == "list"
                            else page_title(page, locale)
                        ),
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


def _search_items(app, locale="zh-cn", query=""):
    normalized_query = query.strip().lower()
    search_index = document_search_index(app.get_relative_path, locale)
    matches = {
        item["key"]: item for item in search_index if not normalized_query or normalized_query in item["keywords"]
    }
    groups = []
    for category in CATEGORY_TITLES:
        children = [
            {
                "key": page.key,
                "label": html.Span(
                    page_title(page, locale),
                    **_data(search_key=page.key),
                ),
                "extra": category_title(category, locale, CATEGORY_TITLES),
            }
            for page in sorted(PAGES, key=lambda item: item.order)
            if page.category == category and page.key in matches
        ]
        if children:
            groups.append(
                {
                    "key": f"search-group-{category}",
                    "type": "group",
                    "label": category_title(category, locale, CATEGORY_TITLES),
                    "children": children,
                }
            )
    return groups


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
                    "key": f"category-{page.category}",
                    "title": dac.Space(
                        [
                            dac.Icon(icon=CATEGORY_ICONS[page.category]),
                            category_title(page.category, locale, CATEGORY_TITLES),
                        ],
                        size="small",
                    ),
                },
                {
                    "key": f"page-{key}",
                    "title": dac.Space([dac.Icon(icon=page.icon), page_title(page, locale)], size="small"),
                },
            ]
        )
        items[0]["className"] = "max-md:hidden"
    return items


OVERVIEW_APP_CODE = """from dash import Dash, Input, Output, callback
import dash_antd_components as dac

app = Dash(__name__)

app.layout = dac.ConfigProvider(
    dac.Flex(
        [
            dac.Title("Dash Ant Design", level=2),
            dac.Button("Click me", id="hello-button", type="primary"),
            dac.Text("Ready", id="hello-output"),
        ],
        vertical=True,
        gap=16,
    )
)


@callback(
    Output("hello-output", "children"),
    Input("hello-button", "n_clicks"),
)
def show_clicks(n_clicks):
    return f"Clicked {n_clicks or 0} times"


if __name__ == "__main__":
app.run(debug=True)
"""

FUNCTION_PROPS_BASIC_PYTHON_CODE = """dac.Statistic(
    value=112893,
    formatter={"function": "formatUsd"},
)
"""

FUNCTION_PROPS_BASIC_JAVASCRIPT_CODE = """// assets/formatUsd.js
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};

dacfuncs.formatUsd = function (value) {
    return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: "USD",
    }).format(value);
};
"""

FUNCTION_PROPS_COMPONENT_PYTHON_CODE = """dac.Select(
    mode="tags",
    options=[
        {"label": "Success", "value": "success"},
        {"label": "Warning", "value": "warning"},
    ],
    tagRender={
        "function": "tagRender",
        "options": {"fallbackColor": "blue"},
    },
)
"""

FUNCTION_PROPS_COMPONENT_JAVASCRIPT_CODE = """// assets/functions.js
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
const dac = window.dash_antd_components;

dacfuncs.tagRender = function (props, options) {
    return React.createElement(
        dac.Tag,
        {
            color: props.value || options.fallbackColor,
            closable: Boolean(props.closable),
        },
        props.label,
    );
};
"""


def _overview_code(
    label,
    code,
    *,
    language=None,
    copyable=False,
    show_line_numbers=False,
    theme: PrismTheme = "light",
):
    content = (
        dac.Prism(
            code=code,
            language=language,
            copyable=copyable,
            showLineNumbers=show_line_numbers,
            theme=theme,
            className="min-h-0 flex-1 rounded-none",
        )
        if language
        else html.Pre(
            html.Code(code),
            className=(
                "m-0 min-h-0 flex-1 overflow-x-auto bg-white p-4 font-mono text-sm leading-6 "
                "text-gray-900 dark:bg-[#141414] dark:text-gray-100"
            ),
        )
    )
    return html.Div(
        [
            html.Div(
                label,
                className=(
                    "border-0 border-b border-solid border-gray-200 bg-gray-50 px-4 py-2 "
                    "text-xs font-semibold text-gray-600 dark:border-[#303030] "
                    "dark:bg-[#1f1f1f] dark:text-gray-300"
                ),
            ),
            content,
        ],
        className=(
            "flex h-full min-h-0 min-w-0 flex-col overflow-hidden rounded-md border border-solid "
            "border-gray-200 dark:border-[#303030]"
        ),
    )


def _overview(locale="zh-cn", get_relative_path=lambda path: path, prism_theme: PrismTheme = "system"):
    naming_rows = [
        {
            "key": dash_name,
            "category": category,
            "group": category_title(category, locale, CATEGORY_TITLES),
            "react": react_name,
            "dash": dash_name,
        }
        for category, react_name, dash_name in COMPONENT_NAME_MAPPINGS
    ]
    naming_group_options = [
        {"label": text("overview_naming_all_groups", locale), "value": "all"},
        *[
            {
                "label": category_title(category, locale, CATEGORY_TITLES),
                "value": category,
            }
            for category in CATEGORY_TITLES
        ],
    ]
    naming_page_size_options = [
        {
            "label": text("overview_naming_page_size_option", locale).replace("{size}", str(size)),
            "value": size,
        }
        for size in (10, 20, 50, 100)
    ]
    return html.Div(
        [
            html.Header(
                [
                    dac.Title("Dash Ant Design", level=2, className="mb-0"),
                    dac.Paragraph(
                        text("overview_description", locale),
                        type="secondary",
                        className="mb-0 mt-2 text-sm",
                    ),
                ],
                className="mb-8",
            ),
            dac.Alert(
                title=text("overview_requirements", locale),
                description=text("overview_requirements_description", locale),
                type="info",
                showIcon=True,
                className="mb-10",
            ),
            html.Section(
                [
                    html.Div(
                        [
                            dac.Title(text("overview_install", locale), level=3, className="mb-2"),
                            dac.Paragraph(text("overview_install_description", locale), type="secondary"),
                            dac.Space(
                                [
                                    dac.Tag("Python >= 3.9", color="blue"),
                                    dac.Tag("Dash >= 2.0.0", color="cyan"),
                                    dac.Tag(text("overview_dash_recommended", locale), color="green"),
                                ],
                                wrap=True,
                            ),
                        ],
                        className="min-w-0",
                    ),
                    html.Div(
                        [
                            _overview_code("pip", "pip install dash-ant-design"),
                            _overview_code("uv", "uv add dash-ant-design"),
                        ],
                        className="grid min-w-0 gap-3",
                    ),
                ],
                className="mb-12 grid items-start gap-6 lg:grid-cols-[minmax(0,0.8fr)_minmax(0,1.2fr)]",
            ),
            html.Section(
                [
                    dac.Title(text("overview_import", locale), level=3, className="mb-2"),
                    dac.Paragraph(text("overview_import_description", locale), type="secondary"),
                    _overview_code(
                        "Python",
                        "import dash_antd_components as dac",
                        language="python",
                        copyable=True,
                        theme=prism_theme,
                    ),
                ],
                className="mb-12",
            ),
            html.Section(
                [
                    dac.Title(text("overview_naming", locale), level=3, className="mb-2"),
                    dac.Paragraph(text("overview_naming_description", locale), type="secondary"),
                    dac.Paragraph(text("overview_naming_note", locale), type="secondary"),
                    dcc.Store(
                        id="overview-naming-map-data",
                        data={
                            "rows": naming_rows,
                            "summaryTemplate": text("overview_naming_pagination_summary", locale),
                            "emptySummary": text("overview_naming_no_results", locale),
                        },
                    ),
                    html.Div(
                        [
                            dac.Select(
                                id="overview-naming-group",
                                value="all",
                                options=naming_group_options,
                                placeholder=text("overview_naming_group_placeholder", locale),
                                className="w-full md:w-56",
                            ),
                            dac.Input(
                                id="overview-naming-query",
                                value="",
                                allowClear=True,
                                debounce=150,
                                prefix=dac.Icon(icon="SearchOutlined"),
                                placeholder=text("overview_naming_search_placeholder", locale),
                                className="w-full md:max-w-md",
                            ),
                            dac.Select(
                                id="overview-naming-page-size",
                                value=20,
                                options=naming_page_size_options,
                                className="w-full md:ml-auto md:w-32",
                            ),
                        ],
                        className="mb-4 flex flex-col gap-3 md:flex-row",
                    ),
                    dac.Table(
                        id="overview-naming-table",
                        columns=[
                            {
                                "title": text("overview_naming_group_column", locale),
                                "dataIndex": "group",
                                "key": "group",
                                "width": 160,
                            },
                            {
                                "title": text("overview_naming_react_column", locale),
                                "dataIndex": "react",
                                "key": "react",
                            },
                            {
                                "title": text("overview_naming_dash_column", locale),
                                "dataIndex": "dash",
                                "key": "dash",
                            },
                        ],
                        dataSource=naming_rows,
                        pagination={
                            "current": 1,
                            "pageSize": 20,
                            "showSizeChanger": False,
                            "showQuickJumper": True,
                            "hideOnSinglePage": False,
                            "responsive": True,
                        },
                        paginationInfo={"current": 1, "pageSize": 20},
                        scroll={"x": 720},
                        size="small",
                        bordered=True,
                    ),
                    html.Div(
                        text("overview_naming_pagination_summary", locale)
                        .replace("{start}", "1")
                        .replace("{end}", str(min(20, len(naming_rows))))
                        .replace("{total}", str(len(naming_rows))),
                        id="overview-naming-pagination-summary",
                        className="mt-3 text-right text-sm text-gray-500 dark:text-gray-400",
                    ),
                ],
                className="mb-12",
            ),
            html.Section(
                [
                    dac.Title(text("overview_quick_start", locale), level=3, className="mb-2"),
                    dac.Paragraph(text("overview_quick_start_description", locale), type="secondary"),
                    _overview_code(
                        "app.py",
                        OVERVIEW_APP_CODE,
                        language="python",
                        copyable=True,
                        show_line_numbers=True,
                        theme=prism_theme,
                    ),
                ],
                className="mb-12",
            ),
            html.Section(
                [
                    dac.Title(text("overview_common_patterns", locale), level=3, className="mb-5"),
                    html.Div(
                        [
                            html.Div(
                                [
                                    dac.Icon(icon="ApartmentOutlined", className="mb-3 text-2xl text-blue-600"),
                                    dac.Title(text("overview_composition", locale), level=4),
                                    dac.Paragraph(
                                        text("overview_composition_description", locale),
                                        type="secondary",
                                        className="mb-0",
                                    ),
                                ],
                                className="rounded-md border border-solid border-gray-200 p-5 dark:border-[#303030]",
                            ),
                            html.Div(
                                [
                                    dac.Icon(icon="ApiOutlined", className="mb-3 text-2xl text-blue-600"),
                                    dac.Title(text("overview_callbacks", locale), level=4),
                                    dac.Paragraph(
                                        text("overview_callbacks_description", locale),
                                        type="secondary",
                                        className="mb-0",
                                    ),
                                ],
                                className="rounded-md border border-solid border-gray-200 p-5 dark:border-[#303030]",
                            ),
                            html.Div(
                                [
                                    dac.Icon(icon="ControlOutlined", className="mb-3 text-2xl text-blue-600"),
                                    dac.Title(text("overview_global_config", locale), level=4),
                                    dac.Paragraph(
                                        text("overview_global_config_description", locale),
                                        type="secondary",
                                        className="mb-0",
                                    ),
                                ],
                                className="rounded-md border border-solid border-gray-200 p-5 dark:border-[#303030]",
                            ),
                        ],
                        className="grid gap-4 md:grid-cols-3",
                    ),
                ],
                className="mb-12",
            ),
            html.Section(
                [
                    dac.Title(text("overview_function_reference", locale), level=3, className="mb-2"),
                    dac.Paragraph(
                        text("overview_function_reference_description", locale),
                        type="secondary",
                    ),
                    dac.Title(text("overview_function_props_how", locale), level=4, className="mb-2"),
                    dac.Paragraph(
                        text("overview_function_props_how_description", locale),
                        type="secondary",
                    ),
                    html.Div(
                        [
                            _overview_code(
                                "Python",
                                FUNCTION_PROPS_BASIC_PYTHON_CODE,
                                language="python",
                                copyable=True,
                                show_line_numbers=True,
                                theme=prism_theme,
                            ),
                            _overview_code(
                                "assets/formatUsd.js",
                                FUNCTION_PROPS_BASIC_JAVASCRIPT_CODE,
                                language="javascript",
                                copyable=True,
                                show_line_numbers=True,
                                theme=prism_theme,
                            ),
                        ],
                        className="grid min-w-0 items-stretch gap-4 lg:grid-cols-2",
                    ),
                    dac.Title(text("overview_function_props_options", locale), level=4, className="mb-2 mt-6"),
                    dac.Paragraph(
                        text("overview_function_props_options_description", locale),
                        type="secondary",
                    ),
                    html.Div(
                        [
                            _overview_code(
                                "Python",
                                FUNCTION_PROPS_COMPONENT_PYTHON_CODE,
                                language="python",
                                copyable=True,
                                show_line_numbers=True,
                                theme=prism_theme,
                            ),
                            _overview_code(
                                "assets/functions.js",
                                FUNCTION_PROPS_COMPONENT_JAVASCRIPT_CODE,
                                language="javascript",
                                copyable=True,
                                show_line_numbers=True,
                                theme=prism_theme,
                            ),
                        ],
                        className="grid min-w-0 items-stretch gap-4 lg:grid-cols-2",
                    ),
                    dac.Paragraph(
                        text("overview_function_reference_note", locale),
                        type="secondary",
                        className="mb-0 mt-4 text-sm",
                    ),
                ],
                className="mb-12",
            ),
            html.Section(
                [
                    dac.Title(text("overview_next_steps", locale), level=3, className="mb-4"),
                    dac.Space(
                        [
                            dac.Button(
                                text("overview_components_link", locale),
                                href=get_relative_path("/components/button"),
                                type="primary",
                            ),
                            dac.Button(
                                text("overview_config_link", locale),
                                href=get_relative_path("/components/config-provider"),
                            ),
                            dac.Button(
                                text("overview_markdown_link", locale),
                                href=get_relative_path("/components/markdown"),
                            ),
                        ],
                        wrap=True,
                    ),
                ]
            ),
        ],
        className="mx-auto w-full max-w-6xl",
    )


def _not_found(locale="zh-cn", get_relative_path=lambda path: path):
    return dac.Result(
        status="404",
        title="404",
        subTitle=text("not_found", locale),
        extra=dac.Button(
            [
                dac.Icon(icon="HomeOutlined"),
                text("back_home", locale),
            ],
            type="primary",
            href=get_relative_path("/"),
        ),
    )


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
          document.documentElement.lang = value?.locale === 'en-us' ? 'en-us' : 'zh-cn';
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


def create_app():
    app = Dash(
        __name__,
        assets_folder=str(ROOT / "assets"),
        update_title="",
        suppress_callback_exceptions=True,
        title="Dash Ant Design 组件文档",
        on_error=_handle_callback_error,
        compress=True,
    )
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
                                dac.Sider(
                                    html.Div(
                                        [
                                            html.Div(
                                                [
                                                    html.Img(
                                                        src=app.get_asset_url("logo.svg"),
                                                        className="size-10 shrink-0",
                                                    ),
                                                    html.Div(
                                                        [
                                                            html.Span("Dash", className="font-bold text-white"),
                                                            html.Span(
                                                                "Ant Design", className="font-medium text-blue-300"
                                                            ),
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
                                                        icon=dac.Icon(icon="MenuFoldOutlined"),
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
                                                                icon="SearchOutlined",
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
                                                        "md:-translate-y-1/2"
                                                    ),
                                                ),
                                                dac.Space(
                                                    [
                                                        dac.Tooltip(
                                                            dac.Button(
                                                                id="usage-search-button-mobile",
                                                                icon=dac.Icon(
                                                                    icon="SearchOutlined",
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
                                                                className="!h-8 !w-8 !px-[15px] !py-0",
                                                            ),
                                                            id="usage-language-tooltip",
                                                            title=text("language_tooltip", "zh-cn"),
                                                        ),
                                                        dac.Tooltip(
                                                            dac.Button(
                                                                id="usage-direction-trigger",
                                                                icon=_direction_switch_icon(),
                                                                type="text",
                                                                className="!h-8 !w-8 !px-[15px] !py-0",
                                                            ),
                                                            id="usage-direction-tooltip",
                                                            title=text("direction_ltr_tooltip", "zh-cn"),
                                                        ),
                                                        dac.Dropdown(
                                                            dac.Button(
                                                                id="usage-theme-trigger",
                                                                icon=_theme_switch_icon(),
                                                                type="text",
                                                                className="!h-8 !w-8 !px-[15px] !py-0",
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
                                                "flex h-16 shrink-0 items-center "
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
                                                    **{"data-route-ready": "false"},
                                                ),
                                                id="usage-happy-provider",
                                                disabled=True,
                                            ),
                                            id="usage-content-scroll",
                                            className=(
                                                "min-h-0 flex-1 overflow-y-auto bg-slate-50 p-5 md:p-8 dark:bg-[#0f0f0f]"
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
                        className="contents",
                        message={"maxCount": ERROR_MESSAGE_MAX_COUNT},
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
            className="contents",
        ),
        layer=True,
    )

    _register_app_callbacks(app)
    register_callbacks(app)
    return app


def _register_app_callbacks(app):  # noqa: C901
    app.clientside_callback(
        """function(group, query, selectedPageSize, catalog, paginationInfo) {
            const payload = catalog && typeof catalog === 'object' ? catalog : {};
            const rows = Array.isArray(payload.rows) ? payload.rows : [];
            const selectedGroup = group || 'all';
            const normalizedQuery = String(query || '').trim().toLowerCase();
            const filteredRows = rows.filter(function(row) {
                const groupMatches = selectedGroup === 'all' || row.category === selectedGroup;
                const queryMatches = !normalizedQuery || [row.react, row.dash]
                    .some(function(value) { return String(value || '').toLowerCase().includes(normalizedQuery); });
                return groupMatches && queryMatches;
            });
            const pageInfo = paginationInfo && typeof paginationInfo === 'object' ? paginationInfo : {};
            const pageSize = Math.max(1, Number(selectedPageSize) || 20);
            const triggeredId = dash_clientside.callback_context.triggered_id;
            const requestedPage = triggeredId === 'overview-naming-table' ? Number(pageInfo.current) || 1 : 1;
            const pageCount = Math.max(1, Math.ceil(filteredRows.length / pageSize));
            const current = Math.min(Math.max(1, requestedPage), pageCount);
            const start = filteredRows.length ? (current - 1) * pageSize + 1 : 0;
            const end = Math.min(current * pageSize, filteredRows.length);
            const summary = filteredRows.length
                ? String(payload.summaryTemplate || '{start}-{end} / {total}')
                    .replace('{start}', String(start))
                    .replace('{end}', String(end))
                    .replace('{total}', String(filteredRows.length))
                : String(payload.emptySummary || 'No matching components');
            return [
                filteredRows,
                {
                    current: current,
                    pageSize: pageSize,
                    showSizeChanger: false,
                    showQuickJumper: filteredRows.length > pageSize,
                    hideOnSinglePage: false,
                    responsive: true
                },
                summary
            ];
        }""",
        Output("overview-naming-table", "dataSource"),
        Output("overview-naming-table", "pagination"),
        Output("overview-naming-pagination-summary", "children"),
        Input("overview-naming-group", "value"),
        Input("overview-naming-query", "value"),
        Input("overview-naming-page-size", "value"),
        Input("overview-naming-map-data", "data"),
        Input("overview-naming-table", "paginationInfo"),
    )

    @app.callback(
        Output(CLIENT_ERROR_SINK_ID, "children"),
        Input(CLIENT_ERROR_STORE_ID, "data"),
        prevent_initial_call=True,
    )
    def report_client_error(payload):
        if not isinstance(payload, dict):
            raise RuntimeError("Unknown dash-antd-components client error")

        message = str(payload.get("message") or "Unknown dash-antd-components client error")
        function_name = payload.get("functionName")
        if function_name and str(function_name) not in message:
            message = f'{message} Function reference: "{function_name}".'
        raise RuntimeError(message)

    @app.callback(
        Output("usage-content", "children"),
        Output("usage-sider", "hidden"),
        Output("usage-header", "hidden"),
        Output("usage-location", "pathname"),
        Output("usage-content", "data-route-ready"),
        Input("usage-location", "pathname"),
        Input("usage-location", "hash"),
        Input("usage-preferences", "data"),
        running=[(Output("usage-top-progress", "spinning"), True, False)],
    )
    def render_route(pathname, hash_value, preferences):
        path = (pathname or "/").rstrip("/") or "/"
        if set(ctx.triggered_prop_ids) == {"usage-location.hash"} and "/components/" in path:
            return no_update, no_update, no_update, no_update, no_update

        locale = normalize_locale(preferences)
        selected_theme = preferences.get("theme", "system") if isinstance(preferences, dict) else "system"
        if path == "/":
            return (
                _overview(locale, app.get_relative_path, selected_theme),
                False,
                False,
                no_update,
                "true",
            )
        if "/examples/" in path:
            demo_id = path.rsplit("/", 1)[-1]
            demo = DEMOS.get(demo_id)
            if demo:
                return (
                    html.Div(
                        demo_card(demo, app.get_relative_path, locale, standalone=True),
                        className="mx-auto w-full max-w-5xl p-6",
                    ),
                    True,
                    True,
                    no_update,
                    "true",
                )
        if "/components/" in path:
            key = path.rsplit("/", 1)[-1]
            if key in PAGES_BY_KEY:
                return (
                    render_document(key, app.get_relative_path, locale, selected_theme),
                    False,
                    False,
                    no_update,
                    "true",
                )
        if path.endswith("/components") and hash_value:
            legacy_key = hash_value.lstrip("#")
            page_key = DEMOS[legacy_key].page if legacy_key in DEMOS else legacy_key
            if page_key in PAGES_BY_KEY:
                return (
                    render_document(page_key, app.get_relative_path, locale, selected_theme),
                    False,
                    False,
                    app.get_relative_path(f"/components/{page_key}"),
                    "true",
                )
        return (
            _not_found(locale, app.get_relative_path),
            False,
            False,
            no_update,
            "true",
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
        """function(activeKey, themeClicks, languageClicks, directionClicks, current) {
            const value = Object.assign(
                {theme:'system', compact:false, happy:false, locale:'zh-cn', direction:'ltr'},
                current || {}
            );
            const triggered = dash_clientside.callback_context.triggered_id;
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-system') {
                value.theme = 'system';
                value.systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            }
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-light') value.theme = 'light';
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-dark') value.theme = 'dark';
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-compact') {
                value.compact = !value.compact;
            }
            if (triggered === 'usage-theme-menu' && activeKey === 'theme-happy') {
                value.happy = !value.happy;
            }
            if (triggered === 'usage-language-trigger') {
                value.locale = value.locale === 'en-us' ? 'zh-cn' : 'en-us';
            }
            if (triggered === 'usage-direction-trigger') {
                value.direction = value.direction === 'rtl' ? 'ltr' : 'rtl';
            }
            const dark = value.theme === 'dark' || (
                value.theme === 'system' && window.matchMedia('(prefers-color-scheme: dark)').matches
            );
            document.documentElement.classList.toggle('dark', dark);
            document.documentElement.classList.toggle('light', !dark);
            document.documentElement.classList.toggle('compact', Boolean(value.compact));
            document.documentElement.classList.toggle('happy-work', Boolean(value.happy));
            document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
            document.documentElement.dir = value.direction;
            return value;
        }""",
        Output("usage-preferences", "data"),
        Input("usage-theme-menu", "activeKey"),
        Input("usage-theme-menu", "n_clicks"),
        Input("usage-language-trigger", "n_clicks"),
        Input("usage-direction-trigger", "n_clicks"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        """function(value) {
            value = Object.assign(
                {theme:'system', compact:false, happy:false, locale:'zh-cn', direction:'ltr'},
                value || {}
            );
            const media = window.matchMedia('(prefers-color-scheme: dark)');
            const dark = value.theme === 'dark' || (value.theme === 'system' && media.matches);
            const english = value.locale === 'en-us';
            window.__usagePreferences = value;
            if (!window.__usageThemeMediaListener) {
                window.__usageThemeMediaListener = function(event) {
                    const current = window.__usagePreferences || {};
                    if (current.theme !== 'system') return;
                    const next = Object.assign({}, current, {systemDark: event.matches});
                    window.__usagePreferences = next;
                    dash_clientside.set_props('usage-preferences', {data: next});
                };
                media.addEventListener('change', window.__usageThemeMediaListener);
            }
            document.documentElement.classList.toggle('dark', dark);
            document.documentElement.classList.toggle('light', !dark);
            document.documentElement.classList.toggle('compact', Boolean(value.compact));
            document.documentElement.classList.toggle('happy-work', Boolean(value.happy));
            document.documentElement.style.colorScheme = dark ? 'dark' : 'light';
            document.documentElement.lang = value.locale;
            document.documentElement.dir = value.direction;
            document.title = english ? 'Dash Ant Design Documentation' : 'Dash Ant Design 组件文档';
            const theme = {
                token: {fontFamily: __FONT_FAMILY__}
            };
            const algorithms = [];
            if (dark) algorithms.push('dark');
            if (value.compact) algorithms.push('compact');
            if (algorithms.length === 1) theme.algorithm = algorithms[0];
            if (algorithms.length > 1) theme.algorithm = algorithms;
            return [
                theme,
                dark ? 'dark' : 'light',
                dark ? 'dark' : 'light',
                value.direction,
                value.locale,
                !Boolean(value.happy)
            ];
        }""".replace("__FONT_FAMILY__", json.dumps(FONT_FAMILY)),
        Output("usage-config-provider", "theme"),
        Output("usage-demo-code-prism", "theme"),
        Output("usage-demo-js-prism", "theme"),
        Output("usage-config-provider", "direction"),
        Output("usage-config-provider", "locale"),
        Output("usage-happy-provider", "disabled"),
        Input("usage-preferences", "data"),
    )

    @app.callback(
        Output("usage-sidebar-menu", "items"),
        Output("usage-language-tooltip", "title"),
        Output("usage-language-trigger", "aria-label"),
        Output("usage-language-trigger", "icon"),
        Output("usage-direction-tooltip", "title"),
        Output("usage-direction-trigger", "aria-label"),
        Output("usage-direction-trigger", "icon"),
        Output("usage-theme-menu", "menu"),
        Output("usage-search-query", "placeholder"),
        Output("usage-search-tooltip", "title"),
        Output("usage-search-button-mobile", "aria-label"),
        Output("usage-sider-tooltip", "title"),
        Input("usage-preferences", "data"),
    )
    def localize_chrome(preferences):
        locale = normalize_locale(preferences)
        selected_theme = preferences.get("theme", "system") if isinstance(preferences, dict) else "system"
        compact = bool(preferences.get("compact", False)) if isinstance(preferences, dict) else False
        happy = bool(preferences.get("happy", False)) if isinstance(preferences, dict) else False
        direction = preferences.get("direction", "ltr") if isinstance(preferences, dict) else "ltr"
        direction_tooltip = text(
            "direction_rtl_tooltip" if direction == "rtl" else "direction_ltr_tooltip",
            locale,
        )
        return (
            _sidebar_items(app, locale),
            text("language_tooltip", locale),
            text("language_tooltip", locale),
            _language_switch_icon(locale),
            direction_tooltip,
            direction_tooltip,
            _direction_switch_icon(direction),
            _theme_menu(locale, selected_theme, compact, happy),
            text("search_placeholder", locale),
            text("search_tooltip", locale),
            text("search_tooltip", locale),
            text("collapse_menu", locale),
        )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="toggleSider"),
        Output("usage-sider", "collapsed"),
        Input("usage-sider-trigger", "n_clicks"),
        State("usage-sider", "collapsed"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="toggleMobileSearch"),
        Output("usage-search-button-mobile", "aria-expanded"),
        Input("usage-search-button-mobile", "n_clicks"),
        State("usage-search-button-mobile", "aria-expanded"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        """function(collapsed) {
            return { namespace:'dash_antd_components',type:'Icon',props:{ icon: collapsed ? 'MenuUnfoldOutlined' : 'MenuFoldOutlined'}}
        }""",
        Output("usage-sider-trigger", "icon"),
        Input("usage-sider", "collapsed"),
    )

    @app.callback(
        Output("usage-search-results", "items"),
        Output("usage-search-results", "activeKey"),
        Output("usage-search-results", "selectedKeys"),
        Output("usage-search-results-panel", "hidden"),
        Input("usage-search-query", "value"),
        Input("usage-preferences", "data"),
    )
    def search_results(value, preferences):
        locale = normalize_locale(preferences)
        items = _search_items(app, locale, value or "")
        if not items:
            return (
                [{"key": "__empty", "label": text("search_empty", locale), "disabled": True}],
                "__empty",
                [],
                not bool(value),
            )
        first_key = items[0]["children"][0]["key"]
        return items, first_key, [first_key], not bool(value)

    @app.callback(
        Output("usage-location", "href"),
        Output("usage-search-query", "value"),
        Input("usage-search-results", "n_clicks"),
        State("usage-search-results", "activeKey"),
        prevent_initial_call=True,
    )
    def open_search_result(_, active_key):
        if active_key not in PAGES_BY_KEY:
            return no_update, no_update
        return app.get_relative_path(f"/components/{active_key}"), ""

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


if __name__ == "__main__":
    create_app().run(debug=True, dev_tools_ui=False, port=5000)
