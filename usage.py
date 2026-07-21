import textwrap
import time

from dash import ALL, Dash, Input, Output, State, clientside_callback, ctx, dcc, html, no_update

import dash_antd_components as ant

app = Dash(__name__, update_title=None, suppress_callback_exceptions=True, title="Dash Ant Design 组件示例")
app.index_string = r"""<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <script>
            (() => {
                try {
                    const preferences = JSON.parse(
                        window.localStorage.getItem("usage-preferences") || "null"
                    );
                    const isDark = preferences && preferences.theme === "dark";
                    document.documentElement.classList.toggle("dark", isDark);
                    document.documentElement.style.colorScheme = isDark ? "dark" : "light";
                } catch (_error) {
                    window.localStorage.removeItem("usage-preferences");
                }

                const pathname = window.location.pathname.replace(/\/+$/, "");
                const standaloneMatch = pathname.match(/\/examples\/([a-z0-9-]+)$/i);
                const isComponents = /\/components$/i.test(pathname);
                if (standaloneMatch || isComponents) {
                    const routeStyle = document.createElement("style");
                    routeStyle.id = "usage-route-bootstrap";
                    routeStyle.textContent = standaloneMatch
                        ? `#usage-sider,#usage-header,#usage-overview-page{display:none!important}` +
                          `#usage-button-demo-grid{display:block!important}` +
                          `[data-usage-demo-id]{display:none!important}` +
                          `[data-usage-demo-id="${standaloneMatch[1]}"]{display:block!important}`
                        : `#usage-overview-page{display:none!important}` +
                          `[data-usage-demo-id]{display:block!important}`;
                    document.head.appendChild(routeStyle);
                }
            })();
        </script>
        <style>
            :root {
                --usage-scrollbar-thumb: #eaeaea;
                --usage-scrollbar-thumb-hover: #d4d4d4;
                --usage-loader-background: #ffffff;
                --usage-loader-color: #1677ff;
            }
            :root.dark {
                --usage-scrollbar-thumb: #424242;
                --usage-scrollbar-thumb-hover: #595959;
                --usage-loader-background: #0f0f0f;
                --usage-loader-color: #4096ff;
            }
            * {
                scrollbar-width: thin;
                scrollbar-color: var(--usage-scrollbar-thumb) transparent;
            }
            *::-webkit-scrollbar {
                width: 8px;
                height: 8px;
            }
            *::-webkit-scrollbar-track {
                background: transparent;
            }
            *::-webkit-scrollbar-thumb {
                background-color: var(--usage-scrollbar-thumb);
                border: 2px solid transparent;
                border-radius: 999px;
                background-clip: padding-box;
            }
            *::-webkit-scrollbar-thumb:hover {
                background-color: var(--usage-scrollbar-thumb-hover);
            }
            html, body {
                height: 100%;
                overflow: hidden;
                overscroll-behavior-x: contain;
            }
            ._dash-loading {
                align-items: center;
                background: var(--usage-loader-background);
                color: transparent;
                display: flex;
                inset: 0;
                justify-content: center;
                position: fixed;
                z-index: 9999;
            }
            .usage-initial-loader {
                display: grid;
                gap: 5px;
                grid-template-columns: repeat(2, 12px);
                transform: rotate(45deg);
            }
            .usage-initial-loader > span {
                animation: usage-loader-pulse 1.2s ease-in-out infinite;
                background: var(--usage-loader-color);
                border-radius: 3px;
                box-shadow: 0 2px 8px color-mix(in srgb, var(--usage-loader-color) 35%, transparent);
                display: block;
                height: 12px;
                width: 12px;
            }
            .usage-initial-loader > span:nth-child(2) {
                animation-delay: 0.15s;
            }
            .usage-initial-loader > span:nth-child(3) {
                animation-delay: 0.45s;
            }
            .usage-initial-loader > span:nth-child(4) {
                animation-delay: 0.3s;
            }
            @keyframes usage-loader-pulse {
                0%, 100% {
                    opacity: 0.25;
                    transform: scale(0.72);
                }
                50% {
                    opacity: 1;
                    transform: scale(1);
                }
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <script>
            (() => {
                const loading = document.querySelector("._dash-loading");
                if (!loading) return;

                loading.replaceChildren();
                loading.setAttribute("role", "status");
                loading.setAttribute("aria-label", "页面加载中");

                const icon = document.createElement("span");
                icon.className = "usage-initial-loader";
                icon.setAttribute("aria-hidden", "true");
                for (let index = 0; index < 4; index += 1) {
                    icon.appendChild(document.createElement("span"));
                }
                loading.appendChild(icon);
            })();
        </script>
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>"""


def demo_panel(panel_id, title, description, children, *, wide=False):
    return html.Div(
        html.Section(
            [
                html.Div(
                    [
                        html.Div(
                            [
                                ant.Title(
                                    title,
                                    level=4,
                                    className="m-0 text-slate-900 dark:text-slate-100",
                                ),
                                ant.Text(description, type="secondary"),
                            ],
                            className="min-w-0",
                        ),
                        ant.Dropdown(
                            ant.Button(
                                icon=ant.Icon(icon="MoreOutlined"),
                                type="text",
                                shape="circle",
                                **{"aria-label": f"{title}更多操作"},
                            ),
                            id={"type": "usage-demo-more", "index": panel_id},
                            menu={
                                "items": [
                                    {
                                        "key": "open",
                                        "icon": ant.Icon(icon="ExportOutlined"),
                                        "label": "新窗口打开示例",
                                        "href": app.get_relative_path(f"/examples/{panel_id}"),
                                        "target": "_blank",
                                    },
                                    {
                                        "key": "code",
                                        "icon": ant.Icon(icon="CodeOutlined"),
                                        "label": "查看示例代码",
                                    },
                                ]
                            },
                            trigger=["click"],
                            placement="bottomRight",
                        ),
                    ],
                    className="mb-5 flex items-start justify-between gap-4",
                ),
                children,
            ],
            id=panel_id,
            className=(
                "scroll-mt-24 rounded-lg border border-solid border-slate-200 bg-white p-6 shadow-sm "
                "dark:border-[#303030] dark:bg-[#141414]"
            ),
        ),
        id={"type": "usage-demo-panel", "index": panel_id},
        className="xl:col-span-2" if wide else "",
        hidden=True,
        **{"data-usage-demo-id": panel_id},
    )


def example_code(source):
    return textwrap.dedent(source).strip()


DEMO_CODES = {
    "button": example_code(
        """
        ant.Flex(
            [
                ant.Button("Primary Button", type="primary"),
                ant.Button("Default Button"),
                ant.Button("Dashed Button", type="dashed"),
                ant.Button("Text Button", type="text"),
                ant.Button("Link Button", type="link"),
            ],
            gap="small",
            wrap=True,
        )
        """
    ),
    "button-color-variant": example_code(
        """
        ant.Flex(
            [
                ant.Flex(
                    [
                        ant.Button(variant.title(), color=color, variant=variant)
                        for variant in ["solid", "outlined", "dashed", "filled", "text", "link"]
                    ],
                    gap="small",
                    wrap=True,
                )
                for color in ["default", "primary", "danger", "pink", "purple", "cyan"]
            ],
            vertical=True,
            gap="small",
        )
        """
    ),
    "button-icon": example_code(
        """
        ant.Flex(
            [
                ant.Flex(
                    [
                        ant.Tooltip(
                            ant.Button(type="primary", shape="circle", icon=ant.Icon(icon="SearchOutlined")),
                            title="search",
                        ),
                        ant.Button("A", type="primary", shape="circle"),
                        ant.Button("Search", type="primary", icon=ant.Icon(icon="SearchOutlined")),
                        ant.Tooltip(
                            ant.Button(shape="circle", icon=ant.Icon(icon="SearchOutlined")),
                            title="search",
                        ),
                        ant.Button("Search", icon=ant.Icon(icon="SearchOutlined")),
                    ],
                    gap="small",
                    wrap=True,
                ),
                ant.Flex(
                    [
                        ant.Tooltip(
                            ant.Button(shape="circle", icon=ant.Icon(icon="SearchOutlined")),
                            title="search",
                        ),
                        ant.Button("Search", icon=ant.Icon(icon="SearchOutlined")),
                        ant.Tooltip(
                            ant.Button(type="dashed", shape="circle", icon=ant.Icon(icon="SearchOutlined")),
                            title="search",
                        ),
                        ant.Button("Search", type="dashed", icon=ant.Icon(icon="SearchOutlined")),
                        ant.Button(
                            icon=ant.Icon(icon="SearchOutlined"),
                            href="https://www.google.com",
                            target="_blank",
                        ),
                    ],
                    gap="small",
                    wrap=True,
                ),
            ],
            vertical=True,
            gap="small",
        )
        """
    ),
    "button-icon-placement": example_code(
        """
        html.Div(
            [
                ant.RadioGroup(
                    id="button-icon-placement-control",
                    value="end",
                    optionType="button",
                    options=[
                        {"label": "start", "value": "start"},
                        {"label": "end", "value": "end"},
                    ],
                ),
                ant.Divider("Preview", titlePlacement="left", plain=True),
                ant.Flex(
                    [
                        ant.Button(
                            "Search",
                            id={"type": "button-icon-placement-demo", "index": index},
                            type=button_type,
                            icon=ant.Icon(icon="SearchOutlined"),
                            iconPlacement="end",
                            loading=loading,
                        )
                        for index, button_type, loading in [
                            ("primary", "primary", False),
                            ("default", "default", False),
                            ("text", "text", False),
                            ("dashed", "dashed", False),
                            ("loading", "primary", True),
                        ]
                    ],
                    gap="small",
                    wrap=True,
                ),
            ]
        )

        clientside_callback(
            "function(value, ids) { return (ids || []).map(() => value); }",
            Output({"type": "button-icon-placement-demo", "index": ALL}, "iconPlacement"),
            Input("button-icon-placement-control", "value"),
            State({"type": "button-icon-placement-demo", "index": ALL}, "id"),
        )
        """
    ),
    "button-size": example_code(
        """
        html.Div(
            [
                ant.RadioGroup(
                    id="button-size-control",
                    value="large",
                    optionType="button",
                    options=[
                        {"label": "Large", "value": "large"},
                        {"label": "Medium", "value": "medium"},
                        {"label": "Small", "value": "small"},
                    ],
                ),
                ant.Divider("Preview", titlePlacement="left", plain=True),
                ant.Flex(
                    [
                        ant.Button(
                            label,
                            id={"type": "button-size-demo", "index": index},
                            type=button_type,
                            shape=shape,
                            icon=ant.Icon(icon="DownloadOutlined") if with_icon else None,
                            size="large",
                        )
                        for index, label, button_type, shape, with_icon in [
                            ("primary", "Primary", "primary", "default", False),
                            ("default", "Default", "default", "default", False),
                            ("dashed", "Dashed", "dashed", "default", False),
                            ("link", "Link", "link", "default", False),
                            ("download-circle", None, "primary", "circle", True),
                            ("download-round", "Download", "primary", "round", True),
                            ("download", "Download", "primary", "default", True),
                        ]
                    ],
                    gap="small",
                    wrap=True,
                ),
            ]
        )

        clientside_callback(
            "function(value, ids) { return (ids || []).map(() => value); }",
            Output({"type": "button-size-demo", "index": ALL}, "size"),
            Input("button-size-control", "value"),
            State({"type": "button-size-demo", "index": ALL}, "id"),
        )
        """
    ),
    "button-disabled": example_code(
        """
        ant.Flex(
            [
                ant.Flex(
                    [
                        ant.Button(label, **props),
                        ant.Button(f"{label}(disabled)", disabled=True, **props),
                    ],
                    gap="small",
                )
                for label, props in [
                    ("Primary", {"type": "primary"}),
                    ("Default", {}),
                    ("Dashed", {"type": "dashed"}),
                    ("Text", {"type": "text"}),
                    ("Link", {"type": "link"}),
                    ("Href Primary", {"type": "primary", "href": "https://ant.design/index-cn"}),
                    ("Danger Default", {"danger": True}),
                    ("Danger Text", {"danger": True, "type": "text"}),
                    ("Danger Link", {"danger": True, "type": "link"}),
                ]
            ],
            vertical=True,
            gap="small",
        )
        """
    ),
    "button-loading": example_code(
        """
        ant.Flex(
            [
                ant.Flex(
                    [
                        ant.Button("Loading", type="primary", loading=True),
                        ant.Button("Loading", type="primary", size="small", loading=True),
                        ant.Button(
                            type="primary",
                            icon=ant.Icon(icon="PoweroffOutlined"),
                            loading=True,
                        ),
                        ant.Button(
                            "Loading Icon",
                            type="primary",
                            loading={"icon": ant.Icon(icon="SyncOutlined", spin=True)},
                        ),
                    ],
                    gap="small",
                    wrap=True,
                ),
                ant.Flex(
                    [
                        ant.Button(
                            label,
                            id=button_id,
                            type="primary",
                            icon=ant.Icon(icon="PoweroffOutlined") if with_icon else None,
                            iconPlacement=placement,
                            onClick={
                                "function": "button.showLoading",
                                "options": {"id": button_id},
                            },
                        )
                        for button_id, label, with_icon, placement in [
                            ("button-loading-start", "Icon Start", False, "start"),
                            ("button-loading-end", "Icon End", False, "end"),
                            ("button-loading-replace", "Icon Replace", True, "start"),
                            ("button-loading-icon-only", None, True, "start"),
                            ("button-loading-custom", "Loading Icon", True, "start"),
                        ]
                    ],
                    gap="small",
                    wrap=True,
                ),
            ],
            vertical=True,
            gap="small",
        )
        """
    ),
    "button-multiple": example_code(
        """
        ant.Flex(
            [
                ant.Button("primary", type="primary"),
                ant.Button("secondary"),
                ant.SpaceCompact(
                    [
                        ant.Button("Actions"),
                        ant.Dropdown(
                            ant.Button(icon=ant.Icon(icon="EllipsisOutlined")),
                            menu={"items": [
                                {"key": "1", "label": "1st item"},
                                {"key": "2", "label": "2nd item"},
                                {"key": "3", "label": "3rd item"},
                            ]},
                            placement="bottomRight",
                        ),
                    ]
                ),
            ],
            vertical=True,
            align="flex-start",
            gap="small",
        )
        """
    ),
    "button-ghost": example_code(
        """
        html.Div(
            ant.Flex(
                [
                    ant.Button("Primary", type="primary", ghost=True),
                    ant.Button("Default", ghost=True),
                    ant.Button("Dashed", type="dashed", ghost=True),
                    ant.Button("Danger", type="primary", danger=True, ghost=True),
                ],
                gap="small",
                wrap=True,
            ),
            className="rounded-md bg-[#bec8c8] p-6 dark:bg-[#303030]",
        )
        """
    ),
    "button-danger": example_code(
        """
        ant.Flex(
            [
                ant.Button("Primary", type="primary", danger=True),
                ant.Button("Default", danger=True),
                ant.Button("Dashed", type="dashed", danger=True),
                ant.Button("Text", type="text", danger=True),
                ant.Button("Link", type="link", danger=True),
            ],
            gap="small",
            wrap=True,
        )
        """
    ),
    "button-block": example_code(
        """
        ant.Flex(
            [
                ant.Button("Primary", type="primary", block=True),
                ant.Button("Default", block=True),
                ant.Button("Dashed", type="dashed", block=True),
                ant.Button("disabled", disabled=True, block=True),
                ant.Button("text", type="text", block=True),
                ant.Button("Link", type="link", block=True),
            ],
            vertical=True,
            gap="small",
            className="w-full",
        )
        """
    ),
    "button-gradient": example_code(
        """
        ant.Flex(
            [
                ant.Button(
                    "Gradient Button",
                    type="primary",
                    size="large",
                    icon=ant.Icon(icon="AntDesignOutlined"),
                    classNames={"root": "border-0 bg-gradient-to-br from-violet-600 to-sky-400"},
                ),
                ant.Button("Button", size="large"),
            ],
            gap="small",
            wrap=True,
        )
        """
    ),
    "button-wave": example_code(
        """
        ant.Flex(
            [
                ant.ConfigProvider(ant.Button("Disabled", type="primary"), wave={"disabled": True}),
                ant.ConfigProvider(ant.Button("Default", type="primary")),
                ant.ConfigProvider(
                    ant.Button("Inset", type="primary"),
                    wave={"showEffect": {"function": "wave.showInsetEffect"}},
                ),
                ant.ConfigProvider(
                    ant.Button("Shake", type="primary"),
                    wave={"showEffect": {"function": "wave.showShakeEffect"}},
                ),
                ant.HappyProvider(ant.Button("Happy Work", type="primary")),
            ],
            gap="large",
            wrap=True,
        )
        """
    ),
    "button-chinese-space": example_code(
        """
        ant.Flex(
            [
                ant.Button("确定", type="primary", autoInsertSpace=False),
                ant.Button("确定", type="primary", autoInsertSpace=True),
            ],
            gap="small",
            wrap=True,
        )
        """
    ),
    "button-disabled-background": example_code(
        """
        ant.ConfigProvider(
            ant.Flex(
                [
                    ant.Button("Primary Button", type="primary", disabled=True),
                    ant.Button("Default Button", disabled=True),
                    ant.Button("Dashed Button", type="dashed", disabled=True),
                ],
                gap="small",
                wrap=True,
            ),
            theme={"components": {"Button": {
                "defaultBgDisabled": "rgba(0,0,0,0.1)",
                "dashedBgDisabled": "rgba(0,0,0,0.4)",
            }}},
        )
        """
    ),
    "button-semantic": example_code(
        """
        ant.Flex(
            [
                ant.Button(
                    "Object",
                    classNames={"root": "h-auto rounded-md border border-solid px-4 py-2"},
                    styles={"root": {"boxShadow": "0 1px 2px rgba(0,0,0,0.05)"}},
                ),
                ant.Button(
                    "Function",
                    type="primary",
                    classNames={"root": "h-auto rounded-md border border-solid px-4 py-2"},
                    styles={"function": "button.semanticStyles"},
                ),
            ],
            gap="small",
            wrap=True,
        )
        """
    ),
    "float-button": example_code(
        """
        html.Div(
            [
                ant.FloatButtonGroup(
                    [
                        ant.FloatButton(icon=ant.Icon(icon="QuestionOutlined")),
                        ant.FloatButton(icon=ant.Icon(icon="SettingOutlined")),
                        ant.FloatButton(icon=ant.Icon(icon="MailOutlined")),
                    ],
                    id="float-button-group-basic-event",
                    trigger="click",
                    open=False,
                    type="primary",
                    className="absolute bottom-6 end-6",
                ),
                ant.Text(
                    id="float-button-group-basic-event-output",
                    type="secondary",
                ),
            ],
            className=(
                "relative h-64 overflow-hidden rounded-lg border border-solid "
                "border-slate-200 bg-slate-50 p-4 dark:border-[#303030] "
                "dark:bg-[#1f1f1f]"
            ),
        )

        @app.callback(
            Output("float-button-group-basic-event-output", "children"),
            Input("float-button-group-basic-event", "open"),
        )
        def show_float_button_state(is_open):
            return f"open: {bool(is_open)}"
        """
    ),
    "loading": example_code(
        """
        ant.Button("按钮示例", id="button-auto-spin-demo")

        @app.callback(
            Input("button-auto-spin-demo", "n_clicks"),
            running=[
                (Output("button-auto-spin-demo", "loading"), True, False),
                (Output("button-auto-spin-demo", "children"), "计算中", "按钮示例"),
            ],
            prevent_initial_call=True,
        )
        def run_task(_n_clicks):
            time.sleep(1)
        """
    ),
    "modal": example_code(
        """
        ant.Button("打开模态框", id="usage-open-modal", type="primary")
        ant.Modal(
            ant.Paragraph("这是由 Button 触发并通过 Dash 回调控制的模态框。"),
            id="usage-button-modal",
            title="基础模态框",
            open=False,
            okText="确认",
            cancelText="取消",
        )

        clientside_callback(
            '''
            function(_openClicks, _confirms, _cancels) {
                return dash_clientside.callback_context.triggered_id === "usage-open-modal";
            }
            ''',
            Output("usage-button-modal", "open"),
            Input("usage-open-modal", "n_clicks"),
            Input("usage-button-modal", "n_confirms"),
            Input("usage-button-modal", "n_cancels"),
            prevent_initial_call=True,
        )
        """
    ),
    "browser-action": example_code(
        """
        ant.Button(
            "下载浏览器端生成的文本",
            type="dashed",
            icon=ant.Icon(icon="DownloadOutlined"),
            onClick={
                "function": "button.downloadText",
                "options": {
                    "filename": "dash-ant-design-example.txt",
                    "content": "This file was generated directly in the browser.",
                },
            },
        )
        """
    ),
    "date-picker": example_code(
        """
        ant.Flex(
            [
                ant.DatePicker(picker="date", placeholder="选择日期"),
                ant.DatePicker(picker="month", placeholder="选择月份"),
                ant.DatePicker(picker="week", placeholder="选择周"),
                ant.DatePicker(picker="year", placeholder="选择年份"),
                ant.DatePicker(picker="quarter", placeholder="选择季度"),
            ],
            wrap=True,
            gap="small",
        )
        """
    ),
    "date-format": example_code(
        """
        ant.Space(
            [
                ant.DatePicker(value="2015/01/01", format="YYYY/MM/DD"),
                ant.DatePicker(
                    value="01/01/2015",
                    format=["DD/MM/YYYY", "DD/MM/YY", "DD-MM-YYYY", "DD-MM-YY"],
                ),
                ant.DatePicker(value="2015/01", format="YYYY/MM", picker="month"),
                ant.DatePicker(
                    value="2026-07-20",
                    format={"function": "datePicker.customWeekStartEndFormat"},
                    picker="week",
                ),
                ant.DateRangePicker(
                    value=["2015/01/01", "2015/01/01"],
                    format="YYYY/MM/DD",
                ),
                ant.DatePicker(
                    value="2015-01-01",
                    format={"function": "datePicker.customFormat"},
                ),
            ],
            vertical=True,
            size=12,
            className="w-full",
        )
        """
    ),
    "date-footer": example_code(
        """
        ant.Space(
            [
                ant.DatePicker(
                    renderExtraFooter={"function": "datePicker.renderExtraFooter"}
                ),
                ant.DatePicker(
                    renderExtraFooter={"function": "datePicker.renderExtraFooter"},
                    showTime=True,
                ),
                ant.DateRangePicker(
                    renderExtraFooter={"function": "datePicker.renderExtraFooter"}
                ),
                ant.DateRangePicker(
                    renderExtraFooter={"function": "datePicker.renderExtraFooter"},
                    showTime=True,
                ),
                ant.DatePicker(
                    renderExtraFooter={"function": "datePicker.renderExtraFooter"},
                    picker="month",
                ),
            ],
            vertical=True,
            size=12,
            className="w-full",
        )
        """
    ),
    "date-locale": example_code(
        """
        ant.Space(
            [
                ant.DateRangePicker(
                    picker="week",
                    value=["2026-30周", "2026-31周"],
                ),
                ant.ConfigProvider(
                    ant.DateRangePicker(
                        picker="week",
                        value=["2026-30th", "2026-31st"],
                    ),
                    locale="en-us",
                ),
            ],
            vertical=True,
        )
        """
    ),
    "date-range": example_code(
        """
        ant.Flex(
            [
                ant.DateRangePicker(picker="date"),
                ant.DateRangePicker(picker="month"),
                ant.DateRangePicker(picker="week"),
                ant.DateRangePicker(picker="year"),
                ant.DateRangePicker(picker="quarter"),
            ],
            vertical=True,
            gap="small",
        )
        """
    ),
}


DEMO_JS_CODES = {
    "button": "",
    "button-loading": example_code(
        """
        const funcs = (window.dashAntdFunctions = window.dashAntdFunctions || {});
        funcs.button = funcs.button || {};

        funcs.button.showLoading = (_payload, options) => {
            dash_clientside.set_props(options.id, { loading: true });
            window.setTimeout(() => {
                dash_clientside.set_props(options.id, { loading: false });
            }, 3000);
        };
        """
    ),
    "button-semantic": example_code(
        """
        const funcs = (window.dashAntdFunctions = window.dashAntdFunctions || {});
        funcs.button = funcs.button || {};

        funcs.button.semanticStyles = (info) =>
            info.props.type === 'primary'
                ? {
                    root: { backgroundColor: '#171717' },
                    content: { color: '#fff' },
                }
                : {};
        """
    ),
    "button-wave": example_code(
        """
        const funcs = (window.dashAntdFunctions = window.dashAntdFunctions || {});
        funcs.wave = funcs.wave || {};

        const createHolder = (node) => {
            const borderWidth = Number.parseInt(getComputedStyle(node).borderWidth, 10) || 0;
            const holder = document.createElement('div');
            Object.assign(holder.style, {
                position: 'absolute',
                inset: `-${borderWidth}px`,
                borderRadius: 'inherit',
                background: 'transparent',
                zIndex: '999',
                pointerEvents: 'none',
                overflow: 'hidden',
            });
            node.appendChild(holder);
            return holder;
        };

        funcs.wave.showInsetEffect = (node, { event, component }) => {
            if (component !== 'Button') return;
            const holder = createHolder(node);
            const rect = holder.getBoundingClientRect();
            const dot = document.createElement('div');
            Object.assign(dot.style, {
                position: 'absolute',
                insetInlineStart: `${event.clientX - rect.left}px`,
                top: `${event.clientY - rect.top}px`,
                width: '0',
                height: '0',
                borderRadius: '50%',
                background: 'rgba(255, 255, 255, 0.65)',
                transform: 'translate3d(-50%, -50%, 0)',
                transition: 'all 1s ease-out',
            });
            holder.appendChild(dot);
            requestAnimationFrame(() => {
                dot.ontransitionend = () => holder.remove();
                dot.style.width = '200px';
                dot.style.height = '200px';
                dot.style.opacity = '0';
            });
        };

        funcs.wave.showShakeEffect = (node, { component }) => {
            if (component !== 'Button') return;
            const sequence = [0, -15, 15, -5, 5, 0];
            let step = 0;
            const loop = () => requestAnimationFrame(() => {
                const index = Math.floor(step / 10);
                const current = sequence[index];
                const next = sequence[index + 1];
                if (next === undefined) {
                    node.style.transform = '';
                    return;
                }
                node.style.transform = `rotate(${current + ((next - current) / 10) * (step % 10)}deg)`;
                step += 1;
                loop();
            });
            loop();
        };
        """
    ),
    "modal": example_code(
        """
        function(_openClicks, _confirms, _cancels) {
            return dash_clientside.callback_context.triggered_id === 'usage-open-modal';
        }
        """
    ),
    "browser-action": example_code(
        """
        const funcs = (window.dashAntdFunctions = window.dashAntdFunctions || {});
        funcs.button = funcs.button || {};

        funcs.button.downloadText = (payload, options) => {
            const blob = new Blob([options.content], { type: 'text/plain;charset=utf-8' });
            const url = URL.createObjectURL(blob);
            const anchor = document.createElement('a');
            anchor.href = url;
            anchor.download = options.filename;
            document.body.appendChild(anchor);
            anchor.click();
            anchor.remove();
            URL.revokeObjectURL(url);
        };
        """
    ),
    "date-format": example_code(
        """
        const funcs = (window.dashAntdFunctions = window.dashAntdFunctions || {});
        funcs.datePicker = funcs.datePicker || {};

        funcs.datePicker.customFormat = (value) =>
            `custom format: ${value.format('YYYY/MM/DD')}`;

        funcs.datePicker.customWeekStartEndFormat = (value) =>
            `${value.startOf('week').format('MM/DD')} ~ ${value.endOf('week').format('MM/DD')}`;
        """
    ),
    "date-footer": example_code(
        """
        const funcs = (window.dashAntdFunctions = window.dashAntdFunctions || {});
        funcs.datePicker = funcs.datePicker || {};

        funcs.datePicker.renderExtraFooter = () => React.createElement(
            window.dash_antd_components.Text,
            { type: 'secondary', setProps: () => {} },
            '额外的页脚内容',
        );
        """
    ),
}


sidebar_items = [
    {
        "key": "overview",
        "icon": ant.Icon(icon="AppstoreOutlined"),
        "label": "首页",
        "href": app.get_relative_path("/"),
    },
    {
        "key": "general",
        "icon": ant.Icon(icon="ProfileOutlined"),
        "label": "通用组件",
        "children": [
            {
                "key": "button",
                "label": "Button 按钮",
                "href": f"{app.get_relative_path('/components')}#button",
            },
            {
                "key": "float-button",
                "label": "FloatButton 悬浮按钮",
                "href": f"{app.get_relative_path('/components')}#float-button",
            },
        ],
    },
    {
        "key": "data-entry",
        "icon": ant.Icon(icon="FormOutlined"),
        "label": "数据录入",
        "children": [
            {
                "key": key,
                "label": label,
                "href": f"{app.get_relative_path('/components')}#{key}",
            }
            for key, label in [
                ("date-picker", "DatePicker 日期"),
                ("date-format", "日期格式"),
                ("date-footer", "扩展页脚"),
                ("date-locale", "全局语言"),
                ("date-range", "日期范围"),
            ]
        ],
    },
    {
        "key": "feedback",
        "icon": ant.Icon(icon="NotificationOutlined"),
        "label": "反馈交互",
        "children": [
            {
                "key": key,
                "label": label,
                "href": f"{app.get_relative_path('/components')}#{key}",
            }
            for key, label in [
                ("modal", "Modal 模态框"),
                ("loading", "加载状态"),
                ("browser-action", "浏览器端操作"),
            ]
        ],
    },
    {
        "key": "settings",
        "icon": ant.Icon(icon="SettingOutlined"),
        "label": "系统设置",
        "href": app.get_relative_path("/settings"),
    },
]


BREADCRUMB_ROUTES = {
    "overview": (None, None, "概览", "DashboardOutlined"),
    "button": ("Button 按钮", "ControlOutlined", "语法糖", "CodeOutlined"),
    "button-color-variant": ("Button 按钮", "ControlOutlined", "颜色与变体", "BgColorsOutlined"),
    "button-icon": ("Button 按钮", "ControlOutlined", "按钮图标", "SearchOutlined"),
    "button-icon-placement": ("Button 按钮", "ControlOutlined", "按钮图标位置", "AlignLeftOutlined"),
    "button-size": ("Button 按钮", "ControlOutlined", "按钮尺寸", "ColumnWidthOutlined"),
    "button-disabled": ("Button 按钮", "ControlOutlined", "不可用状态", "StopOutlined"),
    "button-loading": ("Button 按钮", "ControlOutlined", "加载中状态", "LoadingOutlined"),
    "button-multiple": ("Button 按钮", "ControlOutlined", "多个按钮组合", "GroupOutlined"),
    "button-ghost": ("Button 按钮", "ControlOutlined", "幽灵按钮", "BorderOutlined"),
    "button-danger": ("Button 按钮", "ControlOutlined", "危险按钮", "WarningOutlined"),
    "button-block": ("Button 按钮", "ControlOutlined", "Block 按钮", "ExpandOutlined"),
    "button-gradient": ("Button 按钮", "ControlOutlined", "渐变按钮", "HighlightOutlined"),
    "button-wave": ("Button 按钮", "ControlOutlined", "自定义按钮波纹", "ThunderboltOutlined"),
    "button-chinese-space": ("Button 按钮", "ControlOutlined", "移除汉字间距", "FontSizeOutlined"),
    "button-disabled-background": (
        "Button 按钮",
        "ControlOutlined",
        "自定义禁用背景",
        "FormatPainterOutlined",
    ),
    "button-semantic": ("Button 按钮", "ControlOutlined", "自定义语义样式", "SkinOutlined"),
    "float-button": (
        "通用组件",
        "ProfileOutlined",
        "FloatButton 悬浮按钮",
        "RadiusSettingOutlined",
    ),
    "date-picker": ("数据录入", "FormOutlined", "DatePicker 日期", "CalendarOutlined"),
    "date-format": ("数据录入", "FormOutlined", "日期格式", "FieldTimeOutlined"),
    "date-footer": ("数据录入", "FormOutlined", "扩展页脚", "InsertRowBelowOutlined"),
    "date-locale": ("数据录入", "FormOutlined", "全局语言", "GlobalOutlined"),
    "date-range": ("数据录入", "FormOutlined", "日期范围", "ScheduleOutlined"),
    "modal": ("反馈与交互", "NotificationOutlined", "Modal 模态框", "BlockOutlined"),
    "loading": ("反馈与交互", "NotificationOutlined", "加载状态", "LoadingOutlined"),
    "browser-action": (
        "反馈与交互",
        "NotificationOutlined",
        "浏览器端操作",
        "CodeOutlined",
    ),
    "settings": (None, None, "系统设置", "SettingOutlined"),
}


def breadcrumb_title(icon, label):
    return ant.Space(
        [ant.Icon(icon=icon), label],
        size="small",
    )


def breadcrumb_items(active_key="overview"):
    group, group_icon, current, current_icon = BREADCRUMB_ROUTES.get(active_key, BREADCRUMB_ROUTES["overview"])
    items = [
        {
            "key": "home",
            "title": breadcrumb_title("HomeOutlined", "首页"),
            "href": app.get_relative_path("/"),
        }
    ]
    if active_key == "overview":
        return items
    if group:
        items.append(
            {
                "key": f"group-{active_key}",
                "title": breadcrumb_title(group_icon, group),
            }
        )
    items.append(
        {
            "key": f"current-{active_key}",
            "title": breadcrumb_title(current_icon, current),
        }
    )
    return items


def header_search_index():
    return [
        {
            "key": key,
            "label": current,
            "href": (
                app.get_relative_path("/")
                if key == "overview"
                else (
                    app.get_relative_path("/settings")
                    if key == "settings"
                    else f"{app.get_relative_path('/components')}#{key}"
                )
            ),
            "keywords": f"{key} {group or ''} {current} 组件 示例 API 回调".lower(),
        }
        for key, (group, _group_icon, current, _current_icon) in BREADCRUMB_ROUTES.items()
    ]


def notification_items():
    return html.Div(
        [
            html.Div(
                [
                    ant.Badge(status="processing"),
                    html.Div(
                        [
                            ant.Text("组件示例已更新", strong=True),
                            ant.Text("新增 Header 搜索与导航交互。", type="secondary"),
                            ant.Text("刚刚", type="secondary", className="text-xs"),
                        ],
                        className="flex min-w-0 flex-1 flex-col gap-1",
                    ),
                ],
                className="flex gap-3 border-0 border-b border-solid border-slate-100 px-1 py-3 dark:border-[#303030]",
            ),
            html.Div(
                [
                    ant.Badge(status="success"),
                    html.Div(
                        [
                            ant.Text("构建检查通过", strong=True),
                            ant.Text("组件资源与浏览器端回调运行正常。", type="secondary"),
                            ant.Text("10 分钟前", type="secondary", className="text-xs"),
                        ],
                        className="flex min-w-0 flex-1 flex-col gap-1",
                    ),
                ],
                className="flex gap-3 px-1 py-3",
            ),
        ],
        id="usage-notification-list",
    )


BUTTON_API_ROWS = [
    {
        "property": "autoInsertSpace",
        "description": "是否在两个汉字之间自动插入空格。",
        "python_type": "bool",
        "default": "True",
        "version": "5.17.0",
        "global": "ConfigProvider.button",
    },
    {
        "property": "block",
        "description": "将按钮宽度扩展至父容器宽度。",
        "python_type": "bool",
        "default": "False",
        "version": "-",
        "global": "不支持",
    },
    {
        "property": "classNames",
        "description": "设置 root、icon、content 等语义结构的类名，也可传入函数引用。",
        "python_type": "dict[str, str] | FunctionReference",
        "default": "None",
        "version": "6.0.0",
        "global": "ConfigProvider.button",
    },
    {
        "property": "color",
        "description": "按钮颜色；支持 default、primary、danger 和 PresetColors。",
        "python_type": "Literal[default, primary, danger, PresetColors]",
        "default": "None（由 variant 推导）",
        "version": "5.21.0",
        "global": "ConfigProvider.button",
    },
    {
        "property": "danger",
        "description": "危险按钮语法糖；同时设置 color 时以 color 为准。",
        "python_type": "bool",
        "default": "False",
        "version": "-",
        "global": "不支持",
    },
    {
        "property": "disabled",
        "description": "禁用按钮；也会合并 ConfigProvider 的全局禁用状态。",
        "python_type": "bool",
        "default": "False",
        "version": "-",
        "global": "ConfigProvider.componentDisabled",
    },
    {
        "property": "ghost",
        "description": "使用透明背景并反转文字与边框颜色。",
        "python_type": "bool",
        "default": "False",
        "version": "-",
        "global": "不支持",
    },
    {
        "property": "href",
        "description": "设置跳转地址后按链接按钮渲染，站内链接使用无刷新导航。",
        "python_type": "str | None",
        "default": "None",
        "version": "-",
        "global": "不支持",
    },
    {
        "property": "htmlType",
        "description": "原生 button 的 type 属性。",
        "python_type": "Literal['button', 'submit', 'reset']",
        "default": "'button'",
        "version": "-",
        "global": "不支持",
    },
    {
        "property": "icon",
        "description": "按钮图标，传入 Dash 组件，例如 ant.Icon。",
        "python_type": "ComponentType | None",
        "default": "None",
        "version": "-",
        "global": "不支持",
    },
    {
        "property": "iconPlacement",
        "description": "图标位于文字的起始端或末端。",
        "python_type": "Literal['start', 'end']",
        "default": "'start'",
        "version": "-",
        "global": "不支持",
    },
    {
        "property": "iconPosition",
        "description": "已弃用，请使用 iconPlacement。",
        "python_type": "Literal['start', 'end'] | None",
        "default": "None",
        "version": "5.17.0",
        "global": "不支持",
    },
    {
        "property": "loading",
        "description": "加载状态；字典形式支持延迟时间和自定义图标。",
        "python_type": "bool | {'delay': Number, 'icon': ComponentType}",
        "default": "False",
        "version": "icon: 5.23.0",
        "global": "不支持",
    },
    {
        "property": "loadingIcon",
        "description": "仅通过 ConfigProvider.button 设置全局加载图标，不是 Button 构造参数。",
        "python_type": "ComponentType（ConfigProvider）",
        "default": "ant.Icon(icon='LoadingOutlined')",
        "version": "6.3.0",
        "global": "ConfigProvider.button",
    },
    {
        "property": "onClick",
        "description": "执行注册在 window.dashAntdFunctions 下的浏览器端函数；服务端回调请监听 n_clicks。",
        "python_type": "{'function': str, 'options'?: JSONValue}",
        "default": "None",
        "version": "Dash 扩展",
        "global": "不支持",
    },
    {
        "property": "shape",
        "description": "按钮形状。",
        "python_type": "Literal['default', 'circle', 'round']",
        "default": "'default'",
        "version": "-",
        "global": "ConfigProvider.button",
    },
    {
        "property": "size",
        "description": "按钮尺寸；省略时继承 ConfigProvider.componentSize。",
        "python_type": "Literal['large', 'medium', 'small']",
        "default": "'medium'",
        "version": "-",
        "global": "ConfigProvider.componentSize",
    },
    {
        "property": "styles",
        "description": "设置各语义结构的内联样式，也可传入函数引用。",
        "python_type": "dict[str, CSSProperties] | FunctionReference",
        "default": "None",
        "version": "6.0.0",
        "global": "ConfigProvider.button",
    },
    {
        "property": "target",
        "description": "链接按钮的 target，仅在设置 href 时生效。",
        "python_type": "str | None",
        "default": "None",
        "version": "-",
        "global": "不支持",
    },
    {
        "property": "type",
        "description": "按钮类型语法糖；同时设置 variant 与 color 时以后两者为准。",
        "python_type": "Literal['primary', 'dashed', 'link', 'text', 'default']",
        "default": "'default'",
        "version": "-",
        "global": "不支持",
    },
    {
        "property": "variant",
        "description": "按钮变体。",
        "python_type": "Literal['outlined', 'dashed', 'solid', 'filled', 'text', 'link']",
        "default": "None",
        "version": "5.21.0",
        "global": "ConfigProvider.button",
    },
]


BUTTON_DASH_API_ROWS = [
    {
        "property": "children",
        "description": "按钮内容。",
        "python_type": "ComponentType | str | int | float | None",
        "default": "None",
    },
    {
        "property": "id",
        "description": "用于 Dash 回调定位组件，支持字符串或模式匹配字典。",
        "python_type": "str | dict | None",
        "default": "None",
    },
    {
        "property": "n_clicks",
        "description": "按钮累计点击次数，可作为 Dash Input。",
        "python_type": "NumberType",
        "default": "0",
    },
    {
        "property": "debounce",
        "description": "点击防抖；True 使用 300ms，也可直接传入毫秒数。",
        "python_type": "bool | NumberType",
        "default": "False",
    },
    {
        "property": "className / style",
        "description": "根节点的 CSS 类名和内联样式。",
        "python_type": "str | dict[str, Any] | None",
        "default": "None",
    },
    {
        "property": "autoFocus / tabIndex",
        "description": "原生焦点与键盘导航属性。",
        "python_type": "bool | NumberType | None",
        "default": "False / None",
    },
    {
        "property": "role / aria-* / data-*",
        "description": "无障碍角色、ARIA 属性及自定义 data 属性。",
        "python_type": "str | None",
        "default": "None",
    },
    {
        "property": "hidden / dir / lang",
        "description": "通用可见性、文字方向和语言属性。",
        "python_type": "bool | Literal['auto', 'ltr', 'rtl'] | str | None",
        "default": "False / None",
    },
    {
        "property": "key",
        "description": "React 列表中的稳定键。",
        "python_type": "str | NumberType | None",
        "default": "None",
    },
    {
        "property": "prefixCls / rootClassName",
        "description": "Ant Design 样式前缀和根节点附加类名。",
        "python_type": "str | None",
        "default": "None",
    },
]


def button_demo_panels():
    variants = ["solid", "outlined", "dashed", "filled", "text", "link"]
    colors = ["default", "primary", "danger", "pink", "purple", "cyan"]
    placement_buttons = [
        ant.Button(
            "Search",
            id={"type": "button-icon-placement-demo", "index": index},
            type=button_type,
            icon=ant.Icon(icon="SearchOutlined"),
            iconPlacement="end",
            loading=loading,
        )
        for index, button_type, loading in [
            ("primary", "primary", False),
            ("default", "default", False),
            ("text", "text", False),
            ("dashed", "dashed", False),
            ("loading", "primary", True),
        ]
    ]
    size_buttons = [
        ant.Button(
            label,
            id={"type": "button-size-demo", "index": index},
            type=button_type,
            shape=shape,
            icon=ant.Icon(icon="DownloadOutlined") if with_icon else None,
            size="large",
        )
        for index, label, button_type, shape, with_icon in [
            ("primary", "Primary", "primary", "default", False),
            ("default", "Default", "default", "default", False),
            ("dashed", "Dashed", "dashed", "default", False),
            ("link", "Link", "link", "default", False),
            ("download-icon", None, "primary", "default", True),
            ("download-circle", None, "primary", "circle", True),
            ("download-round-icon", None, "primary", "round", True),
            ("download-round", "Download", "primary", "round", True),
            ("download", "Download", "primary", "default", True),
        ]
    ]

    return [
        demo_panel(
            "button",
            "语法糖",
            "通过 type 使用主按钮、次按钮、虚线按钮、文本按钮和链接按钮。",
            ant.Flex(
                [
                    ant.Button("Primary Button", type="primary"),
                    ant.Button("Default Button"),
                    ant.Button("Dashed Button", type="dashed"),
                    ant.Button("Text Button", type="text"),
                    ant.Button("Link Button", type="link"),
                ],
                gap="small",
                wrap=True,
            ),
        ),
        demo_panel(
            "button-color-variant",
            "颜色与变体",
            "同时设置 color 和 variant，可以组合出更多按钮样式。",
            ant.Flex(
                [
                    ant.Flex(
                        [ant.Button(variant.title(), color=color, variant=variant) for variant in variants],
                        gap="small",
                        wrap=True,
                    )
                    for color in colors
                ],
                vertical=True,
                gap="small",
            ),
        ),
        demo_panel(
            "button-icon",
            "按钮图标",
            "通过 icon 属性添加图标；只有图标时可配合 circle 形状与 Tooltip。",
            ant.Flex(
                [
                    ant.Flex(
                        [
                            ant.Tooltip(
                                ant.Button(type="primary", shape="circle", icon=ant.Icon(icon="SearchOutlined")),
                                title="search",
                            ),
                            ant.Button("A", type="primary", shape="circle"),
                            ant.Button("Search", type="primary", icon=ant.Icon(icon="SearchOutlined")),
                            ant.Tooltip(
                                ant.Button(shape="circle", icon=ant.Icon(icon="SearchOutlined")),
                                title="search",
                            ),
                            ant.Button("Search", icon=ant.Icon(icon="SearchOutlined")),
                        ],
                        gap="small",
                        wrap=True,
                    ),
                    ant.Flex(
                        [
                            ant.Tooltip(
                                ant.Button(shape="circle", icon=ant.Icon(icon="SearchOutlined")),
                                title="search",
                            ),
                            ant.Button("Search", icon=ant.Icon(icon="SearchOutlined")),
                            ant.Tooltip(
                                ant.Button(type="dashed", shape="circle", icon=ant.Icon(icon="SearchOutlined")),
                                title="search",
                            ),
                            ant.Button("Search", type="dashed", icon=ant.Icon(icon="SearchOutlined")),
                            ant.Button(
                                icon=ant.Icon(icon="SearchOutlined"),
                                href="https://www.google.com",
                                target="_blank",
                            ),
                        ],
                        gap="small",
                        wrap=True,
                    ),
                ],
                vertical=True,
                gap="small",
            ),
        ),
        demo_panel(
            "button-icon-placement",
            "按钮图标位置",
            "使用 iconPlacement 设置图标位于按钮文字的起始端或末端。",
            html.Div(
                [
                    ant.RadioGroup(
                        id="button-icon-placement-control",
                        value="end",
                        optionType="button",
                        options=[
                            {"label": "start", "value": "start"},
                            {"label": "end", "value": "end"},
                        ],
                    ),
                    ant.Divider("Preview", titlePlacement="left", plain=True),
                    ant.Flex(placement_buttons, gap="small", wrap=True),
                ]
            ),
        ),
        demo_panel(
            "button-size",
            "按钮尺寸",
            "按钮支持 large、medium 和 small 三种尺寸。",
            html.Div(
                [
                    ant.RadioGroup(
                        id="button-size-control",
                        value="large",
                        optionType="button",
                        options=[
                            {"label": "Large", "value": "large"},
                            {"label": "Medium", "value": "medium"},
                            {"label": "Small", "value": "small"},
                        ],
                    ),
                    ant.Divider("Preview", titlePlacement="left", plain=True),
                    ant.Flex(size_buttons, gap="small", wrap=True, align="flex-start"),
                ]
            ),
        ),
        demo_panel(
            "button-disabled",
            "不可用状态",
            "添加 disabled 属性可让按钮进入不可用状态。",
            ant.Flex(
                [
                    ant.Flex(
                        [ant.Button(label, **props), ant.Button(f"{label}(disabled)", disabled=True, **props)],
                        gap="small",
                        wrap=True,
                    )
                    for label, props in [
                        ("Primary", {"type": "primary"}),
                        ("Default", {}),
                        ("Dashed", {"type": "dashed"}),
                        ("Text", {"type": "text"}),
                        ("Link", {"type": "link"}),
                        ("Href Primary", {"type": "primary", "href": "https://ant.design/index-cn"}),
                        ("Danger Default", {"danger": True}),
                        ("Danger Text", {"danger": True, "type": "text"}),
                        ("Danger Link", {"danger": True, "type": "link"}),
                    ]
                ],
                vertical=True,
                gap="small",
            ),
            wide=True,
        ),
        demo_panel(
            "button-loading",
            "加载中状态",
            "通过 loading 显示加载状态；下排按钮点击后会持续加载 3 秒。",
            ant.Flex(
                [
                    ant.Flex(
                        [
                            ant.Button("Loading", type="primary", loading=True),
                            ant.Button("Loading", type="primary", size="small", loading=True),
                            ant.Button(type="primary", icon=ant.Icon(icon="PoweroffOutlined"), loading=True),
                            ant.Button(
                                "Loading Icon",
                                type="primary",
                                loading={"icon": ant.Icon(icon="SyncOutlined", spin=True)},
                            ),
                        ],
                        gap="small",
                        wrap=True,
                        align="center",
                    ),
                    ant.Flex(
                        [
                            ant.Button(
                                label,
                                id=button_id,
                                type="primary",
                                icon=ant.Icon(icon="PoweroffOutlined") if with_icon else None,
                                iconPlacement=placement,
                                onClick={
                                    "function": "button.showLoading",
                                    "options": {"id": button_id},
                                },
                            )
                            for button_id, label, with_icon, placement in [
                                ("button-loading-start", "Icon Start", False, "start"),
                                ("button-loading-end", "Icon End", False, "end"),
                                ("button-loading-replace", "Icon Replace", True, "start"),
                                ("button-loading-icon-only", None, True, "start"),
                                ("button-loading-custom", "Loading Icon", True, "start"),
                            ]
                        ],
                        gap="small",
                        wrap=True,
                    ),
                ],
                vertical=True,
                gap="small",
            ),
        ),
        demo_panel(
            "button-multiple",
            "多个按钮组合",
            "推荐将主按钮置于同一操作区最前，并把低频操作收入下拉菜单。",
            ant.Flex(
                [
                    ant.Button("primary", type="primary"),
                    ant.Button("secondary"),
                    ant.SpaceCompact(
                        [
                            ant.Button("Actions"),
                            ant.Dropdown(
                                ant.Button(icon=ant.Icon(icon="EllipsisOutlined")),
                                menu={
                                    "items": [
                                        {"key": "1", "label": "1st item"},
                                        {"key": "2", "label": "2nd item"},
                                        {"key": "3", "label": "3rd item"},
                                    ]
                                },
                                placement="bottomRight",
                            ),
                        ]
                    ),
                ],
                vertical=True,
                align="flex-start",
                gap="small",
            ),
        ),
        demo_panel(
            "button-ghost",
            "幽灵按钮",
            "ghost 会让按钮背景透明，适用于较深色背景。",
            html.Div(
                ant.Flex(
                    [
                        ant.Button("Primary", type="primary", ghost=True),
                        ant.Button("Default", ghost=True),
                        ant.Button("Dashed", type="dashed", ghost=True),
                        ant.Button("Danger", type="primary", danger=True, ghost=True),
                    ],
                    gap="small",
                    wrap=True,
                ),
                className="rounded-md bg-[#bec8c8] p-6 dark:bg-[#303030]",
            ),
        ),
        demo_panel(
            "button-danger",
            "危险按钮",
            "危险操作使用 danger 样式提醒用户谨慎操作。",
            ant.Flex(
                [
                    ant.Button("Primary", type="primary", danger=True),
                    ant.Button("Default", danger=True),
                    ant.Button("Dashed", type="dashed", danger=True),
                    ant.Button("Text", type="text", danger=True),
                    ant.Button("Link", type="link", danger=True),
                ],
                gap="small",
                wrap=True,
            ),
        ),
        demo_panel(
            "button-block",
            "Block 按钮",
            "block 属性让按钮宽度填满父容器。",
            ant.Flex(
                [
                    ant.Button("Primary", type="primary", block=True),
                    ant.Button("Default", block=True),
                    ant.Button("Dashed", type="dashed", block=True),
                    ant.Button("disabled", disabled=True, block=True),
                    ant.Button("text", type="text", block=True),
                    ant.Button("Link", type="link", block=True),
                ],
                vertical=True,
                gap="small",
                className="w-full",
            ),
            wide=True,
        ),
        demo_panel(
            "button-gradient",
            "渐变按钮",
            "通过语义 classNames 为主按钮应用渐变背景。",
            ant.Flex(
                [
                    ant.Button(
                        "Gradient Button",
                        type="primary",
                        size="large",
                        icon=ant.Icon(icon="AntDesignOutlined"),
                        classNames={"root": "border-0 bg-gradient-to-br from-violet-600 to-sky-400"},
                    ),
                    ant.Button("Button", size="large"),
                ],
                gap="small",
                wrap=True,
            ),
        ),
        demo_panel(
            "button-wave",
            "自定义按钮波纹",
            "ConfigProvider 可关闭波纹或注入自定义效果，HappyProvider 提供增强交互。",
            ant.Flex(
                [
                    ant.ConfigProvider(ant.Button("Disabled", type="primary"), wave={"disabled": True}),
                    ant.ConfigProvider(ant.Button("Default", type="primary")),
                    ant.ConfigProvider(
                        ant.Button("Inset", type="primary"),
                        wave={"showEffect": {"function": "wave.showInsetEffect"}},
                    ),
                    ant.ConfigProvider(
                        ant.Button("Shake", type="primary"),
                        wave={"showEffect": {"function": "wave.showShakeEffect"}},
                    ),
                    ant.HappyProvider(ant.Button("Happy Work", type="primary")),
                ],
                gap="large",
                wrap=True,
            ),
        ),
        demo_panel(
            "button-chinese-space",
            "移除两个汉字之间的空格",
            "autoInsertSpace=False 可以关闭两个汉字之间自动插入的空格。",
            ant.Flex(
                [
                    ant.Button("确定", type="primary", autoInsertSpace=False),
                    ant.Button("确定", type="primary", autoInsertSpace=True),
                ],
                gap="small",
                wrap=True,
            ),
        ),
        demo_panel(
            "button-disabled-background",
            "自定义禁用样式背景",
            "通过 Button 组件 Token 调整默认与虚线按钮的禁用背景。",
            ant.ConfigProvider(
                ant.Flex(
                    [
                        ant.Button("Primary Button", type="primary", disabled=True),
                        ant.Button("Default Button", disabled=True),
                        ant.Button("Dashed Button", type="dashed", disabled=True),
                    ],
                    gap="small",
                    wrap=True,
                ),
                theme={
                    "components": {
                        "Button": {
                            "defaultBgDisabled": "rgba(0,0,0,0.1)",
                            "dashedBgDisabled": "rgba(0,0,0,0.4)",
                        }
                    }
                },
            ),
        ),
        demo_panel(
            "button-semantic",
            "自定义语义结构的样式和类",
            "classNames 与 styles 可分别定制 Button 的 root、icon 和 content。",
            ant.Flex(
                [
                    ant.Button(
                        "Object",
                        classNames={"root": "h-auto rounded-md border border-solid px-4 py-2"},
                        styles={"root": {"boxShadow": "0 1px 2px rgba(0,0,0,0.05)"}},
                    ),
                    ant.Button(
                        "Function",
                        type="primary",
                        classNames={"root": "h-auto rounded-md border border-solid px-4 py-2"},
                        styles={"function": "button.semanticStyles"},
                    ),
                ],
                gap="small",
                wrap=True,
            ),
        ),
    ]


def button_demo_grid():
    panels = button_demo_panels()
    return html.Div(
        [
            html.Div(panels[::2], className="flex min-w-0 flex-col gap-5"),
            html.Div(panels[1::2], className="flex min-w-0 flex-col gap-5"),
        ],
        id="usage-button-demo-grid",
        className="grid grid-cols-1 gap-5 xl:col-span-2 xl:grid-cols-2",
    )


def button_api_section():
    api_columns = [
        {"title": "属性", "dataIndex": "property", "key": "property", "width": 170, "fixed": "left"},
        {"title": "说明", "dataIndex": "description", "key": "description", "width": 380},
        {"title": "类型", "dataIndex": "python_type", "key": "python_type", "width": 430},
        {"title": "有效默认值", "dataIndex": "default", "key": "default", "width": 220},
        {"title": "Ant Design 版本", "dataIndex": "version", "key": "version", "width": 150},
        {"title": "全局配置", "dataIndex": "global", "key": "global", "width": 210},
    ]
    dash_columns = [
        {"title": "属性", "dataIndex": "property", "key": "property", "width": 210},
        {"title": "说明", "dataIndex": "description", "key": "description", "width": 480},
        {"title": "类型", "dataIndex": "python_type", "key": "python_type", "width": 460},
        {"title": "有效默认值", "dataIndex": "default", "key": "default", "width": 220},
    ]

    return html.Div(
        html.Section(
            [
                ant.Title("API", level=3, className="m-0"),
                ant.Paragraph(
                    [
                        "属性顺序与 Ant Design 文档保持一致。Python 构造器中的可选参数可以省略为 ",
                        ant.Text("None", code=True),
                        "；表格中的默认值表示组件渲染后的有效值。",
                    ],
                    type="secondary",
                    className="mb-5 mt-2",
                ),
                ant.Table(
                    id="button-api-table",
                    columns=api_columns,
                    dataSource=[{**row, "key": row["property"]} for row in BUTTON_API_ROWS],
                    pagination=False,
                    rowKey="property",
                    size="small",
                    scroll={"x": 1560},
                ),
                ant.Divider("Dash 通用属性与回调", titlePlacement="left"),
                ant.Paragraph(
                    "以下属性由 Dash 组件模型补充，或由 Ant Design 通用 DOM 属性转换而来。",
                    type="secondary",
                ),
                ant.Table(
                    id="button-dash-api-table",
                    columns=dash_columns,
                    dataSource=[{**row, "key": row["property"]} for row in BUTTON_DASH_API_ROWS],
                    pagination=False,
                    rowKey="property",
                    size="small",
                    scroll={"x": 1370},
                ),
                ant.Alert(
                    title="PresetColors",
                    description=(
                        "'blue' | 'purple' | 'cyan' | 'green' | 'magenta' | 'pink' | 'red' | "
                        "'orange' | 'yellow' | 'volcano' | 'geekblue' | 'lime' | 'gold'"
                    ),
                    type="info",
                    showIcon=True,
                    className="mt-5",
                ),
            ],
            id="button-api",
            className=(
                "rounded-lg border border-solid border-slate-200 bg-white p-6 shadow-sm "
                "dark:border-[#303030] dark:bg-[#141414]"
            ),
        ),
        id={"type": "usage-demo-panel", "index": "button-api"},
        className="xl:col-span-2",
        hidden=True,
        **{"data-usage-demo-id": "button-api"},
    )


app.layout = ant.StyleProvider(
    ant.ConfigProvider(
        ant.Layout(
            [
                dcc.Location(id="usage-location", refresh="callback-nav"),
                dcc.Store(
                    id="usage-preferences",
                    data={"collapsed": False, "theme": "light"},
                    storage_type="local",
                ),
                dcc.Store(id="usage-header-search-index", data=header_search_index()),
                ant.Sider(
                    html.Div(
                        [
                            html.Div(
                                [
                                    html.Div(
                                        html.Img(
                                            src=app.get_asset_url("dash-ant-design-logo.svg"),
                                            alt="Dash Ant Design",
                                            className="size-10",
                                        ),
                                        className=("flex size-10 shrink-0 items-center justify-center"),
                                    ),
                                    html.Div(
                                        [
                                            html.Span(
                                                "Dash",
                                                className="text-base font-bold text-white",
                                            ),
                                            html.Span(
                                                "Ant Design",
                                                className="text-sm font-medium text-blue-300",
                                            ),
                                        ],
                                        className=(
                                            "flex items-baseline gap-1.5 whitespace-nowrap "
                                            "[.ant-layout-sider-collapsed_&]:hidden"
                                        ),
                                    ),
                                ],
                                className="flex h-20 items-center gap-3 px-5",
                            ),
                            ant.Menu(
                                id="usage-sidebar-menu",
                                items=sidebar_items,
                                mode="inline",
                                theme="dark",
                                defaultSelectedKeys=["overview"],
                                defaultOpenKeys=[],
                                inlineIndent=18,
                                className=(
                                    "min-h-0 flex-1 overflow-x-hidden overflow-y-auto border-0 "
                                    "bg-transparent px-2 pb-[65px] "
                                    "[.ant-layout-sider-collapsed_&]:overflow-hidden"
                                ),
                            ),
                            html.Div(
                                ant.Tooltip(
                                    ant.Button(
                                        id="usage-sider-trigger",
                                        type="text",
                                        block=True,
                                        icon=ant.Icon(icon="MenuFoldOutlined"),
                                        className=("h-12 justify-center px-5 text-slate-400 hover:text-white"),
                                    ),
                                    title="展开/收起菜单",
                                    placement="right",
                                ),
                                className=(
                                    "absolute bottom-0 left-0 z-10 h-[65px] w-full border-0 "
                                    "border-t border-solid border-white/10 bg-[#111d35] px-3 py-2"
                                ),
                            ),
                        ],
                        className="relative flex h-screen min-h-0 flex-col overflow-hidden",
                    ),
                    id="usage-sider",
                    width=240,
                    breakpoint="lg",
                    collapsed=False,
                    collapsedWidth=80,
                    collapsible=True,
                    trigger=None,
                    className="sticky top-0 hidden h-screen overflow-hidden lg:block",
                    style={"background": "#111d35"},
                ),
                ant.Layout(
                    [
                        ant.Header(
                            [
                                html.Div(
                                    [
                                        ant.Breadcrumb(
                                            items=breadcrumb_items(),
                                            id="page-header",
                                            className="min-w-0",
                                        ),
                                    ],
                                    className="flex min-w-0 items-center",
                                ),
                                ant.Space(
                                    [
                                        ant.InputSearch(
                                            id="usage-header-search",
                                            placeholder="搜索组件、示例、回调",
                                            allowClear=True,
                                            debounce=200,
                                            searchIcon=ant.Icon(icon="SearchOutlined"),
                                            className="hidden w-72 md:inline-flex",
                                        ),
                                        ant.Tooltip(
                                            ant.Button(
                                                id="usage-help-button",
                                                icon=ant.Icon(icon="QuestionCircleOutlined"),
                                                shape="circle",
                                                type="text",
                                                **{"aria-label": "打开帮助"},
                                            ),
                                            title="帮助与快捷操作",
                                        ),
                                        ant.Popover(
                                            ant.Badge(
                                                ant.Button(
                                                    icon=ant.Icon(icon="BellOutlined"),
                                                    shape="circle",
                                                    type="text",
                                                    **{"aria-label": "查看通知"},
                                                ),
                                                id="usage-notification-badge",
                                                count=2,
                                                size="small",
                                            ),
                                            content=html.Div(
                                                [
                                                    ant.Flex(
                                                        [
                                                            ant.Text("通知", strong=True),
                                                            ant.Button(
                                                                "全部标记为已读",
                                                                id="usage-notification-read-all",
                                                                type="link",
                                                                size="small",
                                                                className="h-auto p-0",
                                                            ),
                                                        ],
                                                        align="center",
                                                        justify="space-between",
                                                    ),
                                                    notification_items(),
                                                ],
                                                className="w-80",
                                            ),
                                            trigger=["click"],
                                            placement="bottomRight",
                                            arrow={"pointAtCenter": True},
                                        ),
                                        ant.Dropdown(
                                            ant.Button(
                                                ant.Space(
                                                    [
                                                        ant.Avatar(
                                                            "A",
                                                            size="small",
                                                            className="bg-blue-600",
                                                        ),
                                                        html.Div(
                                                            [
                                                                html.Div(
                                                                    "系统管理员",
                                                                    className=(
                                                                        "text-sm font-medium text-slate-800 "
                                                                        "dark:text-slate-200"
                                                                    ),
                                                                ),
                                                            ],
                                                            className="hidden text-left sm:block",
                                                        ),
                                                        ant.Icon(
                                                            icon="MoreOutlined",
                                                            className=(
                                                                "hidden text-xs text-slate-400 sm:inline-flex "
                                                                "dark:text-slate-500"
                                                            ),
                                                        ),
                                                    ],
                                                    align="center",
                                                    size=4,
                                                ),
                                                type="text",
                                                className="h-auto py-1 ps-2 pe-0",
                                            ),
                                            menu={
                                                "items": [
                                                    {
                                                        "key": "profile",
                                                        "label": "个人中心",
                                                        "icon": ant.Icon(icon="UserOutlined"),
                                                    },
                                                    {
                                                        "key": "account-settings",
                                                        "label": "账户设置",
                                                        "icon": ant.Icon(icon="SettingOutlined"),
                                                    },
                                                    {"type": "divider"},
                                                    {
                                                        "key": "theme-light",
                                                        "label": "亮色主题",
                                                        "icon": ant.Icon(icon="SunOutlined"),
                                                    },
                                                    {
                                                        "key": "theme-dark",
                                                        "label": "暗色主题",
                                                        "icon": ant.Icon(icon="MoonOutlined"),
                                                    },
                                                    {"type": "divider"},
                                                    {
                                                        "key": "logout",
                                                        "label": "退出登录",
                                                        "icon": ant.Icon(icon="LogoutOutlined"),
                                                        "danger": True,
                                                    },
                                                ]
                                            },
                                            trigger=["click"],
                                            placement="bottomRight",
                                            id="usage-user-menu",
                                        ),
                                    ],
                                    align="center",
                                    size="small",
                                ),
                            ],
                            id="usage-header",
                            className=(
                                "z-20 flex h-20 shrink-0 items-center justify-between border-0 "
                                "border-b border-solid border-slate-200 bg-white/80 py-0 ps-5 pe-3 shadow-sm "
                                "backdrop-blur-xl md:ps-8 md:pe-4 dark:border-[#303030] dark:bg-[#141414]/80"
                            ),
                            style={
                                "zIndex": 1100,
                                "backdropFilter": "blur(16px) saturate(180%)",
                                "WebkitBackdropFilter": "blur(16px) saturate(180%)",
                            },
                        ),
                        ant.Content(
                            [
                                html.Div(
                                    id="usage-overview-page",
                                    className="min-h-full",
                                ),
                                html.Div(
                                    [
                                        button_demo_grid(),
                                        button_api_section(),
                                        demo_panel(
                                            "float-button",
                                            "FloatButton 悬浮按钮",
                                            "点击触发展开，状态通过 Dash 回调同步。",
                                            html.Div(
                                                [
                                                    ant.FloatButtonGroup(
                                                        [
                                                            ant.FloatButton(icon=ant.Icon(icon="QuestionOutlined")),
                                                            ant.FloatButton(icon=ant.Icon(icon="SettingOutlined")),
                                                            ant.FloatButton(icon=ant.Icon(icon="MailOutlined")),
                                                        ],
                                                        id="float-button-group-basic-event",
                                                        trigger="click",
                                                        open=False,
                                                        type="primary",
                                                        className="absolute bottom-6 end-6",
                                                    ),
                                                    ant.Text(
                                                        id="float-button-group-basic-event-output",
                                                        type="secondary",
                                                    ),
                                                ],
                                                className=(
                                                    "relative h-64 overflow-hidden rounded-lg border border-solid "
                                                    "border-slate-200 bg-slate-50 p-4 "
                                                    "dark:border-[#303030] dark:bg-[#1f1f1f]"
                                                ),
                                            ),
                                        ),
                                        demo_panel(
                                            "loading",
                                            "Button 自动加载状态",
                                            "回调运行期间自动切换 loading 和按钮文案。",
                                            ant.Space(
                                                ant.Button("按钮示例", id="button-auto-spin-demo"),
                                                align="center",
                                            ),
                                        ),
                                        demo_panel(
                                            "modal",
                                            "Modal 模态框",
                                            "使用浏览器端回调控制模态框打开与关闭。",
                                            html.Div(
                                                [
                                                    ant.Button(
                                                        "打开模态框",
                                                        id="usage-open-modal",
                                                        type="primary",
                                                    ),
                                                    ant.Modal(
                                                        ant.Paragraph(
                                                            "这是由 Button 触发并通过 Dash 回调控制的模态框。"
                                                        ),
                                                        id="usage-button-modal",
                                                        title="基础模态框",
                                                        open=False,
                                                        okText="确认",
                                                        cancelText="取消",
                                                    ),
                                                ]
                                            ),
                                        ),
                                        demo_panel(
                                            "browser-action",
                                            "Button onClick 高级用法",
                                            "在浏览器端直接生成并下载文本文件。",
                                            ant.Button(
                                                "下载浏览器端生成的文本",
                                                type="dashed",
                                                icon=ant.Icon(icon="DownloadOutlined"),
                                                onClick={
                                                    "function": "button.downloadText",
                                                    "options": {
                                                        "filename": "dash-ant-design-example.txt",
                                                        "content": ("This file was generated directly in the browser."),
                                                    },
                                                },
                                            ),
                                        ),
                                        demo_panel(
                                            "date-picker",
                                            "DatePicker 日期选择",
                                            "同一组件通过 picker 切换日期、月、周、年和季度模式。",
                                            ant.Flex(
                                                [
                                                    ant.DatePicker(picker="date", placeholder="选择日期"),
                                                    ant.DatePicker(picker="month", placeholder="选择月份"),
                                                    ant.DatePicker(picker="week", placeholder="选择周"),
                                                    ant.DatePicker(picker="year", placeholder="选择年份"),
                                                    ant.DatePicker(picker="quarter", placeholder="选择季度"),
                                                ],
                                                wrap=True,
                                                gap="small",
                                            ),
                                            wide=True,
                                        ),
                                        demo_panel(
                                            "date-format",
                                            "日期格式",
                                            "支持字符串、格式列表和 Functions as Props。",
                                            ant.Space(
                                                [
                                                    ant.DatePicker(value="2015/01/01", format="YYYY/MM/DD"),
                                                    ant.DatePicker(
                                                        value="01/01/2015",
                                                        format=[
                                                            "DD/MM/YYYY",
                                                            "DD/MM/YY",
                                                            "DD-MM-YYYY",
                                                            "DD-MM-YY",
                                                        ],
                                                    ),
                                                    ant.DatePicker(
                                                        value="2015/01",
                                                        format="YYYY/MM",
                                                        picker="month",
                                                    ),
                                                    ant.DatePicker(
                                                        value="2026-07-20",
                                                        format={"function": ("datePicker.customWeekStartEndFormat")},
                                                        picker="week",
                                                    ),
                                                    ant.DateRangePicker(
                                                        value=["2015/01/01", "2015/01/01"],
                                                        format="YYYY/MM/DD",
                                                    ),
                                                    ant.DatePicker(
                                                        value="2015-01-01",
                                                        format={"function": "datePicker.customFormat"},
                                                    ),
                                                ],
                                                vertical=True,
                                                size=12,
                                                className="w-full",
                                            ),
                                        ),
                                        demo_panel(
                                            "date-footer",
                                            "额外页脚",
                                            "通过函数引用渲染日期面板扩展内容。",
                                            ant.Space(
                                                [
                                                    ant.DatePicker(
                                                        renderExtraFooter={"function": "datePicker.renderExtraFooter"}
                                                    ),
                                                    ant.DatePicker(
                                                        renderExtraFooter={"function": "datePicker.renderExtraFooter"},
                                                        showTime=True,
                                                    ),
                                                    ant.DateRangePicker(
                                                        renderExtraFooter={"function": "datePicker.renderExtraFooter"}
                                                    ),
                                                    ant.DateRangePicker(
                                                        renderExtraFooter={"function": "datePicker.renderExtraFooter"},
                                                        showTime=True,
                                                    ),
                                                    ant.DatePicker(
                                                        renderExtraFooter={"function": "datePicker.renderExtraFooter"},
                                                        picker="month",
                                                    ),
                                                ],
                                                vertical=True,
                                                size=12,
                                                className="w-full",
                                            ),
                                        ),
                                        demo_panel(
                                            "date-locale",
                                            "全局语言",
                                            "默认简体中文，局部 ConfigProvider 可覆盖语言。",
                                            ant.Space(
                                                [
                                                    ant.DateRangePicker(
                                                        picker="week",
                                                        value=["2026-30周", "2026-31周"],
                                                    ),
                                                    ant.ConfigProvider(
                                                        ant.DateRangePicker(
                                                            picker="week",
                                                            value=["2026-30th", "2026-31st"],
                                                        ),
                                                        locale="en-us",
                                                    ),
                                                ],
                                                vertical=True,
                                                size=12,
                                                className="w-full",
                                            ),
                                        ),
                                        demo_panel(
                                            "date-range",
                                            "DatePicker.RangePicker 日期范围",
                                            "RangePicker 同样通过 picker 指定选择器类型。",
                                            ant.Flex(
                                                [
                                                    ant.DateRangePicker(picker="date"),
                                                    ant.DateRangePicker(picker="month"),
                                                    ant.DateRangePicker(picker="week"),
                                                    ant.DateRangePicker(picker="year"),
                                                    ant.DateRangePicker(picker="quarter"),
                                                ],
                                                vertical=True,
                                                gap="small",
                                            ),
                                            wide=True,
                                        ),
                                    ],
                                    id="usage-demo-grid",
                                    className="grid grid-cols-1 gap-5 xl:grid-cols-2",
                                ),
                            ],
                            id="usage-content",
                            className=("min-h-0 flex-1 overflow-y-auto bg-slate-50 p-5 md:p-8 dark:bg-[#0f0f0f]"),
                        ),
                    ],
                    className="h-screen min-w-0 overflow-hidden bg-slate-50 dark:bg-[#0f0f0f]",
                ),
                ant.Modal(
                    ant.Space(
                        [
                            ant.Title("Python", level=5, className="m-0"),
                            ant.Prism(
                                id="usage-demo-code-prism",
                                code=DEMO_CODES["button"],
                                language="python",
                                theme="light",
                                copyable=True,
                                showLineNumbers=True,
                                wrapLongLines=True,
                            ),
                            html.Div(
                                [
                                    ant.Title("JavaScript", level=5, className="m-0"),
                                    ant.Prism(
                                        id="usage-demo-js-prism",
                                        code=DEMO_JS_CODES["button"],
                                        language="javascript",
                                        theme="light",
                                        copyable=True,
                                        showLineNumbers=True,
                                        wrapLongLines=True,
                                    ),
                                ],
                                id="usage-demo-js-section",
                                className="flex flex-col gap-3",
                            ),
                        ],
                        vertical=True,
                        size="middle",
                        className="w-full",
                    ),
                    id="usage-demo-code-modal",
                    title="示例代码",
                    open=False,
                    width=920,
                    centered=False,
                    destroyOnHidden=False,
                    footer=[],
                    styles={"body": {"maxHeight": "72vh", "overflowY": "auto"}},
                ),
                ant.Modal(
                    ant.Space(
                        [
                            ant.Paragraph(
                                "在顶部搜索框输入组件英文名、中文名或分组名称，按 Enter 或点击搜索图标即可跳转。"
                            ),
                            ant.Divider("快捷操作", titlePlacement="left"),
                            ant.Flex(
                                [
                                    ant.Tag("Enter", color="blue"),
                                    ant.Text("执行搜索并打开匹配度最高的示例"),
                                ],
                                align="center",
                                gap="small",
                            ),
                            ant.Flex(
                                [
                                    ant.Tag("侧边菜单", color="geekblue"),
                                    ant.Text("切换组件时同步更新 URL 与面包屑"),
                                ],
                                align="center",
                                gap="small",
                            ),
                            ant.Flex(
                                [
                                    ant.Tag("更多", color="purple"),
                                    ant.Text("查看示例源码或在独立窗口中打开"),
                                ],
                                align="center",
                                gap="small",
                            ),
                        ],
                        vertical=True,
                        size="small",
                        className="w-full",
                    ),
                    id="usage-help-modal",
                    title=ant.Space(
                        [ant.Icon(icon="QuestionCircleOutlined"), "帮助与快捷操作"],
                        size="small",
                    ),
                    open=False,
                    centered=True,
                    width=560,
                    okText="知道了",
                    cancelButtonProps={"style": {"display": "none"}},
                ),
                ant.Message(id="usage-header-message", duration=2, maxCount=2),
            ],
            hasSider=True,
            className="h-screen overflow-hidden bg-slate-50 dark:bg-[#0f0f0f]",
        ),
        id="usage-config-provider",
        theme={
            "token": {
                "colorPrimary": "#2563eb",
                "borderRadius": 8,
                "colorBgLayout": "#f8fafc",
            },
            "components": {
                "Menu": {
                    "darkItemBg": "#111d35",
                    "darkSubMenuItemBg": "#0d172b",
                    "darkItemSelectedBg": "#315bd8",
                    "darkItemHoverBg": "#1c2d4e",
                }
            },
        },
    ),
    layer=True,
)


clientside_callback(
    r"""
    function(_nClicks, activeKey, preferences) {
        const triggeredId = dash_clientside.callback_context.triggered_id;
        const current = {
            collapsed: Boolean(preferences && preferences.collapsed),
            theme: preferences && preferences.theme === "dark" ? "dark" : "light"
        };

        if (triggeredId === "usage-sider-trigger") {
            return {...current, collapsed: !current.collapsed};
        }
        if (triggeredId === "usage-user-menu" &&
            (activeKey === "theme-light" || activeKey === "theme-dark")) {
            return {...current, theme: activeKey === "theme-dark" ? "dark" : "light"};
        }
        return dash_clientside.no_update;
    }
    """,
    Output("usage-preferences", "data"),
    Input("usage-sider-trigger", "n_clicks"),
    Input("usage-user-menu", "activeKey"),
    State("usage-preferences", "data"),
    prevent_initial_call=True,
)


clientside_callback(
    r"""
    function(_nSearches, _nReadAll, searchValue, searchIndex, nMessages) {
        const triggeredId = dash_clientside.callback_context.triggered_id;
        const nextMessage = (nMessages || 0) + 1;

        if (triggeredId === "usage-notification-read-all") {
            return [
                dash_clientside.no_update,
                "通知已全部标记为已读",
                "success",
                nextMessage
            ];
        }

        const query = String(searchValue || "").trim().toLowerCase();
        if (!query) {
            return [dash_clientside.no_update, "请输入搜索关键词", "warning", nextMessage];
        }

        const normalizedQuery = query.replace(/[\s_-]+/g, "");
        const ranked = (searchIndex || [])
            .map((item) => {
                const key = String(item.key || "").toLowerCase();
                const label = String(item.label || "").toLowerCase();
                const keywords = String(item.keywords || "").toLowerCase();
                const normalizedKey = key.replace(/[\s_-]+/g, "");
                const normalizedLabel = label.replace(/[\s_-]+/g, "");
                let score = Number.POSITIVE_INFINITY;
                if (normalizedKey === normalizedQuery || normalizedLabel === normalizedQuery) score = 0;
                else if (
                    normalizedKey.startsWith(normalizedQuery) ||
                    normalizedLabel.startsWith(normalizedQuery)
                ) score = 1;
                else if (keywords.includes(query) || normalizedLabel.includes(normalizedQuery)) score = 2;
                return {item, score};
            })
            .filter((entry) => Number.isFinite(entry.score))
            .sort((left, right) => left.score - right.score);

        if (!ranked.length) {
            return [
                dash_clientside.no_update,
                `未找到与“${searchValue}”匹配的组件`,
                "warning",
                nextMessage
            ];
        }

        const target = ranked[0].item;
        return [target.href, `已跳转至 ${target.label}`, "success", nextMessage];
    }
    """,
    Output("usage-location", "href"),
    Output("usage-header-message", "content"),
    Output("usage-header-message", "type"),
    Output("usage-header-message", "n_messages"),
    Input("usage-header-search", "n_searches"),
    Input("usage-notification-read-all", "n_clicks"),
    State("usage-header-search", "searchValue"),
    State("usage-header-search-index", "data"),
    State("usage-header-message", "n_messages"),
    prevent_initial_call=True,
)


clientside_callback(
    r"""
    function(_nClicks, _nConfirms, _nCancels) {
        return dash_clientside.callback_context.triggered_id === "usage-help-button";
    }
    """,
    Output("usage-help-modal", "open"),
    Input("usage-help-button", "n_clicks"),
    Input("usage-help-modal", "n_confirms"),
    Input("usage-help-modal", "n_cancels"),
    prevent_initial_call=True,
)


@app.callback(
    Output("usage-notification-badge", "count"),
    Output("usage-notification-list", "children"),
    Output("usage-notification-read-all", "children"),
    Output("usage-notification-read-all", "disabled"),
    Input("usage-notification-read-all", "n_clicks"),
    prevent_initial_call=True,
)
def mark_all_notifications_read(_n_clicks):
    return (
        0,
        html.Div(
            [
                ant.Icon(icon="CheckCircleOutlined", className="text-2xl text-emerald-500"),
                ant.Text("暂无未读通知", type="secondary"),
            ],
            className="flex h-32 flex-col items-center justify-center gap-3",
        ),
        "已全部阅读",
        True,
    )


clientside_callback(
    """
    function(preferences) {
        const collapsed = Boolean(preferences && preferences.collapsed);
        const isDark = Boolean(preferences && preferences.theme === "dark");
        document.documentElement.classList.toggle("dark", isDark);
        document.documentElement.style.colorScheme = isDark ? "dark" : "light";

        return [
            collapsed,
            {
                namespace: "dash_antd_components",
                type: "Icon",
                props: {
                    icon: collapsed ? "MenuUnfoldOutlined" : "MenuFoldOutlined"
                }
            },
            {
                algorithm: isDark ? "dark" : "default",
                token: {
                    colorPrimary: "#2563eb",
                    borderRadius: 8,
                    colorBgLayout: isDark ? "#0f0f0f" : "#f8fafc"
                },
                components: {
                    Menu: {
                        darkItemBg: "#111d35",
                        darkSubMenuItemBg: "#0d172b",
                        darkItemSelectedBg: "#315bd8",
                        darkItemHoverBg: "#1c2d4e"
                    }
                }
            },
            isDark ? "dark" : "light",
            isDark ? "dark" : "light"
        ];
    }
    """,
    Output("usage-sider", "collapsed"),
    Output("usage-sider-trigger", "icon"),
    Output("usage-config-provider", "theme"),
    Output("usage-demo-code-prism", "theme"),
    Output("usage-demo-js-prism", "theme"),
    Input("usage-preferences", "data"),
)


clientside_callback(
    """
    function(_openClicks, _confirms, _cancels) {
        return dash_clientside.callback_context.triggered_id === "usage-open-modal";
    }
    """,
    Output("usage-button-modal", "open"),
    Input("usage-open-modal", "n_clicks"),
    Input("usage-button-modal", "n_confirms"),
    Input("usage-button-modal", "n_cancels"),
    prevent_initial_call=True,
)


clientside_callback(
    "function(value, ids) { return (ids || []).map(() => value); }",
    Output({"type": "button-icon-placement-demo", "index": ALL}, "iconPlacement"),
    Input("button-icon-placement-control", "value"),
    State({"type": "button-icon-placement-demo", "index": ALL}, "id"),
)


clientside_callback(
    "function(value, ids) { return (ids || []).map(() => value); }",
    Output({"type": "button-size-demo", "index": ALL}, "size"),
    Input("button-size-control", "value"),
    State({"type": "button-size-demo", "index": ALL}, "id"),
)


@app.callback(
    Output("float-button-group-basic-event-output", "children"),
    Input("usage-location", "pathname"),
    Input("float-button-group-basic-event", "open"),
)
def float_button_group_basic_event(pathname, is_open):
    return f"open: {bool(is_open)}"


@app.callback(
    Output("page-header", "items"),
    Input("usage-sidebar-menu", "activeKey"),
)
def update_page_breadcrumb(active_key):
    return breadcrumb_items(active_key)


clientside_callback(
    r"""
    function(pathname, hash, panelIds) {
        const path = (pathname || "/").replace(/\/+$/, "");
        const standaloneMatch = path.match(/\/examples\/([a-z0-9-]+)$/i);
        const isComponents = /\/components$/i.test(path);
        const keys = (panelIds || []).map((item) => item.index);

        requestAnimationFrame(() => requestAnimationFrame(() => {
            document.getElementById("usage-route-bootstrap")?.remove();
            if (isComponents && hash) {
                document.getElementById(hash.replace(/^#/, ""))?.scrollIntoView({
                    block: "start",
                    behavior: "instant"
                });
            }
        }));

        if (isComponents) {
            return [
                false,
                false,
                true,
                "grid grid-cols-1 gap-5 xl:grid-cols-2",
                "grid grid-cols-1 gap-5 xl:col-span-2 xl:grid-cols-2",
                keys.map(() => false)
            ];
        }

        if (standaloneMatch) {
            const selected = standaloneMatch[1];
            return [
                true,
                true,
                true,
                "mx-auto w-full max-w-5xl",
                "block w-full",
                keys.map((key) => key !== selected)
            ];
        }

        return [
            false,
            false,
            false,
            "grid grid-cols-1 gap-5 xl:grid-cols-2",
            "grid grid-cols-1 gap-5 xl:col-span-2 xl:grid-cols-2",
            keys.map(() => true)
        ];
    }
    """,
    Output("usage-sider", "hidden"),
    Output("usage-header", "hidden"),
    Output("usage-overview-page", "hidden"),
    Output("usage-demo-grid", "className"),
    Output("usage-button-demo-grid", "className"),
    Output({"type": "usage-demo-panel", "index": ALL}, "hidden"),
    Input("usage-location", "pathname"),
    Input("usage-location", "hash"),
    State({"type": "usage-demo-panel", "index": ALL}, "id"),
)


clientside_callback(
    r"""
    function(pathname, hash, searchIndex) {
        const path = (pathname || "/").replace(/\/+$/, "");
        const standaloneMatch = path.match(/\/examples\/([a-z0-9-]+)$/i);
        const hashKey = (hash || "").replace(/^#/, "");
        const validKeys = new Set((searchIndex || []).map((item) => item.key));

        if (standaloneMatch && validKeys.has(standaloneMatch[1])) {
            return [standaloneMatch[1], [standaloneMatch[1]]];
        }
        if (/\/components$/i.test(path) && validKeys.has(hashKey)) {
            return [hashKey, [hashKey]];
        }
        if (/\/settings$/i.test(path) && validKeys.has("settings")) {
            return ["settings", ["settings"]];
        }
        return ["overview", ["overview"]];
    }
    """,
    Output("usage-sidebar-menu", "activeKey"),
    Output("usage-sidebar-menu", "selectedKeys"),
    Input("usage-location", "pathname"),
    Input("usage-location", "hash"),
    State("usage-header-search-index", "data"),
)


@app.callback(
    Output("usage-demo-code-modal", "open"),
    Output("usage-demo-code-modal", "title"),
    Output("usage-demo-code-prism", "code"),
    Output("usage-demo-js-prism", "code"),
    Output("usage-demo-js-section", "hidden"),
    Input({"type": "usage-demo-more", "index": ALL}, "n_clicks"),
    Input("usage-demo-code-modal", "n_confirms"),
    Input("usage-demo-code-modal", "n_cancels"),
    State({"type": "usage-demo-more", "index": ALL}, "activeKey"),
    prevent_initial_call=True,
)
def show_demo_code(_n_clicks, _n_confirms, _n_cancels, _active_keys):
    triggered_id = ctx.triggered_id
    if triggered_id == "usage-demo-code-modal":
        return False, no_update, no_update, no_update, no_update
    if not isinstance(triggered_id, dict):
        return no_update, no_update, no_update, no_update, no_update

    panel_id = triggered_id.get("index")
    selected_key = next(
        (item["value"] for item in ctx.states_list[0] if item["id"].get("index") == panel_id),
        None,
    )
    if selected_key != "code" or panel_id not in DEMO_CODES:
        return no_update, no_update, no_update, no_update, no_update

    title = BREADCRUMB_ROUTES[panel_id][2]
    js_code = DEMO_JS_CODES.get(panel_id, "")
    return True, f"{title} 示例代码", DEMO_CODES[panel_id], js_code, not bool(js_code)


@app.callback(
    Input("button-auto-spin-demo", "n_clicks"),
    running=[
        (Output("button-auto-spin-demo", "loading"), True, False),
        (Output("button-auto-spin-demo", "children"), "计算中", "按钮示例"),
    ],
    prevent_initial_call=True,
)
def button_auto_spin_demo(n_clicks):
    time.sleep(1)


if __name__ == "__main__":
    app.run(debug=True, dev_tools_ui=False)
