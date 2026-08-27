from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

SLIDE_STYLE = {
    "margin": 0,
    "height": 160,
    "color": "#fff",
    "lineHeight": "160px",
    "textAlign": "center",
    "background": "var(--ant-color-primary)",
}


def _slides():
    return [html.Div(html.H3(str(index), style=SLIDE_STYLE)) for index in range(1, 5)]


def basic():
    return dac.Carousel(_slides())


def placement():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="carousel-placement-control",
                value="top",
                options=[
                    {"label": "顶部", "value": "top"},
                    {"label": "底部", "value": "bottom"},
                    {"label": "起始侧", "value": "start"},
                    {"label": "结束侧", "value": "end"},
                ],
                optionType="button",
                buttonStyle="solid",
                style={"width": "fit-content"},
            ),
            dac.Carousel(_slides(), id="carousel-placement", dotPlacement="top"),
        ],
        vertical=True,
        gap="small",
    )


def autoplay():
    return dac.Carousel(_slides(), autoplay=True)


def fade():
    return dac.Carousel(_slides(), effect="fade")


def arrows():
    return dac.Flex(
        [
            dac.Carousel(_slides(), arrows=True, infinite=False),
            dac.Carousel(_slides(), arrows=True, dotPlacement="start", infinite=False),
        ],
        vertical=True,
        gap="large",
    )


def dot_duration():
    return dac.Carousel(
        _slides(),
        autoplay={"dotDuration": True},
        autoplaySpeed=5000,
    )


def dash_state():
    return dac.Flex(
        [
            dac.Carousel(
                _slides(),
                id="carousel-state",
                current=0,
                previous=0,
            ),
            dac.Slider(
                id="carousel-go-to",
                min=0,
                max=3,
                step=1,
                value=0,
                marks={index: str(index + 1) for index in range(4)},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "previous=0\ncurrent=0",
                            id="carousel-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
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


PLACEMENT_CALLBACK = """
@app.callback(
    Output("carousel-placement", "dotPlacement"),
    Input("carousel-placement-control", "value"),
)
def update_carousel_dot_placement(value):
    return value
"""

GO_TO_CALLBACK = """
@app.callback(
    Output("carousel-state", "slickGoTo"),
    Input("carousel-go-to", "value"),
)
def go_to_carousel_slide(value):
    return value
"""

STATE_CALLBACK = """
@app.callback(
    Output("carousel-state-output", "code"),
    Input("carousel-state", "previous"),
    Input("carousel-state", "current"),
)
def show_carousel_state(previous, current):
    return f"previous={previous}\\ncurrent={current}"
"""

DEMOS = (
    DemoSpec("carousel-basic", "carousel", "基本", "最基本的走马灯用法", basic),
    DemoSpec(
        "carousel-placement",
        "carousel",
        "位置",
        "通过 dotPlacement 设置面板指示点的位置",
        placement,
        python_callback=PLACEMENT_CALLBACK,
    ),
    DemoSpec("carousel-autoplay", "carousel", "自动切换", "定时自动切换到下一张", autoplay),
    DemoSpec("carousel-fade", "carousel", "渐显", "使用渐变效果切换幻灯片", fade),
    DemoSpec("carousel-arrows", "carousel", "切换箭头", "显示切换箭头并设置不同的指示点位置", arrows),
    DemoSpec("carousel-dot-duration", "carousel", "进度条", "自动播放时在指示点中展示切换进度", dot_duration),
    DemoSpec(
        "carousel-dash-state",
        "carousel",
        "Dash 状态回调",
        "通过 slickGoTo 控制面板，并监听切换前后的索引和完成次数",
        dash_state,
        python_callback=f"{GO_TO_CALLBACK}\n\n{STATE_CALLBACK}",
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(Output("carousel-placement", "dotPlacement"), Input("carousel-placement-control", "value"))
    def update_carousel_dot_placement(value):
        return value

    @app.callback(Output("carousel-state", "slickGoTo"), Input("carousel-go-to", "value"))
    def go_to_carousel_slide(value):
        return value

    @app.callback(
        Output("carousel-state-output", "code"),
        Input("carousel-state", "previous"),
        Input("carousel-state", "current"),
    )
    def show_carousel_state(previous, current):
        return f"previous={previous}\ncurrent={current}"
