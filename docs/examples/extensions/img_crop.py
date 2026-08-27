from __future__ import annotations

import json
from importlib import import_module
from typing import Any, cast

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

SAMPLE_IMAGE = "https://zos.alipayobjects.com/rmsportal/jkjgkEfvpUPVyRjUImniVslZfWPnJuuZ.png"
IMG_CROP_UPLOAD_ROUTE = "examples/img-crop/upload"
IMG_CROP_UPLOAD_ACTION = f"/{IMG_CROP_UPLOAD_ROUTE}"
IMG_CROP_UPLOAD_IDS = (
    "img-crop-basic-upload",
    "img-crop-square-upload",
    "img-crop-round-upload",
    "img-crop-controls-upload",
    "img-crop-modal-upload",
)
FILE_LIST = [
    {
        "uid": "-1",
        "name": "image.png",
        "status": "done",
        "url": SAMPLE_IMAGE,
        "thumbUrl": SAMPLE_IMAGE,
    }
]


def _upload(component_id: str):
    return dac.Upload(
        "+ 上传",
        id=component_id,
        accept="image/*",
        listType="picture-card",
        fileList=FILE_LIST,
        maxCount=5,
        action=IMG_CROP_UPLOAD_ACTION,
    )


def _preview(component_id: str):
    return dac.Image(
        id=f"{component_id}-preview",
        src="",
        open=False,
        preview=True,
        styles={"root": {"display": "none"}},
    )


def _raise_for_upload_failure(changed_file):
    if not isinstance(changed_file, dict) or changed_file.get("status") != "error":
        return

    response = changed_file.get("response")
    if isinstance(response, dict):
        detail = response.get("message") or response.get("detail")
        if not detail:
            detail = json.dumps(response, ensure_ascii=False)
    elif response is None:
        detail = "上传接口返回错误"
    else:
        detail = str(response).strip() or "上传接口返回错误"

    name = changed_file.get("name") or "未命名文件"
    raise RuntimeError(f"文件 {name} 上传失败：{detail}")


def basic():
    component_id = "img-crop-basic-upload"
    return html.Div(
        [
            dac.ImgCrop(_upload(component_id), rotationSlider=True),
            _preview(component_id),
        ]
    )


def crop_shape():
    return dac.Flex(
        [
            html.Div(
                [
                    dac.ImgCrop(
                        _upload("img-crop-square-upload"),
                        aspect=16 / 9,
                        showGrid=True,
                    ),
                    _preview("img-crop-square-upload"),
                ]
            ),
            html.Div(
                [
                    dac.ImgCrop(
                        _upload("img-crop-round-upload"),
                        cropShape="round",
                        showGrid=True,
                    ),
                    _preview("img-crop-round-upload"),
                ]
            ),
        ],
        gap="large",
        wrap=True,
    )


def controls():
    component_id = "img-crop-controls-upload"
    return html.Div(
        [
            dac.ImgCrop(
                _upload(component_id),
                zoomSlider=True,
                rotationSlider=True,
                aspectSlider=True,
                showReset=True,
                minZoom=1,
                maxZoom=4,
                minAspect=0.5,
                maxAspect=2,
            ),
            _preview(component_id),
        ]
    )


def modal_config():
    return dac.Flex(
        [
            dac.ImgCrop(
                _upload("img-crop-modal-upload"),
                id="img-crop-modal",
                modalTitle="裁切上传图片",
                modalWidth=560,
                modalOk="使用裁切结果",
                modalCancel="取消",
                rotationSlider=True,
            ),
            _preview("img-crop-modal-upload"),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "确认次数：0\n取消次数：0",
                            id="img-crop-modal-state",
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
        gap="middle",
        align="start",
    )


PREVIEW_AND_ERROR_CALLBACK = """
@app.callback(
    Output("img-crop-basic-upload-preview", "src"),
    Output("img-crop-basic-upload-preview", "open"),
    Input("img-crop-basic-upload", "previewedFile"),
    prevent_initial_call=True,
)
def preview_cropped_image(file):
    preview_src = (file or {}).get("thumbUrl") or (file or {}).get("url")
    return preview_src or "", bool(preview_src)

@app.callback(
    Input("img-crop-basic-upload", "changedFile"),
    prevent_initial_call=True,
)
def report_img_crop_upload_failure(changed_file):
    if (changed_file or {}).get("status") == "error":
        response = changed_file.get("response") or "上传接口返回错误"
        raise RuntimeError(f"文件 {changed_file.get('name')} 上传失败：{response}")

# 文档应用的 Dash(on_error=...) 使用 set_props 返回 dac.Message(type="error")。
"""

MODAL_CALLBACK = """
@app.callback(
    Output("img-crop-modal-state", "code"),
    Input("img-crop-modal", "n_modal_ok"),
    Input("img-crop-modal", "n_modal_cancel"),
)
def show_crop_modal_events(ok_count, cancel_count):
    return f"确认次数：{ok_count or 0}\\n取消次数：{cancel_count or 0}"
"""


DEMOS = (
    DemoSpec(
        "img-crop-basic",
        "img-crop",
        "基本用法",
        "选择图片后先打开裁切弹窗，再将裁切结果交给 Upload",
        basic,
        python_callback=PREVIEW_AND_ERROR_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "img-crop-shape",
        "img-crop",
        "裁切比例与形状",
        "设置固定宽高比、圆形裁切区域和九宫格辅助线",
        crop_shape,
        wide=True,
    ),
    DemoSpec(
        "img-crop-controls",
        "img-crop",
        "裁切控制器",
        "启用缩放、旋转、宽高比和重置控制器",
        controls,
    ),
    DemoSpec(
        "img-crop-modal",
        "img-crop",
        "弹窗与 Dash 事件",
        "自定义弹窗文案，并通过计数属性监听确认和取消操作",
        modal_config,
        python_callback=MODAL_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    backend = app.backend.server_type
    upload_file: Any

    if backend == "quart":
        request = import_module("quart").request

        async def quart_upload_file():
            files = (await cast(Any, request.files)).getlist("file")
            return {
                "success": True,
                "files": [{"name": file.filename, "size": file.content_length} for file in files],
            }

        upload_file = quart_upload_file
    else:
        from flask import request

        def flask_upload_file():
            files = request.files.getlist("file")
            return {
                "success": True,
                "files": [{"name": file.filename, "size": file.content_length} for file in files],
            }

        upload_file = flask_upload_file

    app.backend.add_url_rule(
        IMG_CROP_UPLOAD_ACTION,
        view_func=upload_file,
        endpoint=IMG_CROP_UPLOAD_ROUTE,
        methods=["POST"],
    )

    def report_upload_failure(changed_file):
        _raise_for_upload_failure(changed_file)

    for component_id in IMG_CROP_UPLOAD_IDS:
        app.callback(
            Input(component_id, "changedFile"),
            prevent_initial_call=True,
        )(report_upload_failure)

        app.callback(
            Output(f"{component_id}-preview", "src"),
            Output(f"{component_id}-preview", "open"),
            Input(component_id, "previewedFile"),
            prevent_initial_call=True,
        )(
            lambda file: (
                (file or {}).get("thumbUrl") or (file or {}).get("url") or "",
                bool((file or {}).get("thumbUrl") or (file or {}).get("url")),
            )
        )

    @app.callback(
        Output("img-crop-modal-state", "code"),
        Input("img-crop-modal", "n_modal_ok"),
        Input("img-crop-modal", "n_modal_cancel"),
    )
    def show_crop_modal_events(ok_count, cancel_count):
        return f"确认次数：{ok_count or 0}\n取消次数：{cancel_count or 0}"
