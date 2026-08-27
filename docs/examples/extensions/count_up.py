from dash import Input, Output, ctx, no_update

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return dac.Space(
        [
            dac.CountUp(end=99999),
            dac.CountUp(end=-99999),
        ],
        style={"fontSize": 18},
    )


def duration():
    return dac.Space(
        [
            dac.CountUp(end=99999, duration=5),
            dac.CountUp(end=-99999, duration=5),
        ],
        style={"fontSize": 18},
    )


def formatting():
    return dac.Space(
        [
            dac.CountUp(end=112893, separator=","),
            dac.CountUp(end=112893.56, decimals=2, prefix="CNY ", duration=3),
        ],
        size="large",
        wrap=True,
    )


def controls():
    return dac.Flex(
        [
            dac.CountUp(
                id="count-up-control",
                start=0,
                end=50000,
                duration=5,
                separator=",",
            ),
            dac.Space(
                [
                    dac.Button("开始", id="count-up-start", type="primary"),
                    dac.Button("暂停 / 继续", id="count-up-pause"),
                    dac.Button("重置", id="count-up-reset"),
                ],
                wrap=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(id="count-up-output", language="json", theme="system"),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


CONTROL_CALLBACK = """@app.callback(
    Output("count-up-control", "operation"),
    Input("count-up-start", "n_clicks"),
    Input("count-up-pause", "n_clicks"),
    Input("count-up-reset", "n_clicks"),
    prevent_initial_call=True,
)
def control_count_up(_, __, ___):
    return {
        "count-up-start": "start",
        "count-up-pause": "pauseResume",
        "count-up-reset": "reset",
    }[ctx.triggered_id]


@app.callback(
    Output("count-up-output", "code"),
    Input("count-up-control", "n_start"),
    Input("count-up-control", "n_end"),
    Input("count-up-control", "n_pause_resume"),
    Input("count-up-control", "n_reset"),
)
def show_count_up_state(starts, ends, pauses, resets):
    return (
        f"n_start={starts or 0}\n"
        f"n_end={ends or 0}\n"
        f"n_pause_resume={pauses or 0}\n"
        f"n_reset={resets or 0}"
    )
"""


DEMOS = (
    DemoSpec(
        "count-up-basic",
        "count-up",
        "基础使用",
        "以正数或负数目标值为终点自动呈现数字变化效果。",
        basic,
    ),
    DemoSpec(
        "count-up-duration",
        "count-up",
        "控制变化过程时长",
        "通过 duration 设置数字变化过程的持续时间。",
        duration,
    ),
    DemoSpec(
        "count-up-formatting",
        "count-up",
        "格式化数值",
        "配置小数精度、千分符、前缀和动画时长。",
        formatting,
    ),
    DemoSpec(
        "count-up-controls",
        "count-up",
        "Dash 控制与状态",
        "通过离散操作控制动画，并只在生命周期事件发生时同步状态。",
        controls,
        python_callback=CONTROL_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("count-up-control", "operation"),
        prevent_initial_call=True,
        inputs={
            "_": Input("count-up-start", "n_clicks"),
            "__": Input("count-up-pause", "n_clicks"),
            "___": Input("count-up-reset", "n_clicks"),
        },
    )
    def control_count_up(_, __, ___):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, str):
            return no_update
        return {
            "count-up-start": "start",
            "count-up-pause": "pauseResume",
            "count-up-reset": "reset",
        }[triggered_id]

    @app.callback(
        Output("count-up-output", "code"),
        inputs={
            "starts": Input("count-up-control", "n_start"),
            "ends": Input("count-up-control", "n_end"),
            "pauses": Input("count-up-control", "n_pause_resume"),
            "resets": Input("count-up-control", "n_reset"),
        },
    )
    def show_count_up_state(starts, ends, pauses, resets):
        return f"n_start={starts or 0}\nn_end={ends or 0}\nn_pause_resume={pauses or 0}\nn_reset={resets or 0}"
