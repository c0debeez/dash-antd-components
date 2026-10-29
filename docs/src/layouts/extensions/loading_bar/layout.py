from __future__ import annotations

import dash_antd_components as dac

from ...spec import DemoSpec


def basic():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Button("开始", id="loading-bar-start", type="primary"),
                    dac.Button("完成", id="loading-bar-finish"),
                ]
            ),
            dac.LoadingBar(
                id="loading-bar-basic-target",
                spinning=False,
                delay=100,
                finishDelay=150,
                color="#1677ff",
                height=3,
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def customized():
    return dac.Flex(
        [
            dac.Button("切换自定义进度条", id="loading-bar-custom-toggle"),
            dac.LoadingBar(
                id="loading-bar-custom-target",
                spinning=False,
                minimum=0.15,
                trickleRate=0.08,
                trickleSpeed=300,
                showSpinner=True,
                color="#52c41a",
                height=4,
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


BASIC_CALLBACK = """@app.callback(
    Output("loading-bar-basic-target", "spinning"),
    Input("loading-bar-start", "n_clicks"),
    Input("loading-bar-finish", "n_clicks"),
    prevent_initial_call=True,
)
def control_loading_bar(_, __):
    return ctx.triggered_id == "loading-bar-start"
"""


CUSTOM_CALLBACK = """@app.callback(
    Output("loading-bar-custom-target", "spinning"),
    Input("loading-bar-custom-toggle", "n_clicks"),
    prevent_initial_call=True,
)
def toggle_loading_bar(n_clicks):
    return bool(n_clicks % 2)
"""


DEMOS = (
    DemoSpec(
        "loading-bar-basic",
        "loading-bar",
        "基本",
        "通过 Dash 回调开始和完成页面顶部进度条。",
        basic,
        python_callback=BASIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "loading-bar-custom",
        "loading-bar",
        "自定义外观",
        "配置颜色、高度、加载指示器和自动递增速度。",
        customized,
        python_callback=CUSTOM_CALLBACK,
        source="dash",
    ),
)
