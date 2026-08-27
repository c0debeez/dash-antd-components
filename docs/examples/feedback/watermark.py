from __future__ import annotations

from dash import Input, Output, ctx, html

import dash_antd_components as dac

from ..spec import DemoSpec

WATERMARK_IMAGE = "https://mdn.alipayobjects.com/huamei_7uahnr/afts/img/A*lkAoRbywo0oAAAAAAAAAAAAADrJ8AQ/original"


def _article(height=280):
    return html.Div(
        [
            dac.Title("Ant Design 设计语言", level=4),
            dac.Paragraph(
                "数字世界的高速迭代让产品日趋复杂，而人的意识和注意力资源始终有限。设计应尊重自然认知规律，帮助用户高效完成任务。"
            ),
            dac.Paragraph("布局、颜色、插图和图标等视觉元素应保持清晰一致，降低理解成本，并为用户提供真实、流畅的操作体验。"),
        ],
        style={
            "minHeight": height,
            "padding": 24,
            "background": "var(--ant-color-bg-container)",
            "color": "var(--ant-color-text)",
        },
    )


def basic():
    return dac.Watermark(
        _article(),
        content="Ant Design",
    )


def multiline():
    return dac.Watermark(
        _article(),
        content=["Ant Design", "Happy Working"],
    )


def image():
    return dac.Watermark(
        _article(),
        width=130,
        height=30,
        image=WATERMARK_IMAGE,
        content="Ant Design",
    )


def custom_configuration():
    return dac.Flex(
        [
            dac.Input(
                id="watermark-config-content",
                value="Ant Design",
                prefix=dac.Text("内容"),
                className="w-full max-w-80",
            ),
            dac.Flex(
                [
                    dac.Text("旋转角度"),
                    dac.Slider(
                        id="watermark-config-rotate",
                        value=-22,
                        min=-90,
                        max=90,
                        className="min-w-52 flex-1",
                    ),
                ],
                gap="medium",
                align="center",
                className="w-full max-w-xl",
            ),
            dac.Flex(
                [
                    dac.Text("水印间距"),
                    dac.Slider(
                        id="watermark-config-gap",
                        value=100,
                        min=40,
                        max=180,
                        className="min-w-52 flex-1",
                    ),
                ],
                gap="medium",
                align="center",
                className="w-full max-w-xl",
            ),
            dac.Watermark(
                _article(240),
                id="watermark-config-preview",
                content="Ant Design",
                rotate=-22,
                gap=[100, 100],
            ),
        ],
        vertical=True,
        gap="medium",
    )


def modal_drawer():
    return dac.Flex(
        [
            dac.Watermark(
                [
                    dac.Flex(
                        [
                            dac.Button("在 Modal 中显示", id="watermark-modal-open"),
                            dac.Button("在 Drawer 中显示", id="watermark-drawer-open"),
                        ],
                        gap="small",
                        wrap=True,
                    ),
                    dac.Modal(
                        _article(160),
                        id="watermark-modal",
                        title="带水印的对话框",
                        open=False,
                    ),
                    dac.Drawer(
                        _article(160),
                        id="watermark-drawer",
                        title="带水印的抽屉",
                        open=False,
                    ),
                ],
                content="Ant Design",
                inherit=True,
                style={"padding": 16},
            ),
            dac.Watermark(
                [
                    dac.Button("打开无继承水印的 Drawer", id="watermark-plain-drawer-open"),
                    dac.Drawer(
                        _article(160),
                        id="watermark-plain-drawer",
                        title="不继承水印的抽屉",
                        open=False,
                    ),
                ],
                content="Ant Design",
                inherit=False,
                style={"padding": 16},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Watermark(
                _article(220),
                id="watermark-state",
                content=["Dash", "Protected"],
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "n_remove=0",
                            id="watermark-state-output",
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


CONFIG_CALLBACK = """@app.callback(
    Output("watermark-config-preview", "content"),
    Output("watermark-config-preview", "rotate"),
    Output("watermark-config-preview", "gap"),
    Input("watermark-config-content", "value"),
    Input("watermark-config-rotate", "value"),
    Input("watermark-config-gap", "value"),
)
def configure_watermark(content, rotate, gap):
    distance = gap if gap is not None else 100
    return content or "Ant Design", rotate if rotate is not None else -22, [distance, distance]
"""

OVERLAY_CALLBACK = """@app.callback(
    Output("watermark-modal", "open"),
    Input("watermark-modal-open", "n_clicks"),
    Input("watermark-modal", "n_confirm"),
    Input("watermark-modal", "n_cancel"),
    prevent_initial_call=True,
)
def toggle_watermark_modal(*_):
    return ctx.triggered_id == "watermark-modal-open"


@app.callback(
    Output("watermark-drawer", "open"),
    Input("watermark-drawer-open", "n_clicks"),
    Input("watermark-drawer", "n_close"),
    prevent_initial_call=True,
)
def toggle_watermark_drawer(*_):
    return ctx.triggered_id == "watermark-drawer-open"


@app.callback(
    Output("watermark-plain-drawer", "open"),
    Input("watermark-plain-drawer-open", "n_clicks"),
    Input("watermark-plain-drawer", "n_close"),
    prevent_initial_call=True,
)
def toggle_plain_drawer(*_):
    return ctx.triggered_id == "watermark-plain-drawer-open"
"""

STATE_CALLBACK = """@app.callback(
    Output("watermark-state-output", "code"),
    Input("watermark-state", "n_remove"),
)
def show_watermark_state(n_remove):
    return f"n_remove={n_remove or 0}"
"""


DEMOS = (
    DemoSpec("watermark-basic", "watermark", "基本", "给内容区域添加文字水印", basic),
    DemoSpec("watermark-multiline", "watermark", "多行水印", "使用字符串数组绘制多行水印", multiline),
    DemoSpec(
        "watermark-image",
        "watermark",
        "图片水印",
        "图片加载失败时使用 content 作为回退水印",
        image,
    ),
    DemoSpec(
        "watermark-config",
        "watermark",
        "自定义配置",
        "通过 Dash 回调实时调整水印内容、旋转角度和间距",
        custom_configuration,
        python_callback=CONFIG_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "watermark-modal-drawer",
        "watermark",
        "Modal 与 Drawer",
        "使用 inherit 控制弹出组件是否继承水印",
        modal_drawer,
        python_callback=OVERLAY_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "watermark-dash-state",
        "watermark",
        "Dash 状态回调",
        "水印 DOM 被移除时通过 n_remove 获取累计次数",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("watermark-config-preview", "content"),
        Output("watermark-config-preview", "rotate"),
        Output("watermark-config-preview", "gap"),
        inputs={
            "content": Input("watermark-config-content", "value"),
            "rotate": Input("watermark-config-rotate", "value"),
            "gap": Input("watermark-config-gap", "value"),
        },
    )
    def configure_watermark(content, rotate, gap):
        distance = gap if gap is not None else 100
        return content or "Ant Design", rotate if rotate is not None else -22, [distance, distance]

    @app.callback(
        Output("watermark-modal", "open"),
        prevent_initial_call=True,
        inputs={
            "open_clicks": Input("watermark-modal-open", "n_clicks"),
            "confirms": Input("watermark-modal", "n_confirm"),
            "cancels": Input("watermark-modal", "n_cancel"),
        },
    )
    def toggle_watermark_modal(**_):
        return ctx.triggered_id == "watermark-modal-open"

    @app.callback(
        Output("watermark-drawer", "open"),
        Input("watermark-drawer-open", "n_clicks"),
        Input("watermark-drawer", "n_close"),
        prevent_initial_call=True,
    )
    def toggle_watermark_drawer(**_):
        return ctx.triggered_id == "watermark-drawer-open"

    @app.callback(
        Output("watermark-plain-drawer", "open"),
        Input("watermark-plain-drawer-open", "n_clicks"),
        Input("watermark-plain-drawer", "n_close"),
        prevent_initial_call=True,
    )
    def toggle_plain_drawer(**_):
        return ctx.triggered_id == "watermark-plain-drawer-open"

    @app.callback(Output("watermark-state-output", "code"), Input("watermark-state", "n_remove"))
    def show_watermark_state(n_remove):
        return f"n_remove={n_remove or 0}"
