from __future__ import annotations

from typing import Any

from dash import Input, Output, State, ctx, dcc, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec


def _alert():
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
            dac.Spin(_alert(), id="spin-nested", spinning=False),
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
            dac.Spin(_alert(), id="spin-delay", spinning=False, delay=500),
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
            dac.Flex(
                [
                    dac.Switch(
                        id="spin-progress-auto",
                        checked=False,
                        checkedChildren="自动",
                        unCheckedChildren="自动",
                    ),
                    dac.Spin(id="spin-progress-small", percent=30, size="small"),
                    dac.Spin(id="spin-progress-medium", percent=30),
                    dac.Spin(id="spin-progress-large", percent=30, size="large"),
                ],
                align="center",
                gap="medium",
                wrap=True,
            ),
            dac.Slider(id="spin-progress-value", value=30, min=0, max=100, style={"maxWidth": 360}),
        ],
        vertical=True,
        gap="medium",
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
            dac.Spin(_alert(), description="加载中..."),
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
            dac.Spin(**shared, size="small", styles={"function": "spin.semanticStyles"}),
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
                        min=0,
                        max=100,
                        style={"width": 220},
                    ),
                ],
                align="center",
                gap="medium",
                wrap=True,
            ),
            dac.Spin(_alert(), id="spin-state", spinning=True, percent=45, description="45%"),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "spinning=True\npercent=45",
                            id="spin-state-output",
                            className="rounded bg-[var(--ant-color-fill-tertiary)] p-3",
                            language="json",
                            theme="system",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
    )


SPIN_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.spin = dacfuncs.spin || {};

dacfuncs.spin.semanticStyles = function (info) {
    if (info && info.props && info.props.size === "small") {
        return {
            indicator: { color: "var(--ant-color-success)" },
            description: { color: "var(--ant-color-text-secondary)" }
        };
    }
    return {};
};"""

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

PROGRESS_CALLBACK = """@app.callback(
    Output("spin-progress-small", "percent"),
    Output("spin-progress-medium", "percent"),
    Output("spin-progress-large", "percent"),
    Input("spin-progress-auto", "checked"),
    Input("spin-progress-value", "value"),
)
def update_spin_progress(auto, percent):
    value = "auto" if auto else percent
    return value, value, value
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
        source="dash",
    ),
    DemoSpec(
        "spin-delay",
        "spin",
        "延迟",
        "短时间内结束的加载不会显示指示符，从而避免闪烁",
        delay,
        python_callback=DELAY_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "spin-progress",
        "spin",
        "进度",
        "显示确定进度，或使用 auto 预估持续加载进度",
        progress,
        python_callback=PROGRESS_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "spin-fullscreen",
        "spin",
        "全屏",
        "在半透明遮罩中央显示全屏加载指示符",
        fullscreen,
        python_callback=FULLSCREEN_CALLBACK,
        source="dash",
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
        "通过 classNames 和 styles 定制 Spin 的语义结构",
        semantic_style,
        javascript=SPIN_JS,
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


def register_callbacks(app):
    @app.callback(Output("spin-nested", "spinning"), Input("spin-nested-switch", "checked"))
    def toggle_nested_spin(spinning):
        return spinning

    @app.callback(Output("spin-delay", "spinning"), Input("spin-delay-switch", "checked"))
    def toggle_delayed_spin(spinning):
        return spinning

    @app.callback(
        Output("spin-progress-small", "percent"),
        Output("spin-progress-medium", "percent"),
        Output("spin-progress-large", "percent"),
        Input("spin-progress-auto", "checked"),
        Input("spin-progress-value", "value"),
    )
    def update_spin_progress(auto, percent):
        value = "auto" if auto else percent
        return value, value, value

    @app.callback(
        Output("spin-fullscreen", "spinning"),
        Output("spin-fullscreen", "percent"),
        Output("spin-fullscreen-interval", "disabled"),
        Output("spin-fullscreen-start", "data"),
        prevent_initial_call=True,
        inputs={
            "_": Input("spin-fullscreen-show", "n_clicks"),
            "n_intervals": Input("spin-fullscreen-interval", "n_intervals"),
            "start": State("spin-fullscreen-start", "data"),
        },
    )
    def control_fullscreen_spin(_, n_intervals, start):
        if ctx.triggered_id == "spin-fullscreen-show":
            return True, 0, False, n_intervals or 0
        percent = ((n_intervals or 0) - (start or 0)) * 5
        if percent > 120:
            return False, 0, True, no_update
        return True, percent, False, no_update

    @app.callback(
        Output("spin-state", "spinning"),
        Output("spin-state", "percent"),
        Output("spin-state", "description"),
        Output("spin-state-output", "code"),
        Input("spin-state-spinning", "checked"),
        Input("spin-state-percent", "value"),
    )
    def update_spin_state(spinning, percent):
        description = f"{percent}%" if spinning else "已停止"
        state = f"spinning={spinning}\npercent={percent}"
        return spinning, percent, description, state
