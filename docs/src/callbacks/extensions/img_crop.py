"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json

from dash import Input, Output

IMG_CROP_UPLOAD_IDS = (
    "img-crop-basic-upload",
    "img-crop-square-upload",
    "img-crop-round-upload",
    "img-crop-controls-upload",
    "img-crop-modal-upload",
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


def register_callbacks(app):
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
