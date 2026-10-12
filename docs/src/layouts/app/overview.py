"""Documentation overview layout."""

from __future__ import annotations

from typing import Any, cast

from dash import dcc, html

import dash_antd_components as dac

from ...metadata import ANTD_VERSION, DASH_VERSION, FASTAPI_VERSION
from ...utils.catalog import CATEGORY_TITLES, COMPONENT_NAME_MAPPINGS
from ...utils.i18n import category_title, text
from .common import aria

OVERVIEW_APP_CODE = """from dash import Dash, Input, Output, callback
import dash_antd_components as dac

app = Dash(__name__)

app.layout = dac.ConfigProvider(
    dac.Flex(
        [
            dac.Title("Dash Antd Components", level=2),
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

DOCS_MCP_URL = "https://www.dash-antd-components.com/_mcp"
CODEX_MCP_COMMAND = f"""codex mcp add dash-antd-components-docs --url {DOCS_MCP_URL}

# Verify the connection
codex mcp list"""
CLAUDE_MCP_COMMAND = f"""claude mcp add --transport http --scope user dash-antd-components-docs {DOCS_MCP_URL}

# Verify the connection
claude mcp list"""
GEMINI_MCP_COMMAND = f"""gemini mcp add --transport http --scope user dash-antd-components-docs {DOCS_MCP_URL}

# Verify the connection
gemini mcp list"""
OPENCODE_MCP_COMMAND = f"""opencode mcp add

# Select Remote and enter:
# Name: dash-antd-components-docs
# URL: {DOCS_MCP_URL}

# Verify the connection
opencode mcp list"""
MCP_AGENT_GUIDES = {
    "codex": {
        "label": "Codex CLI",
        "command": CODEX_MCP_COMMAND,
        "descriptionKey": "overview_mcp_codex_description",
        "docsUrl": "https://developers.openai.com/codex/mcp/",
    },
    "claude": {
        "label": "Claude Code",
        "command": CLAUDE_MCP_COMMAND,
        "descriptionKey": "overview_mcp_claude_description",
        "docsUrl": "https://docs.anthropic.com/en/docs/claude-code/mcp",
    },
    "gemini": {
        "label": "Gemini CLI",
        "command": GEMINI_MCP_COMMAND,
        "descriptionKey": "overview_mcp_gemini_description",
        "docsUrl": "https://geminicli.com/docs/tools/mcp-server/",
    },
    "opencode": {
        "label": "OpenCode",
        "command": OPENCODE_MCP_COMMAND,
        "descriptionKey": "overview_mcp_opencode_description",
        "docsUrl": "https://opencode.ai/docs/mcp-servers/",
    },
}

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

dacfuncs.tagRender = function (props, options) {
    const dac = window.dash_antd_components;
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


def technology_badges(get_relative_path=lambda path: path):
    icon_class = "size-4 shrink-0"
    icon_style = {"fontSize": 16}
    technologies = (
        (
            "dash",
            f"Dash {DASH_VERSION}",
            dac.Icon(
                html.Span(
                    [
                        html.Img(
                            src=get_relative_path("/assets/images/plotly-mark-black.svg"),
                            alt="",
                            className="size-full dark:hidden!",
                        ),
                        html.Img(
                            src=get_relative_path("/assets/images/plotly-mark-white.svg"),
                            alt="",
                            className="hidden! size-full dark:block!",
                        ),
                    ],
                    className="block size-full",
                ),
                className=icon_class,
                style=icon_style,
            ),
            "https://dash.plotly.com/",
        ),
        (
            "fastapi",
            f"FastAPI {FASTAPI_VERSION}",
            dac.Icon(
                html.Img(
                    src=get_relative_path("/assets/images/fastapi.svg"),
                    alt="",
                    className="size-full",
                ),
                className=icon_class,
                style=icon_style,
            ),
            "https://fastapi.tiangolo.com/",
        ),
        (
            "antd",
            f"Ant Design {ANTD_VERSION}",
            dac.Icon(
                html.Img(
                    src=get_relative_path("/assets/images/ant-design-logo.svg"),
                    alt="",
                    className="size-full",
                ),
                className=icon_class,
                style=icon_style,
            ),
            "https://ant.design/",
        ),
    )
    return dac.Flex(
        [
            dac.Tooltip(
                dac.Button(
                    label,
                    id=f"usage-{key}-version",
                    type="text",
                    icon=icon,
                    href=href,
                    target="_blank",
                    **aria(label=label),
                    className="h-8! px-2!",
                ),
                id=f"usage-{key}-version-tooltip",
                title=label,
            )
            for key, label, icon, href in technologies
        ],
        id="build-info",
        gap=4,
        align="center",
        wrap=True,
        className="mt-2",
    )


def overview_code(
    label,
    code,
    *,
    content_id=None,
    language=None,
    copyable=False,
    show_line_numbers=False,
):
    content = (
        dac.Highlight(
            code=code,
            language=language,
            copyable=copyable,
            showLineNumbers=show_line_numbers,
            theme="system",
            className="min-h-0 flex-1 rounded-none",
            **({"id": content_id} if content_id else {}),
        )
        if language
        else html.Pre(
            html.Code(code),
            className=(
                "m-0 min-h-0 flex-1 overflow-x-auto bg-white p-4 font-mono text-sm leading-6 "
                "text-gray-900 dark:bg-[#101723] dark:text-[#e6ecf4]"
            ),
            **({"id": content_id} if content_id else {}),
        )
    )
    return html.Div(
        [
            html.Div(
                label,
                className=(
                    "border-0 border-b border-solid border-gray-200 bg-gray-50 px-4 py-2 "
                    "text-xs font-semibold text-gray-600 dark:border-[#2d3e55] "
                    "dark:bg-[#172235] dark:text-[#aab9cb]"
                ),
            ),
            content,
        ],
        className=(
            "flex h-full min-h-0 min-w-0 flex-col overflow-hidden rounded-md border border-solid "
            "border-gray-200 dark:border-[#2d3e55]"
        ),
    )


def overview(locale="zh-cn", get_relative_path=lambda path: path):
    mcp_agent_guides = {
        key: {
            "label": guide["label"],
            "command": guide["command"],
            "description": text(guide["descriptionKey"], locale),
            "docsUrl": guide["docsUrl"],
        }
        for key, guide in MCP_AGENT_GUIDES.items()
    }
    default_mcp_guide = mcp_agent_guides["codex"]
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
                    dac.Title("Dash Antd Components", level=2, className="mb-0"),
                    dac.Paragraph(
                        text("overview_description", locale),
                        type="secondary",
                        className="mb-0 mt-2 text-sm",
                    ),
                    dac.Paragraph(
                        text("overview_technology_note", locale),
                        type="secondary",
                        className="mb-0 mt-4 text-sm",
                    ),
                    technology_badges(get_relative_path),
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
                            dac.Title(
                                text("overview_install", locale),
                                level=3,
                                className="mb-2",
                            ),
                            dac.Paragraph(
                                text("overview_install_description", locale),
                                type="secondary",
                            ),
                            dac.Space(
                                [
                                    dac.Tag("Python >= 3.9", color="blue"),
                                    dac.Tag("Dash >= 2.0.0", color="cyan"),
                                    dac.Tag(
                                        text("overview_dash_recommended", locale),
                                        color="green",
                                    ),
                                ],
                                wrap=True,
                            ),
                        ],
                        className="min-w-0",
                    ),
                    html.Div(
                        [
                            overview_code("pip", "pip install dash-ant-design"),
                            overview_code("uv", "uv add dash-ant-design"),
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
                    overview_code(
                        "Python",
                        "import dash_antd_components as dac",
                        language="python",
                        copyable=True,
                    ),
                ],
                className="mb-12",
            ),
            html.Section(
                [
                    dac.Title(text("overview_mcp", locale), level=3, className="mb-2"),
                    dac.Paragraph(text("overview_mcp_description", locale), type="secondary"),
                    dcc.Store(id="overview-mcp-agent-data", data=mcp_agent_guides),
                    html.Div(
                        [
                            dac.Select(
                                id="overview-mcp-agent",
                                value="codex",
                                options=[{"label": guide["label"], "value": key} for key, guide in mcp_agent_guides.items()],
                                **cast(
                                    Any,
                                    {"aria-label": text("overview_mcp_agent_label", locale)},
                                ),
                                className="w-full sm:w-64",
                            ),
                            dac.Paragraph(
                                default_mcp_guide["description"],
                                id="overview-mcp-agent-description",
                                type="secondary",
                                className="mb-0",
                            ),
                        ],
                        className="mb-4 flex min-w-0 flex-col items-start gap-2",
                    ),
                    overview_code(
                        text("overview_mcp_command_label", locale),
                        default_mcp_guide["command"],
                        content_id="overview-mcp-command",
                        language="bash",
                        copyable=True,
                    ),
                    dac.Title(
                        text("overview_mcp_usage", locale),
                        level=4,
                        className="mb-2 mt-6",
                    ),
                    dac.Paragraph(text("overview_mcp_usage_description", locale), type="secondary"),
                    overview_code(
                        text("overview_mcp_prompt_label", locale),
                        text("overview_mcp_prompt", locale),
                        content_id="overview-mcp-prompt",
                        language="text",
                        copyable=True,
                    ),
                ],
                id="overview-mcp",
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
                                prefix=dac.Icon(icon="search-outlined"),
                                placeholder=text("overview_naming_search_placeholder", locale),
                                className="w-full md:max-w-md",
                            ),
                            dac.Select(
                                id="overview-naming-page-size",
                                value=10,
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
                            "pageSize": 10,
                            "showSizeChanger": False,
                            "showQuickJumper": True,
                            "hideOnSinglePage": False,
                            "responsive": True,
                        },
                        paginationInfo={"current": 1, "pageSize": 10},
                        scroll={"x": 720},
                        size="small",
                        bordered=True,
                    ),
                    html.Div(
                        text("overview_naming_pagination_summary", locale)
                        .replace("{start}", "1")
                        .replace("{end}", str(min(10, len(naming_rows))))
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
                    dac.Paragraph(
                        text("overview_quick_start_description", locale),
                        type="secondary",
                    ),
                    overview_code(
                        "app.py",
                        OVERVIEW_APP_CODE,
                        language="python",
                        copyable=True,
                        show_line_numbers=True,
                    ),
                ],
                className="mb-12",
            ),
            html.Section(
                [
                    dac.Title(
                        text("overview_common_patterns", locale),
                        level=3,
                        className="mb-5",
                    ),
                    html.Div(
                        [
                            html.Div(
                                [
                                    dac.Icon(
                                        icon="apartment-outlined",
                                        className="mb-3 text-2xl text-blue-600",
                                    ),
                                    dac.Title(text("overview_composition", locale), level=4),
                                    dac.Paragraph(
                                        text("overview_composition_description", locale),
                                        type="secondary",
                                        className="mb-0",
                                    ),
                                ],
                                className="rounded-md border border-solid border-gray-200 p-5 dark:border-[#263347]",
                            ),
                            html.Div(
                                [
                                    dac.Icon(
                                        icon="api-outlined",
                                        className="mb-3 text-2xl text-blue-600",
                                    ),
                                    dac.Title(text("overview_callbacks", locale), level=4),
                                    dac.Paragraph(
                                        text("overview_callbacks_description", locale),
                                        type="secondary",
                                        className="mb-0",
                                    ),
                                ],
                                className="rounded-md border border-solid border-gray-200 p-5 dark:border-[#263347]",
                            ),
                            html.Div(
                                [
                                    dac.Icon(
                                        icon="control-outlined",
                                        className="mb-3 text-2xl text-blue-600",
                                    ),
                                    dac.Title(text("overview_global_config", locale), level=4),
                                    dac.Paragraph(
                                        text("overview_global_config_description", locale),
                                        type="secondary",
                                        className="mb-0",
                                    ),
                                ],
                                className="rounded-md border border-solid border-gray-200 p-5 dark:border-[#263347]",
                            ),
                        ],
                        className="grid gap-4 md:grid-cols-3",
                    ),
                ],
                className="mb-12",
            ),
            html.Section(
                [
                    dac.Title(
                        text("overview_function_reference", locale),
                        level=3,
                        className="mb-2",
                    ),
                    dac.Paragraph(
                        text("overview_function_reference_description", locale),
                        type="secondary",
                    ),
                    dac.Title(
                        text("overview_function_props_how", locale),
                        level=4,
                        className="mb-2",
                    ),
                    dac.Paragraph(
                        text("overview_function_props_how_description", locale),
                        type="secondary",
                    ),
                    html.Div(
                        [
                            overview_code(
                                "Python",
                                FUNCTION_PROPS_BASIC_PYTHON_CODE,
                                language="python",
                                copyable=True,
                                show_line_numbers=True,
                            ),
                            overview_code(
                                "assets/formatUsd.js",
                                FUNCTION_PROPS_BASIC_JAVASCRIPT_CODE,
                                language="javascript",
                                copyable=True,
                                show_line_numbers=True,
                            ),
                        ],
                        className="grid min-w-0 items-stretch gap-4 lg:grid-cols-2",
                    ),
                    dac.Title(
                        text("overview_function_props_options", locale),
                        level=4,
                        className="mb-2 mt-6",
                    ),
                    dac.Paragraph(
                        text("overview_function_props_options_description", locale),
                        type="secondary",
                    ),
                    html.Div(
                        [
                            overview_code(
                                "Python",
                                FUNCTION_PROPS_COMPONENT_PYTHON_CODE,
                                language="python",
                                copyable=True,
                                show_line_numbers=True,
                            ),
                            overview_code(
                                "assets/functions.js",
                                FUNCTION_PROPS_COMPONENT_JAVASCRIPT_CODE,
                                language="javascript",
                                copyable=True,
                                show_line_numbers=True,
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
