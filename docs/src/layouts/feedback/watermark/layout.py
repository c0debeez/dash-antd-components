from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec

WATERMARK_IMAGE = "https://mdn.alipayobjects.com/huamei_7uahnr/afts/img/A*lkAoRbywo0oAAAAAAAAAAAAADrJ8AQ/original"


def article(height=280):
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
        article(),
        content="Ant Design",
    )


def multiline():
    return dac.Watermark(
        article(),
        content=["Ant Design", "Happy Working"],
    )


def image():
    return dac.Watermark(
        article(),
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
                    dac.Space(
                        [
                            dac.Text("颜色"),
                            dac.ColorPicker(
                                id="watermark-config-color",
                                value="rgba(0, 0, 0, 0.15)",
                                format="rgb",
                                showText=True,
                            ),
                        ]
                    ),
                    watermark_number("font-size", "字号", 16, minimum=1, maximum=100),
                    watermark_number("z-index", "层级", 11, minimum=0, maximum=100),
                    watermark_number("gap-x", "水平间距", 100, minimum=0, maximum=300),
                    watermark_number("gap-y", "垂直间距", 100, minimum=0, maximum=300),
                    watermark_number("offset-x", "水平偏移", None, minimum=-300, maximum=300),
                    watermark_number("offset-y", "垂直偏移", None, minimum=-300, maximum=300),
                ],
                gap="medium",
                align="center",
                wrap=True,
            ),
            dac.Watermark(
                [
                    article(240),
                    html.Img(
                        src="/assets/images/ant-design-logo.svg",
                        alt="Ant Design",
                        width=120,
                        style={"position": "relative", "zIndex": 10},
                    ),
                ],
                id="watermark-config-preview",
                content="Ant Design",
                rotate=-22,
                gap=[100, 100],
                zIndex=11,
                font={"color": "rgba(0, 0, 0, 0.15)", "fontSize": 16},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def watermark_number(field, label, value, *, minimum, maximum):
    return dac.Space(
        [
            html.Label(label, htmlFor=f"watermark-config-{field}"),
            dac.InputNumber(id=f"watermark-config-{field}", value=value, min=minimum, max=maximum, precision=0),
        ]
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
                        article(160),
                        id="watermark-modal",
                        title="带水印的对话框",
                        open=False,
                    ),
                    dac.Drawer(
                        article(160),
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
                        article(160),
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
                article(220),
                id="watermark-state",
                content=["Dash", "Protected"],
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "n_remove=0",
                            id="watermark-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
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
    Output("watermark-config-preview", "font"),
    Output("watermark-config-preview", "zIndex"),
    Output("watermark-config-preview", "offset"),
    Input("watermark-config-content", "value"),
    Input("watermark-config-rotate", "value"),
    Input("watermark-config-gap-x", "value"),
    Input("watermark-config-gap-y", "value"),
    Input("watermark-config-color", "value"),
    Input("watermark-config-font-size", "value"),
    Input("watermark-config-z-index", "value"),
    Input("watermark-config-offset-x", "value"),
    Input("watermark-config-offset-y", "value"),
)
def configure_watermark(content, rotate, gap_x, gap_y, color, font_size, z_index, offset_x, offset_y):
    gap = [100 if gap_x is None else gap_x, 100 if gap_y is None else gap_y]
    offset = None if offset_x is None and offset_y is None else [
        gap[0] / 2 if offset_x is None else offset_x,
        gap[1] / 2 if offset_y is None else offset_y,
    ]
    font = {"color": color or "rgba(0, 0, 0, 0.15)", "fontSize": font_size or 16}
    return content or "Ant Design", rotate if rotate is not None else -22, gap, font, (
        11 if z_index is None else z_index
    ), offset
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
def toggle_watermark_drawer(open_clicks, closes):
    return ctx.triggered_id == "watermark-drawer-open"


@app.callback(
    Output("watermark-plain-drawer", "open"),
    Input("watermark-plain-drawer-open", "n_clicks"),
    Input("watermark-plain-drawer", "n_close"),
    prevent_initial_call=True,
)
def toggle_plain_drawer(open_clicks, closes):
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
        "实时调整内容、字体、旋转角度、层级，以及横纵间距和偏移。",
        custom_configuration,
        python_callback=CONFIG_CALLBACK,
    ),
    DemoSpec(
        "watermark-modal-drawer",
        "watermark",
        "Modal 与 Drawer",
        "使用 inherit 控制弹出组件是否继承水印",
        modal_drawer,
        python_callback=OVERLAY_CALLBACK,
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
