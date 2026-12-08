from __future__ import annotations

import json

from dash import html

import dash_antd_components as dac

from ....callbacks.data_entry.upload import MANUAL_UPLOAD_CALLBACK, image_preview_source
from ...spec import DemoSpec

SERVER_UPLOAD_ACTION = "/api/upload"
SAMPLE_IMAGE = "https://zos.alipayobjects.com/rmsportal/jkjgkEfvpUPVyRjUImniVslZfWPnJuuZ.png"

UPLOAD_COMPONENT_IDS = (
    "upload-basic-target",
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


def basic():
    return html.Div(
        [
            dac.Fragment(id="upload-basic-message"),
            dac.Upload(
                dac.Button("点击上传", icon=dac.Icon(icon="upload-outlined")),
                id="upload-basic-target",
                action=SERVER_UPLOAD_ACTION,
                headers={"authorization": "authorization-text"},
            ),
        ]
    )


def avatar():
    return html.Div(
        [
            dac.Fragment(id="upload-avatar-message"),
            dac.Flex(
                [
                    html.Div(
                        [
                            dac.ImgCrop(
                                dac.Upload(
                                    html.Button(
                                        [
                                            dac.Icon(icon="plus-outlined"),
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
                                            dac.Icon(icon="plus-outlined"),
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


def default_file_list():
    return dac.Upload(
        dac.Button("上传", icon=dac.Icon(icon="upload-outlined")),
        id="upload-default-file-list-target",
        action=SERVER_UPLOAD_ACTION,
        defaultFileList=DEFAULT_FILE_LIST,
    )


def picture_circle():
    return html.Div(
        [
            dac.Upload(
                html.Button(
                    [dac.Icon(icon="plus-outlined"), html.Div("上传", style={"marginTop": 8})],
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
            html.P(dac.Icon(icon="inbox-outlined"), className="ant-upload-drag-icon"),
            html.P("点击或拖拽文件到此区域上传", className="ant-upload-text"),
            html.P(
                "支持单个或批量上传。请勿上传公司数据或其他敏感文件。",
                className="ant-upload-hint",
            ),
        ],
        id="upload-drag-target",
        action=SERVER_UPLOAD_ACTION,
        multiple=True,
    )


def directory():
    return dac.Upload(
        dac.Button("上传文件夹", icon=dac.Icon(icon="upload-outlined")),
        id="upload-directory-target",
        action=SERVER_UPLOAD_ACTION,
        directory=True,
    )


def file_type():
    return dac.Space(
        [
            dac.Upload(
                dac.Button("仅上传 PNG", icon=dac.Icon(icon="upload-outlined")),
                id="upload-file-type-png-target",
                action=SERVER_UPLOAD_ACTION,
                accept=".png,image/png",
                beforeUpload={"function": "upload.pngOnly"},
            ),
            dac.Upload(
                dac.Button("使用 AcceptObject", icon=dac.Icon(icon="upload-outlined")),
                id="upload-file-type-object-target",
                action=SERVER_UPLOAD_ACTION,
                accept={"format": ".png,image/png", "filter": "native"},
            ),
        ],
        wrap=True,
    )


def custom_preview():
    return dac.Upload(
        dac.Button("自定义预览", icon=dac.Icon(icon="upload-outlined")),
        id="upload-custom-preview-target",
        action=SERVER_UPLOAD_ACTION,
        listType="picture",
        defaultFileList=PICTURE_FILE_LIST[:1],
        accept="image/*",
        previewFile={"function": "dataEntryUpload.imageThumbnail"},
    )


def picture_style():
    return dac.Flex(
        [
            dac.Upload(
                dac.Button("文本列表", icon=dac.Icon(icon="upload-outlined")),
                id="upload-picture-style-text-target",
                action=SERVER_UPLOAD_ACTION,
                listType="text",
                defaultFileList=DEFAULT_FILE_LIST,
            ),
            dac.Upload(
                dac.Button("图片列表", icon=dac.Icon(icon="upload-outlined")),
                id="upload-picture-style-picture-target",
                action=SERVER_UPLOAD_ACTION,
                listType="picture",
                defaultFileList=PICTURE_FILE_LIST,
            ),
            dac.Upload(
                html.Button(
                    [dac.Icon(icon="plus-outlined"), html.Div("上传", style={"marginTop": 8})],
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


def photo_preview(id_):
    return dac.Modal(
        html.Img(id=f"{id_}-image", alt="图片预览", style={"width": "100%"}),
        id=f"{id_}-preview",
        title="图片预览",
        open=False,
        footer=None,
    )


def photo_wall():
    id_ = "upload-photo-wall-control"
    return html.Div(
        [
            dac.Upload(
                dac.Button("添加照片", icon=dac.Icon(icon="plus-outlined"), type="text"),
                id=id_,
                action=SERVER_UPLOAD_ACTION,
                listType="picture-card",
                fileList=[],
                accept="image/*",
                multiple=True,
            ),
            photo_preview(id_),
        ]
    )


def crop_list():
    id_ = "upload-crop-list-control"
    return html.Div(
        [
            dac.ImgCrop(
                dac.Upload(
                    dac.Button("添加照片", icon=dac.Icon(icon="plus-outlined"), type="text"),
                    id=id_,
                    action=SERVER_UPLOAD_ACTION,
                    listType="picture-card",
                    fileList=[],
                    accept="image/*",
                    multiple=True,
                ),
                rotationSlider=True,
                modalTitle="裁切图片",
            ),
            photo_preview(id_),
        ]
    )


def manual_upload():
    return html.Div(
        dac.Flex(
            [
                dac.Upload(
                    dac.Button("选择文件", icon=dac.Icon(icon="upload-outlined")),
                    id="upload-manual-queue",
                    multiple=True,
                    fileList=[],
                    beforeUpload={"function": "dataEntryUpload.queue"},
                ),
                dac.Button("开始上传", id="upload-manual-send", type="primary", disabled=True),
            ],
            vertical=True,
            align="flex-start",
            gap="small",
        ),
        id="upload-manual-host",
    )


def transform_upload():
    return dac.Upload(
        dac.Button("选择图片", icon=dac.Icon(icon="upload-outlined")),
        id="upload-transform-control",
        action=SERVER_UPLOAD_ACTION,
        accept="image/png,image/jpeg",
        listType="picture",
        beforeUpload={"function": "dataEntryUpload.watermark", "options": {"text": "示例水印"}},
    )


def simulated_oss():
    return dac.Upload(
        dac.Button("选择文件", icon=dac.Icon(icon="upload-outlined")),
        id="upload-oss-control",
        action=SERVER_UPLOAD_ACTION,
        name="file",
        customRequest={"function": "dataEntryUpload.mockOss"},
    )


def controlled_file_list():
    return dac.Upload(
        dac.Button("点击上传", icon=dac.Icon(icon="upload-outlined")),
        id="upload-controlled",
        action=SERVER_UPLOAD_ACTION,
        fileList=DEFAULT_FILE_LIST[1:],
        multiple=True,
    )


def sortable_file_list():
    return dac.DragDropProvider(
        dac.Upload(
            dac.Button("点击上传", icon=dac.Icon(icon="upload-outlined")),
            id="upload-sortable-target",
            action=SERVER_UPLOAD_ACTION,
            fileList=SORTABLE_FILE_LIST,
            itemRender={"function": "upload.sortableItem"},
        ),
        id="upload-sortable-provider",
        publishState=False,
    )


def custom_upload_list():
    files = [{**file, "size": 1234567, "status": "done"} for file in DEFAULT_FILE_LIST]
    return dac.Upload(
        dac.Button("上传", icon=dac.Icon(icon="upload-outlined")),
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
        dac.Button("粘贴或点击上传", icon=dac.Icon(icon="upload-outlined")),
        id="upload-pastable-target",
        action=SERVER_UPLOAD_ACTION,
        pastable=True,
    )


def max_count():
    return dac.Flex(
        [
            dac.Upload(
                dac.Button("上传（最多 1 个）", icon=dac.Icon(icon="upload-outlined")),
                id="upload-max-count-one-target",
                action=SERVER_UPLOAD_ACTION,
                maxCount=1,
                defaultFileList=DEFAULT_FILE_LIST[:1],
            ),
            dac.Upload(
                dac.Button("上传（最多 3 个）", icon=dac.Icon(icon="upload-outlined")),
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
        dac.Button("点击上传", icon=dac.Icon(icon="upload-outlined")),
        id="upload-progress-target",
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
                dac.Button("对象样式", icon=dac.Icon(icon="upload-outlined")),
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
                dac.Button("Python 样式", icon=dac.Icon(icon="upload-outlined")),
                id="upload-style-function-target",
                action=SERVER_UPLOAD_ACTION,
                defaultFileList=DEFAULT_FILE_LIST,
                multiple=True,
                styles={
                    "root": {"border": "1px solid var(--ant-color-primary)", "borderRadius": 6, "padding": 12},
                    "item": {"borderRadius": 2, "backgroundColor": "var(--ant-color-fill-tertiary)", "height": 30},
                    "trigger": {"backgroundColor": "var(--ant-color-primary-bg)", "padding": 8, "borderRadius": 4},
                },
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
                    html.P(dac.Icon(icon="inbox-outlined"), className="ant-upload-drag-icon"),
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
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            id="upload-state-output",
                            className="m-0 whitespace-pre-wrap rounded-sm bg-[var(--ant-color-fill-tertiary)] p-3",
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
            elementSelector: ".ant-upload-list-item-container",
            group: "upload-file-list",
            data: { uid: file.uid },
            publishState: false,
            dropAnimation: null,
            transition: { duration: 200, idle: false },
            style: { cursor: "move" }
        },
        originNode
    );
};


"""

PARITY_UPLOAD_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryUpload = dacfuncs.dataEntryUpload || {};
const queuedFiles = new WeakMap();

async function postUpload(action, body, signal) {
    const response = await fetch(action, {method: "POST", body, signal});
    if (!response.ok) throw new Error(`Upload HTTP ${response.status}`);
    const result = await response.json();
    if (!result.success) throw new Error("Upload failed");
    return result;
}

dacfuncs.dataEntryUpload.queue = function (fileOrList) {
    const host = document.getElementById("upload-manual-host");
    if (!host) return false;
    if (!queuedFiles.has(host)) queuedFiles.set(host, new Map());
    const files = queuedFiles.get(host);
    if (!Array.isArray(fileOrList)) {
        files.set(fileOrList.uid, fileOrList);
        return false;
    }
    const current = new Set(fileOrList.map(item => item.uid));
    for (const uid of files.keys()) if (!current.has(uid)) files.delete(uid);
    return Promise.all(fileOrList.map(async item => {
        if (item.status === "done") return item;
        const file = files.get(item.uid);
        if (!file) return {...item, status: "error"};
        const body = new FormData();
        body.append("file", file);
        try {
            const response = await postUpload("/api/upload", body);
            files.delete(item.uid);
            return {...item, status: "done", response};
        } catch (error) {
            return {...item, status: "error", response: error.message};
        }
    }));
};

dacfuncs.dataEntryUpload.watermark = function (file, options) {
    if (!["image/jpeg", "image/png"].includes(file.type)) return "LIST_IGNORE";
    return createImageBitmap(file).then(async image => {
        try {
        const canvas = document.createElement("canvas");
        canvas.width = image.width;
        canvas.height = image.height;
        const context = canvas.getContext("2d");
        context.drawImage(image, 0, 0);
        const height = Math.min(image.height, Math.max(18, Math.floor(image.height / 8)));
        context.fillStyle = "rgba(0,0,0,.55)";
        context.fillRect(0, image.height - height, image.width, height);
        context.fillStyle = "#fff";
        context.font = `${Math.floor(height * 0.65)}px sans-serif`;
        context.textBaseline = "middle";
        context.fillText(options.text, 4, image.height - height / 2, Math.max(1, image.width - 8));
        const blob = await new Promise(resolve => canvas.toBlob(resolve, "image/png"));
        if (!blob) return "LIST_IGNORE";
        return new File([blob], file.name.replace(/\\.[^.]+$/, "") + "-watermarked.png", {type: blob.type});
        } finally {
            image.close();
        }
    }, () => "LIST_IGNORE");
};

dacfuncs.dataEntryUpload.mockOss = function (request) {
    const controller = new AbortController();
    const timer = setTimeout(async () => {
        // A real application obtains these fields from its backend; these values are inert.
        const form = new FormData();
        const key = `demo/${request.file.name}`;
        form.append("key", key);
        form.append("policy", "DEMO_POLICY");
        form.append("signature", "DEMO_SIGNATURE");
        form.append(request.filename, request.file);
        try {
            const response = await postUpload(request.action, form, controller.signal);
            request.onSuccess({...response, key, simulated: true});
        } catch (error) {
            if (!controller.signal.aborted) request.onError(error);
        }
    }, 250);
    return {abort() { clearTimeout(timer); controller.abort(); }};
};

dacfuncs.dataEntryUpload.imageThumbnail = function (file) {
    return createImageBitmap(file).then(image => {
        try {
        const scale = Math.min(1, 160 / Math.max(image.width, image.height));
        const canvas = document.createElement("canvas");
        canvas.width = Math.max(1, Math.round(image.width * scale));
        canvas.height = Math.max(1, Math.round(image.height * scale));
        canvas.getContext("2d").drawImage(image, 0, 0, canvas.width, canvas.height);
        return canvas.toDataURL("image/png");
        } finally {
            image.close();
        }
    }, () => "");
};
"""

BASIC_CALLBACK = """
from fastapi import HTTPException, Request

@app.server.post("/api/upload")
async def upload_file(request: Request):
    form = await request.form()
    files = [file for _, file in form.multi_items() if hasattr(file, "filename")]
    if not files:
        raise HTTPException(status_code=400, detail="No upload file was provided.")
    return {
        "success": True,
        "files": [
            {
                "name": file.filename,
                "size": len(await file.read()),
                "contentType": file.content_type,
            }
            for file in files
        ],
    }

@app.callback(
    Output("upload-basic-message", "children"),
    Input("upload-basic-target", "changedFile"),
    prevent_initial_call=True,
)
def show_basic_upload_status(changed_file):
    if not changed_file or changed_file.get("status") == "uploading":
        return no_update

    name = changed_file.get("name") or "未命名文件"
    if changed_file.get("status") == "done":
        return dac.Message(f"文件 {name} 上传成功", type="success", key=changed_file.get("uid"))
    if changed_file.get("status") == "error":
        return dac.Message(f"文件 {name} 上传失败", type="error", key=changed_file.get("uid"))
    return no_update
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
app.clientside_callback(
    ClientsideFunction(namespace="docs", function_name="reorderUploadFiles"),
    Output("upload-sortable-target", "fileList"),
    Input("upload-sortable-provider", "dragEvent"),
    State("upload-sortable-target", "fileList"),
    prevent_initial_call=True,
)
"""
SORTABLE_JS = (
    UPLOAD_JS
    + """
// upload-drag-sorting.js
(function () {
    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.docs = window.dash_clientside.docs || {};

    window.dash_clientside.docs.reorderUploadFiles = function (event, fileList) {
        return window.dash_clientside.docs.reorderDragItems(
            event, fileList, file => String(file.uid)
        );
    };
})();
"""
)

AVATAR_CALLBACK = """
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

@app.callback(
    Output("upload-avatar-message", "children"),
    Input("upload-avatar-card", "changedFile"),
    Input("upload-avatar-circle", "changedFile"),
    prevent_initial_call=True,
)
def update_avatar(card_file, circle_file):
    file = card_file if ctx.triggered_id == "upload-avatar-card" else circle_file
    if not file:
        return no_update

    validation_error = avatar_validation_error(file)
    if validation_error:
        return dac.Message(validation_error, type="error", key=file.get("uid"))

    return no_update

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
    if file and (file.get("status") == "error" or avatar_validation_error(file)):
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
    if file and (file.get("status") == "error" or avatar_validation_error(file)):
        return avatar_trigger(), []
    return avatar_result(file, "upload-avatar-circle", round_avatar=True), no_update

def avatar_trigger(loading=False):
    return html.Button(
        [
            dac.Icon(icon="loading-outlined" if loading else "plus-outlined"),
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
    Input("upload-picture-circle", "previewedFile"),
    prevent_initial_call=True,
)
def preview_picture_circle(file):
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
"""

DEMOS = (
    DemoSpec(
        "upload-photo-wall",
        "upload",
        "照片墙",
        "使用受控照片列表上传、预览和移除图片。",
        photo_wall,
        python_callback=image_preview_source("upload-photo-wall-control"),
    ),
    DemoSpec(
        "upload-crop-list",
        "upload",
        "上传前裁切图片",
        "在照片列表中裁切并上传图片，保留和预览多张裁切结果。",
        crop_list,
        python_callback=image_preview_source("upload-crop-list-control"),
    ),
    DemoSpec(
        "upload-manual",
        "upload",
        "手动上传",
        "选中文件后先加入队列，点击开始上传才向站内接口发送文件。",
        manual_upload,
        javascript=PARITY_UPLOAD_JS,
        python_callback=MANUAL_UPLOAD_CALLBACK,
        python_preamble="from dash import Input, Output, State, html\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "upload-transform",
        "upload",
        "上传前转换文件",
        "在浏览器内添加水印并转成 PNG，然后上传转换后的文件。",
        transform_upload,
        javascript=PARITY_UPLOAD_JS,
    ),
    DemoSpec(
        "upload-oss",
        "upload",
        "阿里云 OSS（本地模拟）",
        "演示对象键和模拟签名字段的表单上传；只向站内接口发送，不使用真实凭据。",
        simulated_oss,
        javascript=PARITY_UPLOAD_JS,
    ),
    DemoSpec(
        "upload-basic",
        "upload",
        "点击上传",
        "点击选择文件并上传到 /api/upload；接口仅返回文件元数据且不落盘，完成后通过 Message 反馈结果",
        basic,
        python_callback=BASIC_CALLBACK,
    ),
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
        "在浏览器中根据所选图片生成缩略图。",
        custom_preview,
        javascript=PARITY_UPLOAD_JS,
    ),
    DemoSpec(
        "upload-picture-style",
        "upload",
        "图片列表样式",
        "对比 text、picture 和 picture-card 列表",
        picture_style,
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
        "使用 DndKit 拖拽上传列表项，并通过客户端回调更新 fileList 顺序",
        sortable_file_list,
        python_callback=SORTABLE_CALLBACK,
        javascript=SORTABLE_JS,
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
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "upload-dash-state",
        "upload",
        "Dash 状态回调",
        "分别观察列表变化、预览、下载、移除和拖放事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
