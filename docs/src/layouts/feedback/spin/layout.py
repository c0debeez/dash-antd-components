from __future__ import annotations

from typing import Any

from dash import dcc, html

import dash_antd_components as dac

from ...spec import DemoSpec


def alert():
    return dac.Alert(
        title="提示消息标题",
        description="关于此提示消息的进一步说明。",
        type="info",
    )


def basic():
    return dac.Spin()


def nested():
    return dac.Flex(
        [
            dac.Spin(alert(), id="spin-nested", spinning=False),
            dac.Flex(
                [dac.Text("加载状态："), dac.Switch(id="spin-nested-switch", checked=False)],
                align="center",
                gap="small",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def delay():
    return dac.Flex(
        [
            dac.Spin(alert(), id="spin-delay", spinning=False, delay=500),
            dac.Flex(
                [dac.Text("加载状态："), dac.Switch(id="spin-delay-switch", checked=False)],
                align="center",
                gap="small",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def progress():
    return dac.Flex(
        [
            dac.Switch(
                id="spin-progress-auto",
                checked=False,
                checkedChildren="自动",
                unCheckedChildren="自动",
            ),
            dac.Spin(id="spin-progress-small", percent=-50, size="small"),
            dac.Spin(id="spin-progress-medium", percent=-50),
            dac.Spin(id="spin-progress-large", percent=-50, size="large"),
            dcc.Interval(id="spin-progress-timer", interval=100),
        ],
        align="center",
        gap="medium",
        wrap=True,
    )


def fullscreen():
    return html.Div(
        [
            dac.Button("显示全屏加载", id="spin-fullscreen-show"),
            dac.Spin(id="spin-fullscreen", spinning=False, percent=0, fullscreen=True),
            dcc.Interval(id="spin-fullscreen-interval", interval=100, disabled=True),
            dcc.Store(id="spin-fullscreen-start", data=0),
        ]
    )


def sizes():
    return dac.Flex(
        [dac.Spin(size="small"), dac.Spin(), dac.Spin(size="large")],
        align="center",
        gap="medium",
    )


def description():
    content = html.Div(
        style={
            "height": 120,
            "padding": 50,
            "background": "var(--ant-color-fill-tertiary)",
            "borderRadius": "var(--ant-border-radius)",
        }
    )
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Spin(content, description="加载中", size="small"),
                    dac.Spin(content, description="加载中"),
                    dac.Spin(content, description="加载中", size="large"),
                ],
                gap="medium",
                wrap=True,
            ),
            dac.Spin(alert(), description="加载中..."),
        ],
        vertical=True,
        gap="medium",
    )


def custom_indicator():
    return dac.Flex(
        [
            dac.Spin(indicator=dac.Icon(icon="loading-outlined", spin=True), size="small"),
            dac.Spin(indicator=dac.Icon(icon="loading-outlined", spin=True)),
            dac.Spin(indicator=dac.Icon(icon="loading-outlined", spin=True), size="large"),
            dac.Spin(indicator=dac.Icon(icon="loading-outlined", spin=True, style={"fontSize": 48})),
        ],
        align="center",
        gap="medium",
        wrap=True,
    )


def semantic_style():
    shared: dict[str, Any] = {"spinning": True, "percent": 0, "classNames": {"root": "p-2"}}
    return dac.Flex(
        [
            dac.Spin(**shared, styles={"indicator": {"color": "var(--ant-color-primary)"}}),
            dac.Spin(
                **shared,
                size="small",
                styles={
                    "indicator": {"color": "var(--ant-color-success)"},
                    "description": {"color": "var(--ant-color-text-secondary)"},
                },
            ),
        ],
        align="center",
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Switch(
                        id="spin-state-spinning",
                        checked=True,
                        checkedChildren="加载中",
                        unCheckedChildren="已停止",
                    ),
                    dac.Slider(
                        id="spin-state-percent",
                        value=45,
                        style={"width": 220},
                    ),
                ],
                align="center",
                gap="medium",
                wrap=True,
            ),
            dac.Spin(alert(), id="spin-state", spinning=True, percent=45, description="45%"),
            dac.Flex(
                [
                    dac.Text("回调输出", type="secondary"),
                    dac.Highlight(
                        "spinning=True\npercent=45",
                        id="spin-state-output",
                        className="rounded bg-[var(--ant-color-fill-tertiary)] p-3",
                        language="json",
                    ),
                ],
                vertical=True,
                gap="small",
            ),
        ],
        vertical=True,
        gap="medium",
    )


NESTED_CALLBACK = """@app.callback(
    Output("spin-nested", "spinning"),
    Input("spin-nested-switch", "checked"),
)
def toggle_nested_spin(spinning):
    return spinning
"""

DELAY_CALLBACK = """@app.callback(
    Output("spin-delay", "spinning"),
    Input("spin-delay-switch", "checked"),
)
def toggle_delayed_spin(spinning):
    return spinning
"""

PROGRESS_JS = """
function (auto, ticks) {
    const switched = dash_clientside.callback_context.triggered_id === "spin-progress-auto";
    const percent = auto ? "auto" : (switched ? -50 : ((ticks || 0) % 41) * 5 - 50);
    return [percent, percent, percent, auto, switched ? 0 : dash_clientside.no_update];
}
"""

PROGRESS_CALLBACK = f"""app.clientside_callback(
    {PROGRESS_JS.strip()!r},
    Output("spin-progress-small", "percent"),
    Output("spin-progress-medium", "percent"),
    Output("spin-progress-large", "percent"),
    Output("spin-progress-timer", "disabled"),
    Output("spin-progress-timer", "n_intervals"),
    Input("spin-progress-auto", "checked"),
    Input("spin-progress-timer", "n_intervals"),
)
"""

FULLSCREEN_CALLBACK = """@app.callback(
    Output("spin-fullscreen", "spinning"),
    Output("spin-fullscreen", "percent"),
    Output("spin-fullscreen-interval", "disabled"),
    Output("spin-fullscreen-start", "data"),
    Input("spin-fullscreen-show", "n_clicks"),
    Input("spin-fullscreen-interval", "n_intervals"),
    State("spin-fullscreen-start", "data"),
    prevent_initial_call=True,
)
def control_fullscreen_spin(_, n_intervals, start):
    if ctx.triggered_id == "spin-fullscreen-show":
        return True, 0, False, n_intervals or 0
    percent = ((n_intervals or 0) - (start or 0)) * 5
    if percent > 120:
        return False, 0, True, no_update
    return True, percent, False, no_update
"""

STATE_CALLBACK = """@app.callback(
    Output("spin-state", "spinning"),
    Output("spin-state", "percent"),
    Output("spin-state", "description"),
    Output("spin-state-output", "code"),
    Input("spin-state-spinning", "checked"),
    Input("spin-state-percent", "value"),
)
def update_spin_state(spinning, percent):
    description = f"{percent}%" if spinning else "已停止"
    state = f"spinning={spinning}\\npercent={percent}"
    return spinning, percent, description, state
"""

DEMOS = (
    DemoSpec("spin-basic", "spin", "基本用法", "一个简单的加载状态", basic),
    DemoSpec(
        "spin-nested",
        "spin",
        "卡片加载中",
        "将内容内嵌到 Spin 中，使现有容器进入加载状态",
        nested,
        python_callback=NESTED_CALLBACK,
    ),
    DemoSpec(
        "spin-delay",
        "spin",
        "延迟",
        "短时间内结束的加载不会显示指示符，从而避免闪烁",
        delay,
        python_callback=DELAY_CALLBACK,
    ),
    DemoSpec(
        "spin-progress",
        "spin",
        "进度",
        "数值进度自动循环，也可以切换到 auto 估算模式。",
        progress,
        python_callback=PROGRESS_CALLBACK,
    ),
    DemoSpec(
        "spin-fullscreen",
        "spin",
        "全屏",
        "在半透明遮罩中央显示全屏加载指示符",
        fullscreen,
        python_callback=FULLSCREEN_CALLBACK,
    ),
    DemoSpec("spin-size", "spin", "各种大小", "小号、默认和大号加载指示符", sizes),
    DemoSpec(
        "spin-description",
        "spin",
        "自定义描述文案",
        "通过 description 在加载指示符下方显示说明",
        description,
    ),
    DemoSpec(
        "spin-custom-indicator",
        "spin",
        "自定义指示符",
        "使用 Icon 组件替换默认加载指示符",
        custom_indicator,
    ),
    DemoSpec(
        "spin-style-class",
        "spin",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "spin-dash-state",
        "spin",
        "Dash 状态回调",
        "通过 Dash 回调同步加载状态、进度和描述",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
