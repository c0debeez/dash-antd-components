from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

LOCALE_CALLBACK = """
@app.callback(
    Output("config-provider-locale", "locale"),
    Input("config-provider-locale-control", "value"),
)
def change_locale(locale):
    return locale
"""

DIRECTION_CALLBACK = """
@app.callback(
    Output("config-provider-direction", "direction"),
    Input("config-provider-direction-control", "value"),
)
def change_direction(direction):
    return direction
"""

SIZE_CALLBACK = """
@app.callback(
    Output("config-provider-size", "componentSize"),
    Output("config-provider-size", "componentDisabled"),
    Input("config-provider-size-control", "value"),
    Input("config-provider-disabled-control", "value"),
)
def change_component_config(size, disabled):
    return size, disabled
"""

THEME_CALLBACK = """
@app.callback(
    Output("config-provider-theme", "theme"),
    Input("config-provider-primary-color", "value"),
    Input("config-provider-border-radius", "value"),
    Input("config-provider-button-algorithm", "value"),
)
def change_theme(color_primary, border_radius, button_algorithm):
    return {
        "token": {
            "colorPrimary": color_primary or "#1677ff",
            "borderRadius": border_radius if border_radius is not None else 6,
        },
        "components": {
            "Button": {
                "colorPrimary": "#00b96b",
                "algorithm": bool(button_algorithm),
            }
        },
    }
"""

CONFIG_WAVE_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.wave = dacfuncs.wave || {};

dacfuncs.wave.showInsetEffect = function (node, info) {
  if (!info || info.component !== "Button" || !info.event) return;

  var holder = document.createElement("div");
  var borderWidth = Number.parseInt(getComputedStyle(node).borderWidth, 10) || 0;
  Object.assign(holder.style, {
    position: "absolute",
    inset: "-" + borderWidth + "px",
    borderRadius: "inherit",
    pointerEvents: "none",
    overflow: "hidden"
  });
  node.appendChild(holder);

  var rect = holder.getBoundingClientRect();
  var dot = document.createElement("div");
  Object.assign(dot.style, {
    position: "absolute",
    left: info.event.clientX - rect.left + "px",
    top: info.event.clientY - rect.top + "px",
    width: "0",
    height: "0",
    borderRadius: "50%",
    background: "rgba(255, 255, 255, 0.65)",
    transform: "translate3d(-50%, -50%, 0)",
    transition: "all 1s ease-out"
  });
  holder.appendChild(dot);

  requestAnimationFrame(function () {
    dot.ontransitionend = function () { holder.remove(); };
    Object.assign(dot.style, { width: "200px", height: "200px", opacity: "0" });
  });
};

dacfuncs.wave.showShakeEffect = function (node, info) {
  if (!info || info.component !== "Button") return;

  var sequence = [0, -15, 15, -5, 5, 0];
  node.animate(
    sequence.map(function (angle) { return { transform: "rotate(" + angle + "deg)" }; }),
    { duration: 500 }
  );
};"""

TOKEN_OPTIONS = [
    "colorPrimary",
    "colorBgContainer",
    "colorText",
    "colorBorder",
    "borderRadius",
]


def locale():
    return html.Div(
        [
            dac.RadioGroup(
                id="config-provider-locale-control",
                options=[
                    {"label": "中文", "value": "zh-cn"},
                    {"label": "English", "value": "en-us"},
                ],
                value="zh-cn",
                optionType="button",
                buttonStyle="solid",
            ),
            dac.ConfigProvider(
                dac.Flex(
                    [
                        dac.Pagination(defaultCurrent=1, total=50, showSizeChanger=True),
                        dac.DatePicker(),
                        dac.TimePicker(),
                        dac.Popconfirm(dac.Button("点击确认"), title="确定执行此操作吗？"),
                    ],
                    gap="middle",
                    wrap=True,
                    align="center",
                ),
                id="config-provider-locale",
                locale="zh-cn",
            ),
        ],
        className="flex flex-col gap-4",
    )


def direction():
    return html.Div(
        [
            dac.RadioGroup(
                id="config-provider-direction-control",
                options=[
                    {"label": "从左到右", "value": "ltr"},
                    {"label": "从右到左", "value": "rtl"},
                ],
                value="ltr",
                optionType="button",
                buttonStyle="solid",
            ),
            dac.ConfigProvider(
                dac.Flex(
                    [
                        dac.Button("后退", icon=dac.Icon(icon="LeftOutlined")),
                        dac.Button("前进", icon=dac.Icon(icon="RightOutlined"), iconPlacement="end"),
                        dac.Input(placeholder="请输入内容", className="max-w-56"),
                        dac.Pagination(current=2, total=50),
                    ],
                    gap="middle",
                    wrap=True,
                    align="center",
                ),
                id="config-provider-direction",
                direction="ltr",
            ),
        ],
        className="flex flex-col gap-4",
    )


def component_size():
    return html.Div(
        [
            dac.Flex(
                [
                    dac.RadioGroup(
                        id="config-provider-size-control",
                        options=[
                            {"label": "小", "value": "small"},
                            {"label": "中", "value": "medium"},
                            {"label": "大", "value": "large"},
                        ],
                        value="medium",
                        optionType="button",
                    ),
                    dac.Switch(
                        id="config-provider-disabled-control",
                        value=False,
                        checkedChildren="禁用",
                        unCheckedChildren="启用",
                    ),
                ],
                gap="middle",
                wrap=True,
            ),
            dac.ConfigProvider(
                dac.Flex(
                    [
                        dac.Input(placeholder="请输入内容", className="max-w-56"),
                        dac.Select(
                            placeholder="请选择",
                            options=[{"label": "选项", "value": "option"}],
                            className="min-w-40",
                        ),
                        dac.DatePicker(),
                        dac.Button("提交", type="primary"),
                    ],
                    gap="middle",
                    wrap=True,
                ),
                id="config-provider-size",
                componentSize="medium",
                componentDisabled=False,
            ),
        ],
        className="flex flex-col gap-4",
    )


def theme():
    return html.Div(
        [
            dac.ConfigProvider(
                dac.Flex(
                    [
                        dac.Input(placeholder="请输入内容", className="max-w-56"),
                        dac.Button("按钮", type="primary"),
                    ],
                    gap="middle",
                    wrap=True,
                ),
                id="config-provider-theme",
                theme={
                    "token": {"colorPrimary": "#1677ff", "borderRadius": 6},
                    "components": {
                        "Button": {
                            "colorPrimary": "#00b96b",
                            "algorithm": False,
                        }
                    },
                },
            ),
            dac.Divider(),
            dac.Flex(
                [
                    dac.Text("主题色"),
                    dac.ColorPicker(id="config-provider-primary-color", value="#1677ff"),
                    dac.Text("圆角"),
                    dac.InputNumber(id="config-provider-border-radius", value=6, min=0, max=20),
                    dac.Text("Button 独立算法"),
                    dac.Switch(id="config-provider-button-algorithm", value=False),
                ],
                gap="middle",
                wrap=True,
                align="center",
            ),
        ],
        className="flex flex-col",
    )


def wave():
    return dac.Flex(
        [
            dac.ConfigProvider(dac.Button("禁用", type="primary"), wave={"disabled": True}),
            dac.ConfigProvider(dac.Button("默认", type="primary")),
            dac.ConfigProvider(
                dac.Button("内嵌", type="primary"),
                wave={"showEffect": {"function": "wave.showInsetEffect"}},
            ),
            dac.ConfigProvider(
                dac.Button("抖动", type="primary"),
                wave={"showEffect": {"function": "wave.showShakeEffect"}},
            ),
            dac.HappyProvider(dac.Button("快乐工作", type="primary")),
        ],
        gap="large",
        wrap=True,
    )


def theme_token():
    default_token_keys = ["colorPrimary", "colorBgContainer", "colorText", "borderRadius"]
    return html.Div(
        [
            dac.Select(
                id="config-provider-theme-token-keys",
                options=[{"label": key, "value": key} for key in TOKEN_OPTIONS],
                value=default_token_keys,
                mode="multiple",
                allowClear=True,
                style={"width": "100%"},
            ),
            dac.ThemeToken(
                id="config-provider-theme-token-state",
                tokenKeys=default_token_keys,
            ),
            html.Pre(
                "{}",
                id="config-provider-theme-token-output",
                className=("m-0 min-h-36 overflow-auto whitespace-pre-wrap rounded-md bg-slate-50 p-4 text-sm dark:bg-[#1f1f1f]"),
            ),
        ],
        className="flex flex-col gap-4",
    )


DEMOS = (
    DemoSpec(
        "config-provider-locale",
        "config-provider",
        "国际化",
        "通过 locale 为子组件统一设置语言包",
        locale,
        python_callback=LOCALE_CALLBACK,
    ),
    DemoSpec(
        "config-provider-direction",
        "config-provider",
        "方向",
        "统一设置子组件的布局方向",
        direction,
        python_callback=DIRECTION_CALLBACK,
    ),
    DemoSpec(
        "config-provider-size",
        "config-provider",
        "组件尺寸",
        "统一设置子组件尺寸和禁用状态",
        component_size,
        python_callback=SIZE_CALLBACK,
    ),
    DemoSpec(
        "config-provider-theme",
        "config-provider",
        "主题",
        "使用 Design Token、组件 Token 和组件算法定制主题",
        theme,
        python_callback=THEME_CALLBACK,
    ),
    DemoSpec(
        "config-provider-wave",
        "config-provider",
        "自定义波纹",
        "配置默认波纹、自定义浏览器端效果和 HappyProvider",
        wave,
        javascript=CONFIG_WAVE_JS,
    ),
    DemoSpec(
        "config-provider-theme-token",
        "config-provider",
        "读取主题 Token",
        "通过 tokenKeys 仅向 Dash 回传需要的 Design Token，并监听当前主题变化",
        theme_token,
        python_callback="""
@app.callback(
    Output("config-provider-theme-token-state", "tokenKeys"),
    Input("config-provider-theme-token-keys", "value"),
)
def select_theme_tokens(token_keys):
    return token_keys or []


@app.callback(
    Output("config-provider-theme-token-output", "children"),
    Input("config-provider-theme-token-state", "token"),
)
def show_theme_tokens(token):
    token = token or {}
    return "\\n".join(f"{key}: {token[key]}" for key in sorted(token)) or "{}"
""",
        source="dash",
    ),
)


def register_callbacks(app):
    app.callback(
        Output("config-provider-locale", "locale"),
        Input("config-provider-locale-control", "value"),
    )(lambda value: value)

    app.callback(
        Output("config-provider-direction", "direction"),
        Input("config-provider-direction-control", "value"),
    )(lambda value: value)

    @app.callback(
        Output("config-provider-size", "componentSize"),
        Output("config-provider-size", "componentDisabled"),
        Input("config-provider-size-control", "value"),
        Input("config-provider-disabled-control", "value"),
    )
    def change_component_config(size, disabled):
        return size, disabled

    @app.callback(
        Output("config-provider-theme", "theme"),
        Input("config-provider-primary-color", "value"),
        Input("config-provider-border-radius", "value"),
        Input("config-provider-button-algorithm", "value"),
    )
    def change_theme(color_primary, border_radius, button_algorithm):
        return {
            "token": {
                "colorPrimary": color_primary or "#1677ff",
                "borderRadius": border_radius if border_radius is not None else 6,
            },
            "components": {
                "Button": {
                    "colorPrimary": "#00b96b",
                    "algorithm": bool(button_algorithm),
                }
            },
        }

    @app.callback(
        Output("config-provider-theme-token-state", "tokenKeys"),
        Input("config-provider-theme-token-keys", "value"),
    )
    def select_theme_tokens(token_keys):
        return token_keys or []

    @app.callback(
        Output("config-provider-theme-token-output", "children"),
        Input("config-provider-theme-token-state", "token"),
    )
    def show_theme_tokens(token):
        token = token or {}
        return "\n".join(f"{key}: {token[key]}" for key in sorted(token)) or "{}"
