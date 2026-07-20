import time
import textwrap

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
            }
            :root.dark {
                --usage-scrollbar-thumb: #424242;
                --usage-scrollbar-thumb-hover: #595959;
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
        </style>
    </head>
    <body>
        {%app_entry%}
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
        ant.Space(
            [
                ant.Button(
                    "Ant Design",
                    icon=ant.Icon(icon="SmileOutlined"),
                    classNames={
                        "root": (
                            "rounded-tr-xl rounded-bl-xl border-sky-500 bg-sky-50 "
                            "text-sky-700 hover:border-pink-500 hover:bg-pink-50 "
                            "hover:text-pink-700"
                        ),
                        "icon": "rotate-30",
                    },
                ),
                ant.ConfigProvider(
                    ant.Space(
                        [
                            ant.Button("Primary", type="primary"),
                            ant.Button("Default"),
                            ant.Button("Dashed", type="dashed"),
                            ant.Button("Danger", danger=True),
                        ],
                        wrap=True,
                    )
                ),
                ant.Flex(
                    [
                        ant.ConfigProvider(
                            ant.Button("Disabled wave", type="primary"),
                            wave={"disabled": True},
                        ),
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
                    gap="small",
                    wrap=True,
                ),
            ],
            vertical=True,
            size="large",
            className="w-full",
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
    "button": example_code(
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
        "label": "首页概览",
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
        "href": app.get_relative_path("/"),
    },
]


BREADCRUMB_ROUTES = {
    "overview": (None, None, "概览", "DashboardOutlined"),
    "button": ("通用组件", "ProfileOutlined", "Button 按钮", "ControlOutlined"),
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
                                        ant.Input(
                                            placeholder="搜索组件、示例、回调",
                                            prefix=ant.Icon(icon="SearchOutlined"),
                                            allowClear=True,
                                            className="hidden w-72 md:inline-flex",
                                        ),
                                        ant.Button(
                                            icon=ant.Icon(icon="QuestionCircleOutlined"),
                                            shape="circle",
                                            type="text",
                                        ),
                                        ant.Badge(
                                            ant.Button(
                                                icon=ant.Icon(icon="BellOutlined"),
                                                shape="circle",
                                                type="text",
                                            ),
                                            dot=True,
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
                                                                html.Div(
                                                                    "组件维护者",
                                                                    className=(
                                                                        "text-xs text-slate-400 dark:text-slate-500"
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
                                        demo_panel(
                                            "button",
                                            "Button 按钮",
                                            "自定义语义类、组件 Token 与交互波纹效果。",
                                            ant.Space(
                                                [
                                                    ant.Button(
                                                        "Ant Design",
                                                        icon=ant.Icon(icon="SmileOutlined"),
                                                        classNames={
                                                            "root": (
                                                                "rounded-tr-xl rounded-bl-xl border-sky-500 bg-sky-50 "
                                                                "text-sky-700 hover:border-pink-500 hover:bg-pink-50 "
                                                                "hover:text-pink-700"
                                                            ),
                                                            "icon": "rotate-30",
                                                        },
                                                    ),
                                                    ant.ConfigProvider(
                                                        ant.Space(
                                                            [
                                                                ant.Button("Primary", type="primary"),
                                                                ant.Button("Default"),
                                                                ant.Button("Dashed", type="dashed"),
                                                                ant.Button("Danger", danger=True),
                                                            ],
                                                            wrap=True,
                                                        )
                                                    ),
                                                    ant.Flex(
                                                        [
                                                            ant.ConfigProvider(
                                                                ant.Button("Disabled wave", type="primary"),
                                                                wave={"disabled": True},
                                                            ),
                                                            ant.ConfigProvider(
                                                                ant.Button("Inset", type="primary"),
                                                                wave={
                                                                    "showEffect": {"function": "wave.showInsetEffect"}
                                                                },
                                                            ),
                                                            ant.ConfigProvider(
                                                                ant.Button("Shake", type="primary"),
                                                                wave={
                                                                    "showEffect": {"function": "wave.showShakeEffect"}
                                                                },
                                                            ),
                                                            ant.HappyProvider(ant.Button("Happy Work", type="primary")),
                                                        ],
                                                        gap="small",
                                                        wrap=True,
                                                    ),
                                                ],
                                                vertical=True,
                                                size="large",
                                                className="w-full",
                                            ),
                                            wide=True,
                                        ),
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
                keys.map((key) => key !== selected)
            ];
        }

        return [
            false,
            false,
            false,
            "grid grid-cols-1 gap-5 xl:grid-cols-2",
            keys.map(() => true)
        ];
    }
    """,
    Output("usage-sider", "hidden"),
    Output("usage-header", "hidden"),
    Output("usage-overview-page", "hidden"),
    Output("usage-demo-grid", "className"),
    Output({"type": "usage-demo-panel", "index": ALL}, "hidden"),
    Input("usage-location", "pathname"),
    Input("usage-location", "hash"),
    State({"type": "usage-demo-panel", "index": ALL}, "id"),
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
    app.run(debug=True)
