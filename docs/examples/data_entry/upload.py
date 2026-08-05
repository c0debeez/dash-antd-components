from __future__ import annotations

import asyncio
import json
import time

from dash import Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec

SERVER_UPLOAD_ROUTE = "examples/upload"
SERVER_UPLOAD_ACTION = f"/{SERVER_UPLOAD_ROUTE}"
UPLOAD_DELAY_SECONDS = 0.75
SAMPLE_IMAGE = "https://zos.alipayobjects.com/rmsportal/jkjgkEfvpUPVyRjUImniVslZfWPnJuuZ.png"

UPLOAD_COMPONENT_IDS = (
    "upload-basic-target",
    "upload-avatar-card",
    "upload-avatar-circle",
    "upload-server-route-target",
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

DEFAULT_FILE_LIST = [
    {
        "uid": "1",
        "name": "xxx.png",
        "status": "uploading",
        "url": "https://example.com/xxx.png",
        "percent": 33,
    },
    {
        "uid": "2",
        "name": "yyy.png",
        "status": "done",
        "url": "https://example.com/yyy.png",
    },
    {
        "uid": "3",
        "name": "zzz.png",
        "status": "error",
        "response": {"message": "Server Error 500"},
        "url": "https://example.com/zzz.png",
    },
]

PICTURE_FILE_LIST = [
    {
        "uid": "-1",
        "name": "image.png",
        "status": "done",
        "url": SAMPLE_IMAGE,
        "thumbUrl": SAMPLE_IMAGE,
    },
    {
        "uid": "-2",
        "name": "image.png",
        "status": "uploading",
        "percent": 50,
        "url": SAMPLE_IMAGE,
        "thumbUrl": SAMPLE_IMAGE,
    },
    {
        "uid": "-3",
        "name": "image.png",
        "status": "error",
    },
]

SORTABLE_FILE_LIST = [
    {
        "uid": f"-{index}",
        "name": f"image{index}.png",
        "status": "done",
        "url": SAMPLE_IMAGE,
    }
    for index in range(1, 5)
] + [{"uid": "-5", "name": "image.png", "status": "error"}]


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
    return dac.Upload(
        dac.Button("点击上传", icon=dac.Icon(icon="UploadOutlined")),
        id="upload-basic-target",
        name="file",
        action=SERVER_UPLOAD_ACTION,
        headers={"authorization": "authorization-text"},
    )


def avatar():
    return html.Div(
        [
            dac.Message(id="upload-avatar-message", type="error"),
            dac.Flex(
                [
                    html.Div(
                        [
                            dac.ImgCrop(
                                dac.Upload(
                                    html.Button(
                                        [
                                            dac.Icon(icon="PlusOutlined"),
                                            html.Div("上传", style={"marginTop": 8}),
                                        ],
                                        type="button",
                                        style={"border": 0, "background": "none"},
                                    ),
                                    id="upload-avatar-card",
                                    name="avatar",
                                    listType="picture-card",
                                    className="avatar-uploader",
                                    showUploadList=False,
                                    action=SERVER_UPLOAD_ACTION,
                                    accept="image/jpeg,image/png",
                                    beforeUpload={"function": "upload.avatarBeforeUpload"},
                                    maxCount=1,
                                ),
                                aspect=1,
                                cropShape="rect",
                                rotationSlider=True,
                            ),
                            dac.Image(
                                id="upload-avatar-card-preview",
                                src="",
                                open=False,
                                preview=True,
                                styles={"root": {"display": "none"}},
                            ),
                        ],
                        id="upload-avatar-card-container",
                    ),
                    html.Div(
                        [
                            dac.ImgCrop(
                                dac.Upload(
                                    html.Button(
                                        [
                                            dac.Icon(icon="PlusOutlined"),
                                            html.Div("上传", style={"marginTop": 8}),
                                        ],
                                        type="button",
                                        style={"border": 0, "background": "none"},
                                    ),
                                    id="upload-avatar-circle",
                                    name="avatar",
                                    listType="picture-circle",
                                    className="avatar-uploader",
                                    showUploadList=False,
                                    action=SERVER_UPLOAD_ACTION,
                                    accept="image/jpeg,image/png",
                                    beforeUpload={"function": "upload.avatarBeforeUpload"},
                                    maxCount=1,
                                ),
                                aspect=1,
                                cropShape="round",
                                rotationSlider=True,
                            ),
                            dac.Image(
                                id="upload-avatar-circle-preview",
                                src="",
                                open=False,
                                preview=True,
                                styles={"root": {"display": "none"}},
                            ),
                        ],
                        id="upload-avatar-circle-container",
                    ),
                ],
                gap="medium",
                wrap=True,
            ),
        ]
    )


def server_upload():
    return dac.Upload(
        dac.Button("上传到 Dash 服务端", icon=dac.Icon(icon="UploadOutlined")),
        id="upload-server-route-target",
        name="file",
        action=SERVER_UPLOAD_ACTION,
        multiple=True,
    )


def default_file_list():
    return dac.Upload(
        dac.Button("上传", icon=dac.Icon(icon="UploadOutlined")),
        id="upload-default-file-list-target",
        action=SERVER_UPLOAD_ACTION,
        defaultFileList=DEFAULT_FILE_LIST,
    )


def picture_circle():
    return html.Div(
        [
            dac.Upload(
                html.Button(
                    [dac.Icon(icon="PlusOutlined"), html.Div("上传", style={"marginTop": 8})],
                    type="button",
                    style={"border": 0, "background": "none"},
                ),
                id="upload-picture-circle",
                action=SERVER_UPLOAD_ACTION,
                listType="picture-circle",
                fileList=PICTURE_FILE_LIST,
                maxCount=8,
            ),
            dac.Image(
                id="upload-picture-circle-preview",
                src="",
                open=False,
                preview=True,
                styles={"root": {"display": "none"}},
            ),
        ]
    )


def drag():
    return dac.UploadDragger(
        [
            html.P(dac.Icon(icon="InboxOutlined"), className="ant-upload-drag-icon"),
            html.P("点击或拖拽文件到此区域上传", className="ant-upload-text"),
            html.P(
                "支持单个或批量上传。请勿上传公司数据或其他敏感文件。",
                className="ant-upload-hint",
            ),
        ],
        id="upload-drag-target",
        name="file",
        action=SERVER_UPLOAD_ACTION,
        multiple=True,
    )


def directory():
    return dac.Upload(
        dac.Button("上传文件夹", icon=dac.Icon(icon="UploadOutlined")),
        id="upload-directory-target",
        action=SERVER_UPLOAD_ACTION,
        directory=True,
    )


def file_type():
    return dac.Space(
        [
            dac.Upload(
                dac.Button("仅上传 PNG", icon=dac.Icon(icon="UploadOutlined")),
                id="upload-file-type-png-target",
                action=SERVER_UPLOAD_ACTION,
                accept=".png,image/png",
                beforeUpload={"function": "upload.pngOnly"},
            ),
            dac.Upload(
                dac.Button("使用 AcceptObject", icon=dac.Icon(icon="UploadOutlined")),
                id="upload-file-type-object-target",
                action=SERVER_UPLOAD_ACTION,
                accept={"format": ".png,image/png", "filter": "native"},
            ),
        ],
        wrap=True,
    )


def custom_preview():
    return dac.Upload(
        dac.Button("自定义预览", icon=dac.Icon(icon="UploadOutlined")),
        id="upload-custom-preview-target",
        action=SERVER_UPLOAD_ACTION,
        listType="picture",
        defaultFileList=PICTURE_FILE_LIST[:1],
        previewFile={"function": "upload.previewFile"},
    )


def picture_style():
    return dac.Flex(
        [
            dac.Upload(
                dac.Button("文本列表", icon=dac.Icon(icon="UploadOutlined")),
                id="upload-picture-style-text-target",
                action=SERVER_UPLOAD_ACTION,
                listType="text",
                defaultFileList=DEFAULT_FILE_LIST,
            ),
            dac.Upload(
                dac.Button("图片列表", icon=dac.Icon(icon="UploadOutlined")),
                id="upload-picture-style-picture-target",
                action=SERVER_UPLOAD_ACTION,
                listType="picture",
                defaultFileList=PICTURE_FILE_LIST,
            ),
            dac.Upload(
                html.Button(
                    [dac.Icon(icon="PlusOutlined"), html.Div("上传", style={"marginTop": 8})],
                    type="button",
                    style={"border": 0, "background": "none"},
                ),
                id="upload-picture-style-card-target",
                action=SERVER_UPLOAD_ACTION,
                listType="picture-card",
                defaultFileList=PICTURE_FILE_LIST,
            ),
        ],
        vertical=True,
        gap="large",
    )


def controlled_file_list():
    return dac.Upload(
        dac.Button("点击上传", icon=dac.Icon(icon="UploadOutlined")),
        id="upload-controlled",
        action=SERVER_UPLOAD_ACTION,
        fileList=DEFAULT_FILE_LIST[1:],
        multiple=True,
    )


def sortable_file_list():
    return dac.DragDropProvider(
        dac.Upload(
            dac.Button("点击上传", icon=dac.Icon(icon="UploadOutlined")),
            id="upload-sortable-target",
            action=SERVER_UPLOAD_ACTION,
            fileList=SORTABLE_FILE_LIST,
            itemRender={"function": "upload.sortableItem"},
        ),
        id="upload-sortable-provider",
        eventTypes=["dragEnd"],
        pointerActivationDistance=10,
    )


def custom_upload_list():
    files = [{**file, "size": 1234567, "status": "done"} for file in DEFAULT_FILE_LIST]
    return dac.Upload(
        dac.Button("上传", icon=dac.Icon(icon="UploadOutlined")),
        id="upload-custom-list-target",
        action=SERVER_UPLOAD_ACTION,
        defaultFileList=files,
        showUploadList={
            "extra": {"function": "upload.fileSizeExtra"},
            "showDownloadIcon": True,
            "downloadIcon": "下载",
            "showRemoveIcon": True,
            "removeIcon": "移除",
        },
    )


def pastable():
    return dac.Upload(
        dac.Button("粘贴或点击上传", icon=dac.Icon(icon="UploadOutlined")),
        id="upload-pastable-target",
        action=SERVER_UPLOAD_ACTION,
        pastable=True,
    )


def max_count():
    return dac.Flex(
        [
            dac.Upload(
                dac.Button("上传（最多 1 个）", icon=dac.Icon(icon="UploadOutlined")),
                id="upload-max-count-one-target",
                action=SERVER_UPLOAD_ACTION,
                maxCount=1,
                defaultFileList=DEFAULT_FILE_LIST[:1],
            ),
            dac.Upload(
                dac.Button("上传（最多 3 个）", icon=dac.Icon(icon="UploadOutlined")),
                id="upload-max-count-three-target",
                action=SERVER_UPLOAD_ACTION,
                maxCount=3,
                multiple=True,
                defaultFileList=DEFAULT_FILE_LIST[:2],
            ),
        ],
        vertical=True,
        gap="medium",
    )


def progress():
    return dac.Upload(
        dac.Button("点击上传", icon=dac.Icon(icon="UploadOutlined")),
        id="upload-progress-target",
        name="file",
        action=SERVER_UPLOAD_ACTION,
        headers={"authorization": "authorization-text"},
        progress={
            "strokeColor": {"0%": "#108ee9", "100%": "#87d068"},
            "strokeWidth": 3,
            "format": {"function": "upload.progressFormat"},
        },
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Upload(
                dac.Button("对象样式", icon=dac.Icon(icon="UploadOutlined")),
                id="upload-style-object-target",
                action=SERVER_UPLOAD_ACTION,
                defaultFileList=DEFAULT_FILE_LIST,
                styles={
                    "item": {
                        "borderRadius": 2,
                        "backgroundColor": "var(--ant-color-fill-tertiary)",
                        "height": 30,
                    },
                    "trigger": {
                        "backgroundColor": "var(--ant-color-fill-secondary)",
                        "padding": 8,
                        "borderRadius": 4,
                    },
                },
            ),
            dac.Upload(
                dac.Button("函数样式", icon=dac.Icon(icon="UploadOutlined")),
                id="upload-style-function-target",
                action=SERVER_UPLOAD_ACTION,
                defaultFileList=DEFAULT_FILE_LIST,
                multiple=True,
                styles={"function": "upload.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="large",
    )


def dash_state():
    return dac.Flex(
        [
            dac.UploadDragger(
                [
                    html.P(dac.Icon(icon="InboxOutlined"), className="ant-upload-drag-icon"),
                    html.P("选择、拖入并操作文件", className="ant-upload-text"),
                ],
                id="upload-state",
                action=SERVER_UPLOAD_ACTION,
                multiple=True,
                fileList=[],
                persistence=True,
                persisted_props=["fileList"],
                persistence_type="memory",
                showUploadList={
                    "showPreviewIcon": True,
                    "showDownloadIcon": True,
                    "showRemoveIcon": True,
                },
            ),
            dac.Prism(
                id="upload-state-output",
                className="m-0 whitespace-pre-wrap rounded-sm bg-[var(--ant-color-fill-tertiary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
    )


UPLOAD_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};

dacfuncs.upload = dacfuncs.upload || {};

dacfuncs.upload.pngOnly = function (file) {
    return file && file.type === "image/png" ? true : "LIST_IGNORE";
};

dacfuncs.upload.avatarBeforeUpload = function (file) {
    var isJpgOrPng = file && (file.type === "image/jpeg" || file.type === "image/png");
    var isLt2M = file && file.size / 1024 / 1024 < 2;
    return Boolean(isJpgOrPng && isLt2M);
};

dacfuncs.upload.previewFile = function () {
    return Promise.resolve(
        "data:image/svg+xml;charset=UTF-8," +
        encodeURIComponent(
            '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="120">' +
            '<rect width="100%" height="100%" fill="#1677ff"/>' +
            '<text x="50%" y="50%" fill="white" text-anchor="middle" dominant-baseline="middle">Preview</text>' +
            '</svg>'
        )
    );
};

dacfuncs.upload.fileSizeExtra = function (file) {
    var size = file && file.size ? file.size : 0;
    return "(" + (size / 1024 / 1024).toFixed(2) + "MB)";
};

dacfuncs.upload.progressFormat = function (percent) {
    if (typeof percent !== "number") {
        return "";
    }
    return percent ? Number.parseFloat(percent.toFixed(2)) + "%" : percent;
};

dacfuncs.upload.sortableItem = function (originNode, file, fileList) {
    var index = Array.isArray(fileList)
        ? fileList.findIndex(function (item) { return item && item.uid === file.uid; })
        : 0;
    return React.createElement(
        window.dash_antd_components.Sortable,
        {
            sortableId: file.uid,
            index: Math.max(index, 0),
            group: "upload-file-list",
            data: { uid: file.uid },
            style: { cursor: "move" }
        },
        originNode
    );
};

dacfuncs.upload.semanticStyles = function (info) {
    if (!info || !info.props || !info.props.multiple) {
        return {};
    }
    return {
        root: { border: "1px solid var(--ant-color-primary)", borderRadius: 6, padding: 12 },
        item: {
            borderRadius: 2,
            backgroundColor: "var(--ant-color-fill-tertiary)",
            height: 30
        },
        trigger: {
            backgroundColor: "var(--ant-color-primary-bg)",
            padding: 8,
            borderRadius: 4
        }
    };
};
"""

CONTROLLED_CALLBACK = """
@app.callback(
    Output("upload-controlled", "fileList"),
    Input("upload-controlled", "fileList"),
    prevent_initial_call=True,
)
def limit_recent_files(file_list):
    return (file_list or [])[-2:]
"""

SORTABLE_CALLBACK = """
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
    source_index = source.get("initialIndex")
    target_index = source.get("index")
    if not isinstance(source_index, int) or not isinstance(target_index, int):
        return no_update

    reordered = list(file_list or [])
    if not (0 <= source_index < len(reordered) and 0 <= target_index < len(reordered)):
        return no_update

    reordered.insert(target_index, reordered.pop(source_index))
    return reordered
"""

AVATAR_CALLBACK = """
@app.callback(
    Output("upload-avatar-message", "content"),
    Output("upload-avatar-message", "n_messages"),
    Input("upload-avatar-card", "changedFile"),
    Input("upload-avatar-circle", "changedFile"),
    State("upload-avatar-message", "n_messages"),
    prevent_initial_call=True,
)
def update_avatar(card_file, circle_file, message_count):
    file = card_file if ctx.triggered_id == "upload-avatar-card" else circle_file
    if not file:
        return no_update, no_update

    if file.get("type") not in {"image/jpeg", "image/png"}:
        return "只能上传 JPG/PNG 文件", (message_count or 0) + 1
    if (file.get("size") or 0) >= 2 * 1024 * 1024:
        return "图片必须小于 2MB", (message_count or 0) + 1

    return no_update, no_update

@app.callback(
    Output("upload-avatar-card-preview", "src"),
    Output("upload-avatar-card-preview", "open"),
    Input("upload-avatar-card-preview-button", "n_clicks", allow_optional=True),
    State("upload-avatar-card", "fileList"),
    prevent_initial_call=True,
)
def preview_square_avatar(n_clicks, file_list):
    if not n_clicks:
        return no_update, no_update
    file = (file_list or [{}])[-1]
    preview_src = file.get("thumbUrl") or file.get("url")
    return preview_src or "", bool(preview_src)

@app.callback(
    Output("upload-avatar-circle-preview", "src"),
    Output("upload-avatar-circle-preview", "open"),
    Input("upload-avatar-circle-preview-button", "n_clicks", allow_optional=True),
    State("upload-avatar-circle", "fileList"),
    prevent_initial_call=True,
)
def preview_round_avatar(n_clicks, file_list):
    if not n_clicks:
        return no_update, no_update
    file = (file_list or [{}])[-1]
    preview_src = file.get("thumbUrl") or file.get("url")
    return preview_src or "", bool(preview_src)

@app.callback(
    Output("upload-avatar-card", "children"),
    Output("upload-avatar-card", "fileList"),
    Input("upload-avatar-card", "changedFile"),
    Input("upload-avatar-card-delete-button", "n_clicks", allow_optional=True),
    prevent_initial_call=True,
)
def update_square_avatar(file, _):
    if ctx.triggered_id == "upload-avatar-card-delete-button":
        return avatar_trigger(), []
    return avatar_result(file, "upload-avatar-card"), no_update

@app.callback(
    Output("upload-avatar-circle", "children"),
    Output("upload-avatar-circle", "fileList"),
    Input("upload-avatar-circle", "changedFile"),
    Input("upload-avatar-circle-delete-button", "n_clicks", allow_optional=True),
    prevent_initial_call=True,
)
def update_round_avatar(file, _):
    if ctx.triggered_id == "upload-avatar-circle-delete-button":
        return avatar_trigger(), []
    return avatar_result(file, "upload-avatar-circle", round_avatar=True), no_update

def avatar_trigger(loading=False):
    return html.Button(
        [
            dac.Icon(icon="LoadingOutlined" if loading else "PlusOutlined"),
            html.Div("上传", style={"marginTop": 8}),
        ],
        type="button",
        style={"border": 0, "background": "none"},
    )

def avatar_result(file, component_id, round_avatar=False):
    if not file:
        return no_update
    if file.get("status") == "uploading":
        return avatar_trigger(loading=True)
    preview_src = file.get("thumbUrl") or file.get("url")
    if file.get("status") != "done" or not preview_src:
        return no_update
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
                        icon=dac.Icon(icon="EyeOutlined"),
                        id=f"{component_id}-preview-button",
                        type="text",
                    ),
                    dac.Button(
                        icon=dac.Icon(icon="DeleteOutlined"),
                        id=f"{component_id}-delete-button",
                        type="text",
                        danger=True,
                    ),
                ],
                className="dac-avatar-upload-actions",
                **{"data-dac-upload-action": "true"},
            ),
        ],
        className="dac-avatar-upload-result",
    )
"""

PICTURE_CIRCLE_CALLBACK = """
@app.callback(
    Output("upload-picture-circle-preview", "src"),
    Output("upload-picture-circle-preview", "open"),
    Input("upload-picture-circle", "n_previews"),
    State("upload-picture-circle", "previewedFile"),
    prevent_initial_call=True,
)
def preview_picture_circle(_, file):
    preview_src = (file or {}).get("url") or (file or {}).get("thumbUrl")
    return preview_src or "", bool(preview_src)
"""

STATE_CALLBACK = """
@app.callback(
    Output("upload-state-output", "code"),
    Input("upload-state", "fileList"),
    Input("upload-state", "changedFile"),
    Input("upload-state", "changeEvent"),
    Input("upload-state", "previewedFile"),
    Input("upload-state", "downloadFile"),
    Input("upload-state", "removedFile"),
    Input("upload-state", "dropFiles"),
    Input("upload-state", "n_changes"),
    Input("upload-state", "n_previews"),
    Input("upload-state", "n_downloads"),
    Input("upload-state", "n_removes"),
    Input("upload-state", "n_drops"),
)
def show_upload_state(
    file_list,
    changed_file,
    change_event,
    preview_file,
    download_file,
    removed_file,
    drop_files,
    n_changes,
    n_previews,
    n_downloads,
    n_removes,
    n_drops,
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
            "counts": {
                "change": n_changes,
                "preview": n_previews,
                "download": n_downloads,
                "remove": n_removes,
                "drop": n_drops,
            },
        },
        ensure_ascii=False,
        indent=2,
    )
"""

DEMOS = (
    DemoSpec("upload-basic", "upload", "点击上传", "点击按钮打开文件选择框", basic),
    DemoSpec(
        "upload-avatar",
        "upload",
        "裁切并上传用户头像",
        "分别裁切方形和圆形头像，并支持预览与删除",
        avatar,
        python_callback=AVATAR_CALLBACK,
        javascript=UPLOAD_JS,
    ),
    DemoSpec(
        "upload-server-route",
        "upload",
        "跨后端服务端上传",
        "统一请求 /examples/upload，失败时由 Dash on_error 使用 Message 提示",
        server_upload,
        python_callback="""import asyncio
import time

UPLOAD_DELAY_SECONDS = 0.75
backend = app.backend.server_type

if backend == "fastapi":
    from fastapi import Request

    async def upload_file(request: Request):
        form = await request.form()
        files = form.getlist("file")
        await asyncio.sleep(UPLOAD_DELAY_SECONDS)
        return {
            "success": True,
            "files": [{"name": file.filename, "size": file.size} for file in files],
        }

    upload_file.__annotations__["request"] = Request
elif backend == "quart":
    from quart import request

    async def upload_file():
        files = (await request.files).getlist("file")
        await asyncio.sleep(UPLOAD_DELAY_SECONDS)
        return {
            "success": True,
            "files": [
                {"name": file.filename, "size": file.content_length} for file in files
            ],
        }
else:
    from flask import request

    def upload_file():
        files = request.files.getlist("file")
        time.sleep(UPLOAD_DELAY_SECONDS)
        return {
            "success": True,
            "files": [
                {"name": file.filename, "size": file.content_length} for file in files
            ],
        }

app.backend.add_url_rule(
    SERVER_UPLOAD_ACTION,
    view_func=upload_file,
    endpoint=SERVER_UPLOAD_ROUTE,
    methods=["POST"],
)

@app.callback(
    Input("upload-server-route-target", "changedFile"),
    prevent_initial_call=True,
)
def report_upload_failure(changed_file):
    if (changed_file or {}).get("status") == "error":
        response = changed_file.get("response") or "上传接口返回错误"
        raise RuntimeError(f"文件 {changed_file.get('name')} 上传失败：{response}")

# Dash(on_error=...) 中使用 set_props 返回 dac.Message(type="error")。""",
        source="dash",
    ),
    DemoSpec(
        "upload-default-file-list",
        "upload",
        "已上传的文件列表",
        "使用 defaultFileList 展示不同状态的初始文件",
        default_file_list,
    ),
    DemoSpec(
        "upload-picture-circle",
        "upload",
        "圆形照片墙",
        "使用 picture-circle 列表样式展示图片",
        picture_circle,
        python_callback=PICTURE_CIRCLE_CALLBACK,
    ),
    DemoSpec("upload-drag", "upload", "拖拽上传", "点击或拖入一个或多个文件", drag),
    DemoSpec(
        "upload-directory",
        "upload",
        "文件夹上传",
        "启用 directory 选择整个文件夹",
        directory,
    ),
    DemoSpec(
        "upload-file-type",
        "upload",
        "限制文件类型",
        "使用 accept 和 beforeUpload 限制为 PNG 文件",
        file_type,
        javascript=UPLOAD_JS,
    ),
    DemoSpec(
        "upload-custom-preview",
        "upload",
        "自定义预览",
        "使用命名浏览器函数生成自定义缩略图",
        custom_preview,
        javascript=UPLOAD_JS,
    ),
    DemoSpec(
        "upload-picture-style",
        "upload",
        "图片列表样式",
        "对比 text、picture 和 picture-card 列表",
        picture_style,
        wide=True,
    ),
    DemoSpec(
        "upload-controlled-file-list",
        "upload",
        "完全控制的上传列表",
        "通过 Dash 回调仅保留最近两个文件",
        controlled_file_list,
        python_callback=CONTROLLED_CALLBACK,
    ),
    DemoSpec(
        "upload-sortable-list",
        "upload",
        "上传列表拖拽排序",
        "使用 DndKit 拖拽上传列表项，并通过 Dash 回调更新 fileList 顺序",
        sortable_file_list,
        python_callback=SORTABLE_CALLBACK,
        javascript=UPLOAD_JS,
        source="dash",
    ),
    DemoSpec(
        "upload-custom-list",
        "upload",
        "自定义交互图标和文件信息",
        "通过 showUploadList 定制附加信息和操作图标",
        custom_upload_list,
        javascript=UPLOAD_JS,
    ),
    DemoSpec(
        "upload-pastable",
        "upload",
        "粘贴上传",
        "从剪贴板粘贴文件或点击选择文件",
        pastable,
    ),
    DemoSpec("upload-max-count", "upload", "限制数量", "使用 maxCount 限制文件数量", max_count),
    DemoSpec(
        "upload-progress",
        "upload",
        "自定义进度条样式",
        "配置渐变色、宽度和格式化函数",
        progress,
        javascript=UPLOAD_JS,
    ),
    DemoSpec(
        "upload-style-class",
        "upload",
        "自定义语义结构的样式和类",
        "通过 styles 对象或函数定制上传区域和文件列表",
        semantic_style,
        javascript=UPLOAD_JS,
    ),
    DemoSpec(
        "upload-dash-state",
        "upload",
        "Dash 状态回调",
        "分别观察列表变化、预览、下载、移除和拖放事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
        wide=True,
    ),
)


def register_callbacks(app):  # noqa: C901
    backend = app.backend.server_type

    if backend == "fastapi":
        from fastapi import Request

        async def upload_file(request: Request):
            form = await request.form()
            files = form.getlist("file")
            await asyncio.sleep(UPLOAD_DELAY_SECONDS)
            return {
                "success": True,
                "files": [{"name": file.filename, "size": file.size} for file in files],
            }

        upload_file.__annotations__["request"] = Request

    elif backend == "quart":
        from quart import request

        async def upload_file():
            files = (await request.files).getlist("file")
            await asyncio.sleep(UPLOAD_DELAY_SECONDS)
            return {
                "success": True,
                "files": [{"name": file.filename, "size": file.content_length} for file in files],
            }

    else:
        from flask import request

        def upload_file():
            files = request.files.getlist("file")
            time.sleep(UPLOAD_DELAY_SECONDS)
            return {
                "success": True,
                "files": [{"name": file.filename, "size": file.content_length} for file in files],
            }

    app.backend.add_url_rule(
        SERVER_UPLOAD_ACTION,
        view_func=upload_file,
        endpoint=SERVER_UPLOAD_ROUTE,
        methods=["POST"],
    )

    def report_upload_failure(changed_file):
        _raise_for_upload_failure(changed_file)

    for component_id in UPLOAD_COMPONENT_IDS:
        app.callback(
            Input(component_id, "changedFile"),
            prevent_initial_call=True,
        )(report_upload_failure)

    @app.callback(
        Output("upload-avatar-message", "content"),
        Output("upload-avatar-message", "n_messages"),
        Input("upload-avatar-card", "changedFile"),
        Input("upload-avatar-circle", "changedFile"),
        State("upload-avatar-message", "n_messages"),
        prevent_initial_call=True,
    )
    def update_avatar(card_file, circle_file, message_count):
        file = card_file if ctx.triggered_id == "upload-avatar-card" else circle_file
        if not file:
            return no_update, no_update

        if file.get("type") not in {"image/jpeg", "image/png"}:
            return "只能上传 JPG/PNG 文件", (message_count or 0) + 1
        if (file.get("size") or 0) >= 2 * 1024 * 1024:
            return "图片必须小于 2MB", (message_count or 0) + 1

        return no_update, no_update

    def avatar_trigger(loading=False):
        return html.Button(
            [
                dac.Icon(icon="LoadingOutlined" if loading else "PlusOutlined"),
                html.Div("上传", style={"marginTop": 8}),
            ],
            type="button",
            style={"border": 0, "background": "none"},
        )

    def avatar_result(file, component_id, round_avatar=False):
        if not file:
            return no_update
        if file.get("status") == "uploading":
            return avatar_trigger(loading=True)
        preview_src = file.get("thumbUrl") or file.get("url")
        if file.get("status") != "done" or not preview_src:
            return no_update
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
                            icon=dac.Icon(icon="EyeOutlined"),
                            id=f"{component_id}-preview-button",
                            type="text",
                        ),
                        dac.Button(
                            icon=dac.Icon(icon="DeleteOutlined"),
                            id=f"{component_id}-delete-button",
                            type="text",
                            danger=True,
                        ),
                    ],
                    className="dac-avatar-upload-actions",
                    **{"data-dac-upload-action": "true"},
                ),
            ],
            className="dac-avatar-upload-result",
        )

    def register_avatar_preview(component_id):
        @app.callback(
            Output(f"{component_id}-preview", "src"),
            Output(f"{component_id}-preview", "open"),
            Input(f"{component_id}-preview-button", "n_clicks", allow_optional=True),
            State(component_id, "fileList"),
            prevent_initial_call=True,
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
            Input(component_id, "changedFile"),
            Input(f"{component_id}-delete-button", "n_clicks", allow_optional=True),
            prevent_initial_call=True,
        )
        def update_avatar_state(file, _):
            if ctx.triggered_id == f"{component_id}-delete-button":
                return avatar_trigger(), []
            return avatar_result(file, component_id, round_avatar), no_update

    register_avatar_state("upload-avatar-card")
    register_avatar_state("upload-avatar-circle", round_avatar=True)

    @app.callback(
        Output("upload-picture-circle-preview", "src"),
        Output("upload-picture-circle-preview", "open"),
        Input("upload-picture-circle", "n_previews"),
        State("upload-picture-circle", "previewedFile"),
        prevent_initial_call=True,
    )
    def preview_picture_circle(_, file):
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
        source_index = source.get("initialIndex")
        target_index = source.get("index")
        if not isinstance(source_index, int) or not isinstance(target_index, int):
            return no_update

        reordered = list(file_list or [])
        if not (0 <= source_index < len(reordered) and 0 <= target_index < len(reordered)):
            return no_update

        reordered.insert(target_index, reordered.pop(source_index))
        return reordered

    @app.callback(
        Output("upload-state-output", "code"),
        Input("upload-state", "fileList"),
        Input("upload-state", "changedFile"),
        Input("upload-state", "changeEvent"),
        Input("upload-state", "previewedFile"),
        Input("upload-state", "downloadFile"),
        Input("upload-state", "removedFile"),
        Input("upload-state", "dropFiles"),
        Input("upload-state", "n_changes"),
        Input("upload-state", "n_previews"),
        Input("upload-state", "n_downloads"),
        Input("upload-state", "n_removes"),
        Input("upload-state", "n_drops"),
    )
    def show_upload_state(
        file_list,
        changed_file,
        change_event,
        preview_file,
        download_file,
        removed_file,
        drop_files,
        n_changes,
        n_previews,
        n_downloads,
        n_removes,
        n_drops,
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
                "counts": {
                    "change": n_changes,
                    "preview": n_previews,
                    "download": n_downloads,
                    "remove": n_removes,
                    "drop": n_drops,
                },
            },
            ensure_ascii=False,
            indent=2,
        )
