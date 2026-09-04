from dash import get_asset_url

import dash_antd_components as dac

from ...spec import DemoSpec

LOTTIE_DATA = {
    "v": "5.7.4",
    "fr": 30,
    "ip": 0,
    "op": 90,
    "w": 320,
    "h": 240,
    "nm": "Orbit",
    "ddd": 0,
    "assets": [],
    "layers": [
        {
            "ddd": 0,
            "ind": 1,
            "ty": 4,
            "nm": "Orbiting dot",
            "sr": 1,
            "ks": {
                "o": {"a": 0, "k": 100},
                "r": {
                    "a": 1,
                    "k": [
                        {
                            "i": {"x": [0.5], "y": [1]},
                            "o": {"x": [0.5], "y": [0]},
                            "t": 0,
                            "s": [0],
                        },
                        {"t": 90, "s": [360]},
                    ],
                },
                "p": {"a": 0, "k": [160, 120, 0]},
                "a": {"a": 0, "k": [0, 0, 0]},
                "s": {"a": 0, "k": [100, 100, 100]},
            },
            "ao": 0,
            "shapes": [
                {
                    "ty": "gr",
                    "it": [
                        {
                            "d": 1,
                            "ty": "el",
                            "s": {"a": 0, "k": [40, 40]},
                            "p": {"a": 0, "k": [88, 0]},
                            "nm": "Dot",
                        },
                        {
                            "ty": "fl",
                            "c": {"a": 0, "k": [0.09, 0.47, 1, 1]},
                            "o": {"a": 0, "k": 100},
                            "r": 1,
                            "nm": "Fill",
                        },
                        {
                            "ty": "tr",
                            "p": {"a": 0, "k": [0, 0]},
                            "a": {"a": 0, "k": [0, 0]},
                            "s": {"a": 0, "k": [100, 100]},
                            "r": {"a": 0, "k": 0},
                            "o": {"a": 0, "k": 100},
                            "sk": {"a": 0, "k": 0},
                            "sa": {"a": 0, "k": 0},
                        },
                    ],
                    "nm": "Dot group",
                }
            ],
            "ip": 0,
            "op": 90,
            "st": 0,
            "bm": 0,
        }
    ],
}

LOTTIE_ASSETS = [
    ("预加载", "preloader.json"),
    ("客户服务", "customer_service.json"),
    ("杂耍球", "juggling_ball.json"),
]


def basic():
    default_src = get_asset_url("lottie/preloader.json")
    return dac.Flex(
        [
            dac.Segmented(
                id="lottie-basic-selector",
                options=[
                    {
                        "label": label,
                        "value": get_asset_url(f"lottie/{filename}"),
                    }
                    for label, filename in LOTTIE_ASSETS
                ],
                value=default_src,
                style={"width": "fit-content"},
            ),
            dac.Lottie(
                id="lottie-basic-animation",
                src=default_src,
                style={"height": 400, "width": "100%"},
            ),
        ],
        vertical=True,
        align="center",
        gap="medium",
    )


def playback():
    return dac.Flex(
        [
            dac.Lottie(src=LOTTIE_DATA, speed=0.5, style={"height": 220, "width": 280}),
            dac.Lottie(
                src=LOTTIE_DATA,
                speed=1.5,
                direction="reverse",
                style={"height": 220, "width": 280},
            ),
        ],
        justify="center",
        gap="large",
        wrap=True,
    )


def controls():
    return dac.Flex(
        [
            dac.Lottie(
                id="lottie-control",
                src=LOTTIE_DATA,
                autoplay=False,
                loop=False,
                style={"height": 280, "width": "100%"},
            ),
            dac.Space(
                [
                    dac.Button("播放", id="lottie-play", type="primary"),
                    dac.Button("暂停", id="lottie-pause"),
                    dac.Button("停止", id="lottie-stop"),
                    dac.Button("重新加载", id="lottie-reload"),
                ],
                wrap=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(id="lottie-output", language="json", theme="system"),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
    )


CONTROL_CALLBACK = """@app.callback(
    Output("lottie-control", "operation"),
    Input("lottie-play", "n_clicks"),
    Input("lottie-pause", "n_clicks"),
    Input("lottie-stop", "n_clicks"),
    Input("lottie-reload", "n_clicks"),
    prevent_initial_call=True,
)
def control_lottie(_, __, ___, ____):
    return {
        "lottie-play": "play",
        "lottie-pause": "pause",
        "lottie-stop": "stop",
        "lottie-reload": "reload",
    }[ctx.triggered_id]


@app.callback(
    Output("lottie-output", "code"),
    Input("lottie-control", "status"),
    Input("lottie-control", "ready"),
    Input("lottie-control", "n_complete"),
    Input("lottie-control", "n_loop_complete"),
)
def show_lottie_state(status, ready, completes, loops):
    return f"status={status}\\nready={ready}\\nn_complete={completes or 0}\\nn_loop_complete={loops or 0}"
"""

BASIC_CALLBACK = """@app.callback(
    Output("lottie-basic-animation", "src"),
    Input("lottie-basic-selector", "value"),
)
def switch_lottie_source(src):
    return src
"""


DEMOS = (
    DemoSpec(
        "lottie-basic",
        "lottie",
        "基础使用",
        "使用 Segmented 切换 assets 中的 Lottie JSON 动画。",
        basic,
        python_preamble="from dash import get_asset_url",
        python_callback=BASIC_CALLBACK,
    ),
    DemoSpec(
        "lottie-playback",
        "lottie",
        "播放配置",
        "通过 speed 和 direction 调整播放速度与方向。",
        playback,
    ),
    DemoSpec(
        "lottie-controls",
        "lottie",
        "Dash 控制与状态",
        "通过离散操作控制播放，并在生命周期事件发生时同步状态。",
        controls,
        python_callback=CONTROL_CALLBACK,
        source="dash",
    ),
)
