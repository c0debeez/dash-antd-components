from __future__ import annotations

from dash import Input, Output

import dash_antd_components as dac

from ..spec import DemoSpec

IMAGE_URL = "https://gw.alipayobjects.com/zos/rmsportal/KDpgvguMpGfqaHPjicRK.svg"
PHOTO_URL = "https://zos.alipayobjects.com/rmsportal/jkjgkEfvpUPVyRjUImniVslZfWPnJuuZ.png"
FALLBACK_IMAGE = (
    "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAMIAAADDCAYAAADQvc6UAAABRWlDQ1BJQ0MgUHJvZmlsZQAAKJFjYG"
    "ASSSwoyGFhYGDIzSspCnJ3UoiIjFJgf8LAwSDCIMogwMCcmFxc4BgQ4ANUwgCjUcG3awyMIPqyLsis7PPOq3QdDFcvjV3jOD1boQ"
    "VTPQrgSkktTgbSf4A4LbmgqISBgTEFyFYuLykAsTuAbJEioKOA7DkgdjqEvQHEToKwj4DVhAQ5A9k3gGyB5IxEoBmML4BsnSQk8X"
    "QkNtReEOBxcfXxUQg1Mjc0dyHgXNJBSWpFCYh2zi+oLMpMzyhRcASGUqqCZ16yno6CkYGRAQMDKMwhqj/fAIcloxgHQqxAjIHBEu"
    "gw5sUIsSQpBobtQPdLciLEVJYzMPBHMDBsayhILEqEO4DxG0txmrERhM29nYGBddr//5/DGRjYNRkY/l7////39v///y4Dmn+Lge"
    "HANwDrkl1AuO+pmgAAADhlWElmTU0AKgAAAAgAAYdpAAQAAAABAAAAGgAAAAAAAqACAAQAAAABAAAAwqADAAQAAAABAAAAwwAAAA"
    "D9b/HnAAAHlklEQVR4Ae3dP3PTWBSGcbGzM6GCKqlIBRV0dHRJFarQ0eUT8LH4BnRU0NHR0UEFVdIlFRV7TzRksomPY8uykTk/ze"
    "wQfKw/9znv4yvJynLv4uLiV2dBoDiBf4qP3/ARuCRABEFAoBEgghggQAQZQKAnYEaQBAQaASKIAQJEkAEEegJmBElAoBEgghggQA"
    "QZQKAnYEaQBAQaASKIAQJEkAEEegJmBElAoBEgghggQAQZQKAnYEaQBAQaASKIAQJEkAEEegJmBElAoBEgghggQAQZQKAnYEaQBA"
    "QaASKIAQJEkAEEegJmBElAoBEgghggQAQZQKAnYEaQBAQaASKIAQJEkAEEegJmBElAoBEgghggQAQZQKAnYEaQBAQaASKIAQJEkA"
    "EEegJmBElAoBEgghggQAQZQKAnYEaQBAQaASKIAQJEkAEEegJmBElAoBEgghggQAQZQKAnYEaQBAQaASKIAQJEkAEEegJmBElAoB"
    "EgghggQAQZQKAnYEaQBAQaASKIAQJEkAEEegJmBElAoBEgghggQAQZQKAnYEaQBAQaASKIAQJEkAEEegJmBElAoBEgghggQAQZQK"
    "AnYEaQBAQaASKIAQJEkAEEegJmBElAoBEgghggQAQZQKAnYEaQBAQaASKIAQJEkAEEegJmBElAoBEgghgg0Aj8i0JO4OzsrPv69W"
    "v+hi2qPHr0qNvf39+iI97soRIh4f3z58/u7du3SXX7Xt7Z2enevHmzfQe+oSN2apSAPj09TSrb+XKI/f379+08+A0cNRE2ANkupk"
    "+ACNPvkSPcAAEibACyXUyfABGm3yNHuAECRNgAZLuYPgEirKlHu7u7XdyytGwHAd8jjNyng4OD7vnz51dbPT8/7z58+NB9+/bt6j"
    "U/TI+AGWHEnrx48eJ/EsSmHzx40L18+fLyzxF3ZVMjEyDCiEDjMYZZS5wiPXnyZFbJaxMhQIQRGzHvWR7XCyOCXsOmiDAi1HmPMM"
    "QjDpbpEiDCiL358eNHurW/5SnWdIBbXiDCiA38/Pnzrce2YyZ4//59F3ePLNMl4PbpiL2J0L979+7yDtHDhw8vtzzvdGnEXdvUig"
    "SIsCLAWavHp/+qM0BcXMd/q25n1vF57TYBp0a3mUzilePj4+7k5KSLb6gt6ydAhPUzXnoPR0dHl79WGTNCfBnn1uvSCJdegQhLI1"
    "vvCk+fPu2ePXt2tZOYEV6/fn31dz+shwAR1sP1cqvLntbEN9MxA9xcYjsxS1jWR4AIa2Ibzx0tc44fYX/16lV6NDFLXH+YL32jwi"
    "ACRBiEbf5KcXoTIsQSpzXx4N28Ja4BQoK7rgXiydbHjx/P25TaQAJEGAguWy0+2Q8PD6/Ki4R8EVl+bzBOnZY95fq9rj9zAkTI2S"
    "xdidBHqG9+skdw43borCXO/ZcJdraPWdv22uIEiLA4q7nvvCug8WTqzQveOH26fodo7g6uFe/a17W3+nFBAkRYENRdb1vkkz1CH9"
    "cPsVy/jrhr27PqMYvENYNlHAIesRiBYwRy0V+8iXP8+/fvX11Mr7L7ECueb/r48eMqm7FuI2BGWDEG8cm+7G3NEOfmdcTQw4h9/5"
    "5lhm7DekRYKQPZF2ArbXTAyu4kDYB2YxUzwg0gi/41ztHnfQG26HbGel/crVrm7tNY+/1btkOEAZ2M05r4FB7r9GbAIdxaZYrHdO"
    "sgJ/wCEQY0J74TmOKnbxxT9n3FgGGWWsVdowHtjt9Nnvf7yQM2aZU/TIAIAxrw6dOnAWtZZcoEnBpNuTuObWMEiLAx1HY0ZQJEmH"
    "J3HNvGCBBhY6jtaMoEiJB0Z29vL6ls58vxPcO8/zfrdo5qvKO+d3Fx8Wu8zf1dW4p/cPzLly/dtv9Ts/EbcvGAHhHyfBIhZ6NSiI"
    "BTo0LNNtScABFyNiqFCBChULMNNSdAhJyNSiECRCjUbEPNCRAhZ6NSiAARCjXbUHMCRMjZqBQiQIRCzTbUnAARcjYqhQgQoVCzDT"
    "UnQIScjUohAkQo1GxDzQkQIWejUogAEQo121BzAkTI2agUIkCEQs021JwAEXI2KoUIEKFQsw01J0CEnI1KIQJEKNRsQ80JECFno1"
    "KIABEKNdtQcwJEyNmoFCJAhELNNtScABFyNiqFCBChULMNNSdAhJyNSiECRCjUbEPNCRAhZ6NSiAARCjXbUHMCRMjZqBQiQIRCzT"
    "bUnAARcjYqhQgQoVCzDTUnQIScjUohAkQo1GxDzQkQIWejUogAEQo121BzAkTI2agUIkCEQs021JwAEXI2KoUIEKFQsw01J0CEnI"
    "1KIQJEKNRsQ80JECFno1KIABEKNdtQcwJEyNmoFCJAhELNNtScABFyNiqFCBChULMNNSdAhJyNSiECRCjUbEPNCRAhZ6NSiAARCj"
    "XbUHMCRMjZqBQiQIRCzTbUnAARcjYqhQgQoVCzDTUnQIScjUohAkQo1GxDzQkQIWejUogAEQo121BzAkTI2agUIkCEQs021JwAEX"
    "I2KoUIEKFQsw01J0CEnI1KIQJEKNRsQ80JECFno1KIABEKNdtQcwJEyNmoFCJAhELNNtScABFyNiqFCBChULMNNSdAhJyNSiEC/w"
    "GgKKC4YMA4TAAAAABJRU5ErkJggg=="
)


def basic():
    return dac.Image(width=200, src=PHOTO_URL, alt="示例图片")


def placeholder():
    return dac.Flex(
        [
            dac.Image(
                width=200,
                src=PHOTO_URL,
                placeholder=dac.Image(
                    preview=False,
                    src=PHOTO_URL,
                    width=200,
                    style={"filter": "blur(8px)"},
                ),
            ),
            dac.Image(
                width=200,
                src=PHOTO_URL,
                placeholder=dac.Spin(size="large"),
            ),
        ],
        gap="medium",
        wrap=True,
    )


def fallback():
    return dac.Image(
        alt="basic image",
        width=200,
        height=200,
        src="error",
        fallback=FALLBACK_IMAGE,
    )


def preview_group():
    return dac.ImagePreviewGroup(
        [
            dac.Image(width=200, src=PHOTO_URL, alt="图片 1"),
            dac.Image(width=200, src=IMAGE_URL, alt="图片 2"),
        ]
    )


def gallery():
    return dac.Flex(
        [
            dac.Button("打开相册", id="image-gallery-open"),
            dac.ImagePreviewGroup(
                [
                    dac.Image(width=120, src=PHOTO_URL, alt="图片 1"),
                    dac.Image(width=120, src=IMAGE_URL, alt="图片 2"),
                ],
                id="image-gallery",
                open=False,
                current=0,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "open=False\ncurrent=0",
                            id="image-gallery-state",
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


def custom_preview_src():
    return dac.Image(
        width=200,
        src=IMAGE_URL,
        alt="缩略图",
        preview={"src": PHOTO_URL},
    )


def wheel_zoom():
    return dac.Flex(
        [
            dac.Image(width=160, src=PHOTO_URL, alt="启用滚轮缩放", preview={"wheel": True}),
            dac.Image(width=160, src=IMAGE_URL, alt="禁用滚轮缩放", preview={"wheel": False}),
        ],
        gap="medium",
        wrap=True,
    )


def controlled_preview():
    return dac.Flex(
        [
            dac.Button("预览图片", id="image-controlled-button", type="primary"),
            dac.Image(
                id="image-controlled",
                width=200,
                src=PHOTO_URL,
                alt="受控预览图片",
                open=False,
                style={"display": "none"},
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def mask():
    return dac.Flex(
        [
            dac.Image(
                width=120,
                src=PHOTO_URL,
                alt="模糊遮罩",
                preview={"mask": {"blur": True}},
            ),
            dac.Image(
                width=120,
                src=IMAGE_URL,
                alt="半透明遮罩",
                preview={"mask": "半透明遮罩"},
            ),
            dac.Image(
                width=120,
                src=IMAGE_URL,
                alt="无遮罩",
                preview={"mask": False},
            ),
        ],
        gap="medium",
        wrap=True,
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Image(
                width=160,
                src=PHOTO_URL,
                alt="对象样式",
                classNames={"root": "rounded-lg overflow-hidden"},
                styles={"image": {"borderRadius": 4}},
            ),
            dac.Image(
                width=160,
                src=PHOTO_URL,
                alt="函数样式",
                preview={"open": False},
                styles={"function": "image.semanticStyles"},
            ),
        ],
        gap="medium",
        wrap=True,
    )


def dash_state():
    return dac.Flex(
        [
            dac.Image(
                id="image-state",
                width=160,
                src=PHOTO_URL,
                alt="Dash 状态图片",
                open=False,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "open=False\nn_load=0\nn_error=0",
                            id="image-state-output",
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
        align="start",
    )


IMAGE_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.image = dacfuncs.image || {};

dacfuncs.image.semanticStyles = function (info) {
    if (info && info.props && info.props.preview) {
        return {
            root: {
                border: "2px solid var(--ant-color-primary)",
                borderRadius: 8,
                padding: 4,
                transition: "all 0.3s ease"
            },
            image: {
                borderRadius: 4,
                filter: "grayscale(50%)"
            }
        };
    }
    return {};
};
"""

GALLERY_CALLBACK = """
@app.callback(
    Output("image-gallery", "open"),
    Input("image-gallery-open", "n_clicks"),
    prevent_initial_call=True,
)
def open_image_gallery(_):
    return True


@app.callback(
    Output("image-gallery-state", "code"),
    Input("image-gallery", "open"),
    Input("image-gallery", "current"),
)
def show_image_gallery_state(opened, current):
    return f"open={opened}\\ncurrent={current}"
"""

CONTROLLED_CALLBACK = """
@app.callback(
    Output("image-controlled", "open"),
    Input("image-controlled-button", "n_clicks"),
    prevent_initial_call=True,
)
def open_image_preview(_):
    return True
"""

STATE_CALLBACK = """
@app.callback(
    Output("image-state-output", "code"),
    Input("image-state", "open"),
    Input("image-state", "n_load"),
    Input("image-state", "n_error"),
)
def show_image_state(opened, n_load, n_error):
    return f"open={opened}\\nn_load={n_load or 0}\\nn_error={n_error or 0}"
"""

DEMOS = (
    DemoSpec("image-basic", "image", "基本用法", "展示一张可预览的图片。", basic),
    DemoSpec("image-placeholder", "image", "渐进加载", "使用低清图或进度动画作为加载占位。", placeholder),
    DemoSpec("image-fallback", "image", "容错处理", "图片加载失败时显示备用图片。", fallback),
    DemoSpec("image-preview-group", "image", "多张图片预览", "使用 ImagePreviewGroup 浏览一组图片。", preview_group),
    DemoSpec(
        "image-gallery",
        "image",
        "相册模式",
        "受控打开预览组并同步当前图片索引。",
        gallery,
        python_callback=GALLERY_CALLBACK,
        source="dash",
    ),
    DemoSpec("image-preview-src", "image", "自定义预览图片", "缩略图与预览图可以使用不同地址。", custom_preview_src),
    DemoSpec(
        "image-preview-wheel",
        "image",
        "滚轮缩放",
        "通过 preview.wheel 控制图片预览是否响应鼠标滚轮缩放。",
        wheel_zoom,
    ),
    DemoSpec(
        "image-controlled-preview",
        "image",
        "受控的预览",
        "通过 Dash 回调控制预览层开关。",
        controlled_preview,
        python_callback=CONTROLLED_CALLBACK,
        source="dash",
    ),
    DemoSpec("image-mask", "image", "预览遮罩", "配置模糊、普通与关闭遮罩的预览效果。", mask),
    DemoSpec(
        "image-style-class",
        "image",
        "自定义语义结构的样式和类",
        "通过 classNames 与 styles 定制语义结构。",
        semantic_style,
        javascript=IMAGE_JS,
    ),
    DemoSpec(
        "image-dash-state",
        "image",
        "Dash 状态回调",
        "观察预览开关以及图片加载和错误次数。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("image-gallery", "open"),
        Input("image-gallery-open", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_image_gallery(_):
        return True

    @app.callback(
        Output("image-gallery-state", "code"),
        inputs={
            "opened": Input("image-gallery", "open"),
            "current": Input("image-gallery", "current"),
        },
    )
    def show_image_gallery_state(opened, current):
        return f"open={opened}\ncurrent={current}"

    @app.callback(
        Output("image-controlled", "open"),
        Input("image-controlled-button", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_image_preview(_):
        return True

    @app.callback(
        Output("image-state-output", "code"),
        inputs={
            "opened": Input("image-state", "open"),
            "n_load": Input("image-state", "n_load"),
            "n_error": Input("image-state", "n_error"),
        },
    )
    def show_image_state(opened, n_load, n_error):
        return f"open={opened}\nn_load={n_load or 0}\nn_error={n_error or 0}"
