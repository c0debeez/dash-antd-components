"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json
from typing import Any

from dash import Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ...utils.i18n import localize_component, normalize_locale

UPLOAD_COMPONENT_IDS = (
    "upload-avatar-card",
    "upload-avatar-circle",
    "upload-default-file-list-target",
    "upload-picture-circle",
    "upload-drag-target",
    "upload-directory-target",
    "upload-file-type-png-target",
    "upload-file-type-object-target",
    "upload-custom-preview-target",
    "upload-picture-style-text-target",
    "upload-picture-style-picture-target",
    "upload-picture-style-card-target",
    "upload-controlled",
    "upload-custom-list-target",
    "upload-pastable-target",
    "upload-max-count-one-target",
    "upload-max-count-three-target",
    "upload-progress-target",
    "upload-sortable-target",
    "upload-style-object-target",
    "upload-style-function-target",
    "upload-state",
)

AVATAR_CONTENT_TYPES = {"image/jpeg", "image/png"}
AVATAR_MAX_SIZE = 2 * 1024 * 1024


def avatar_validation_error(file):
    if not isinstance(file, dict):
        return None
    if file.get("type") not in AVATAR_CONTENT_TYPES:
        return "只能上传 JPG/PNG 文件"
    if (file.get("size") or 0) >= AVATAR_MAX_SIZE:
        return "图片必须小于 2MB"
    return None


def raise_for_upload_failure(changed_file):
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


def register_callbacks(app):  # noqa: C901
    def report_upload_failure(changed_file):
        raise_for_upload_failure(changed_file)

    for component_id in UPLOAD_COMPONENT_IDS:
        app.callback(
            Input(component_id, "changedFile"),
            prevent_initial_call=True,
        )(report_upload_failure)

    @app.callback(
        Output("upload-basic-message", "children"),
        Input("upload-basic-target", "changedFile"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def show_basic_upload_status(changed_file, locale):
        if not changed_file or changed_file.get("status") == "uploading":
            return no_update

        english = normalize_locale(locale) == "en-us"
        name = changed_file.get("name") or ("Unnamed file" if english else "未命名文件")
        if changed_file.get("status") == "done":
            message = f"File {name} uploaded successfully" if english else f"文件 {name} 上传成功"
            return dac.Message(message, type="success", key=changed_file.get("uid"))
        if changed_file.get("status") == "error":
            message = f"Failed to upload file {name}" if english else f"文件 {name} 上传失败"
            return dac.Message(message, type="error", key=changed_file.get("uid"))
        return no_update

    @app.callback(
        Output("upload-avatar-message", "children"),
        prevent_initial_call=True,
        inputs={
            "card_file": Input("upload-avatar-card", "changedFile"),
            "circle_file": Input("upload-avatar-circle", "changedFile"),
            "locale": State("locale", "data"),
        },
    )
    def update_avatar(card_file, circle_file, locale):
        file = card_file if ctx.triggered_id == "upload-avatar-card" else circle_file
        if not file:
            return no_update

        validation_error = avatar_validation_error(file)
        if validation_error:
            return dac.Message(localize_component(validation_error, locale), type="error", key=file.get("uid"))

        return no_update

    def avatar_trigger(loading=False, locale="zh-cn"):
        return html.Button(
            [
                dac.Icon(icon="loading-outlined" if loading else "plus-outlined"),
                html.Div(localize_component("上传", locale), style={"marginTop": 8}),
            ],
            type="button",
            style={"border": 0, "background": "none"},
        )

    def avatar_result(file, component_id, round_avatar=False, locale="zh-cn"):
        if not file:
            return no_update
        if file.get("status") == "uploading":
            return avatar_trigger(loading=True, locale=locale)
        preview_src = file.get("thumbUrl") or file.get("url")
        if file.get("status") != "done" or not preview_src:
            return no_update
        action_data: dict[str, Any] = {"data-dac-upload-action": "true"}
        return html.Div(
            [
                html.Img(
                    src=preview_src,
                    alt="avatar",
                    draggable="false",
                    style={"borderRadius": "50%" if round_avatar else 0},
                ),
                html.Div(
                    [
                        dac.Button(
                            icon=dac.Icon(icon="eye-outlined"),
                            id=f"{component_id}-preview-button",
                            type="text",
                        ),
                        dac.Button(
                            icon=dac.Icon(icon="delete-outlined"),
                            id=f"{component_id}-delete-button",
                            type="text",
                            danger=True,
                        ),
                    ],
                    className="dac-avatar-upload-actions",
                    **action_data,
                ),
            ],
            className="dac-avatar-upload-result",
        )

    def register_avatar_preview(component_id):
        @app.callback(
            Output(f"{component_id}-preview", "src"),
            Output(f"{component_id}-preview", "open"),
            prevent_initial_call=True,
            inputs={
                "n_clicks": Input(f"{component_id}-preview-button", "n_clicks", allow_optional=True),
                "file_list": State(component_id, "fileList"),
            },
        )
        def preview_avatar(n_clicks, file_list):
            if not n_clicks:
                return no_update, no_update
            file = (file_list or [{}])[-1]
            preview_src = file.get("thumbUrl") or file.get("url")
            return preview_src or "", bool(preview_src)

    register_avatar_preview("upload-avatar-card")
    register_avatar_preview("upload-avatar-circle")

    def register_avatar_state(component_id, round_avatar=False):
        @app.callback(
            Output(component_id, "children"),
            Output(component_id, "fileList"),
            prevent_initial_call=True,
            inputs={
                "file": Input(component_id, "changedFile"),
                "_": Input(f"{component_id}-delete-button", "n_clicks", allow_optional=True),
                "locale": State("locale", "data"),
            },
        )
        def update_avatar_state(file, _, locale):
            if ctx.triggered_id == f"{component_id}-delete-button":
                return avatar_trigger(locale=locale), []
            if file and (file.get("status") == "error" or avatar_validation_error(file)):
                return avatar_trigger(locale=locale), []
            return avatar_result(file, component_id, round_avatar, locale), no_update

    register_avatar_state("upload-avatar-card")
    register_avatar_state("upload-avatar-circle", round_avatar=True)

    @app.callback(
        Output("upload-picture-circle-preview", "src"),
        Output("upload-picture-circle-preview", "open"),
        Input("upload-picture-circle", "previewedFile"),
        prevent_initial_call=True,
    )
    def preview_picture_circle(file):
        preview_src = (file or {}).get("url") or (file or {}).get("thumbUrl")
        return preview_src or "", bool(preview_src)

    @app.callback(
        Output("upload-controlled", "fileList"),
        Input("upload-controlled", "fileList"),
        prevent_initial_call=True,
    )
    def limit_recent_files(file_list):
        return (file_list or [])[-2:]

    @app.callback(
        Output("upload-sortable-target", "fileList"),
        Input("upload-sortable-provider", "dragEvent"),
        State("upload-sortable-target", "fileList"),
        prevent_initial_call=True,
    )
    def reorder_upload_list(event, file_list):
        if not event or event.get("type") != "dragEnd" or event.get("canceled"):
            return no_update

        source = event.get("source") or {}
        source_uid = (source.get("data") or {}).get("uid", source.get("id"))
        target_index = source.get("index")
        reordered = list(file_list or [])
        source_index = next(
            (index for index, file in enumerate(reordered) if str(file.get("uid")) == str(source_uid)),
            None,
        )
        if source_index is None or not isinstance(target_index, int) or not (0 <= target_index < len(reordered)):
            return no_update

        reordered.insert(target_index, reordered.pop(source_index))
        return reordered

    @app.callback(
        Output("upload-state-output", "code"),
        inputs={
            "file_list": Input("upload-state", "fileList"),
            "changed_file": Input("upload-state", "changedFile"),
            "change_event": Input("upload-state", "changeEvent"),
            "preview_file": Input("upload-state", "previewedFile"),
            "download_file": Input("upload-state", "downloadFile"),
            "removed_file": Input("upload-state", "removedFile"),
            "drop_files": Input("upload-state", "dropFiles"),
        },
    )
    def show_upload_state(
        file_list,
        changed_file,
        change_event,
        preview_file,
        download_file,
        removed_file,
        drop_files,
    ):
        return json.dumps(
            {
                "fileList": file_list,
                "changedFile": changed_file,
                "changeEvent": change_event,
                "previewedFile": preview_file,
                "downloadFile": download_file,
                "removedFile": removed_file,
                "dropFiles": drop_files,
            },
            ensure_ascii=False,
            indent=2,
        )
