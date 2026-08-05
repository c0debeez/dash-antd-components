from __future__ import annotations

from dash import Input, Output, ctx

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Button("开始", id="top-progress-start", type="primary"),
                    dac.Button("完成", id="top-progress-finish"),
                ]
            ),
            dac.TopProgress(
                id="top-progress-basic-target",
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
            dac.Button("切换自定义进度条", id="top-progress-custom-toggle"),
            dac.TopProgress(
                id="top-progress-custom-target",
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
    Output("top-progress-basic-target", "spinning"),
    Input("top-progress-start", "n_clicks"),
    Input("top-progress-finish", "n_clicks"),
    prevent_initial_call=True,
)
def control_top_progress(_, __):
    return ctx.triggered_id == "top-progress-start"
"""


CUSTOM_CALLBACK = """@app.callback(
    Output("top-progress-custom-target", "spinning"),
    Input("top-progress-custom-toggle", "n_clicks"),
    prevent_initial_call=True,
)
def toggle_top_progress(n_clicks):
    return bool(n_clicks % 2)
"""


DEMOS = (
    DemoSpec(
        "top-progress-basic",
        "top-progress",
        "基本",
        "通过 Dash 回调开始和完成页面顶部进度条。",
        basic,
        python_callback=BASIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "top-progress-custom",
        "top-progress",
        "自定义外观",
        "配置颜色、高度、加载指示器和自动递增速度。",
        customized,
        python_callback=CUSTOM_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("top-progress-basic-target", "spinning"),
        Input("top-progress-start", "n_clicks"),
        Input("top-progress-finish", "n_clicks"),
        prevent_initial_call=True,
    )
    def control_top_progress(_, __):
        return ctx.triggered_id == "top-progress-start"

    app.callback(
        Output("top-progress-custom-target", "spinning"),
        Input("top-progress-custom-toggle", "n_clicks"),
        prevent_initial_call=True,
    )(lambda n_clicks: bool(n_clicks % 2))
