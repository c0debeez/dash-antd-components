from __future__ import annotations

import base64
import time
from io import BytesIO
from pathlib import Path

import pytest
from dash import Dash, Input, Output, State, ctx, html, no_update
from dash.development.base_component import Component
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
import docs.examples.data_entry.upload as upload_examples
from docs.examples.data_entry.upload import (
    DEMOS,
    SAMPLE_IMAGE,
    SERVER_UPLOAD_ACTION,
    UPLOAD_DELAY_SECONDS,
    UPLOAD_COMPONENT_IDS,
    UPLOAD_JS,
    _raise_for_upload_failure,
    register_callbacks,
)
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = ROOT / "docs" / "data-entry" / "upload.md"
UPLOAD_FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "Upload.tsx"
DRAGGER_FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "async" / "dataEntry" / "UploadDragger.tsx"

EXPECTED_DEMO_IDS = [
    "upload-basic",
    "upload-avatar",
    "upload-server-route",
    "upload-default-file-list",
    "upload-picture-circle",
    "upload-drag",
    "upload-directory",
    "upload-file-type",
    "upload-custom-preview",
    "upload-picture-style",
    "upload-controlled-file-list",
    "upload-sortable-list",
    "upload-custom-list",
    "upload-pastable",
    "upload-max-count",
    "upload-progress",
    "upload-style-class",
    "upload-dash-state",
]

EXTENDED_UPLOAD_PROPS = {
    "accept",
    "changedFile",
    "changeEvent",
    "downloadFile",
    "dropFiles",
    "n_downloads",
    "n_drops",
    "n_previews",
    "n_removes",
    "pastable",
    "previewedFile",
    "removedFile",
}
EXTENDED_DRAGGER_PROPS = {
    "changedFile",
    "downloadFile",
    "dropFiles",
    "n_downloads",
    "n_drops",
    "n_previews",
    "n_removes",
    "previewFile",
    "removedFile",
    "showUploadList",
}


def test_upload_page_covers_serializable_official_examples_and_dash_state():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")

    assert [demo.id for demo in DEMOS] == EXPECTED_DEMO_IDS
    assert [f"<!-- demo:{demo_id} -->" for demo_id in EXPECTED_DEMO_IDS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.upload.block-1 -->" in markdown
    assert "<!-- i18n:document.upload.block-2 -->" in markdown
    assert "<!-- api:Upload,UploadDragger -->" in markdown


def test_server_upload_uses_dash_backend_neutral_route_and_on_error():
    demo = next(demo for demo in DEMOS if demo.id == "upload-server-route")
    source = demo.python_source
    upload = demo.layout()

    assert upload.id == "upload-server-route-target"
    assert upload.action == SERVER_UPLOAD_ACTION
    assert demo.source == "dash"
    assert "app.backend.add_url_rule" in source
    assert 'backend == "fastapi"' in source
    assert 'backend == "quart"' in source
    assert 'upload_file.__annotations__["request"] = Request' in source
    assert "await asyncio.sleep(UPLOAD_DELAY_SECONDS)" in source
    assert "time.sleep(UPLOAD_DELAY_SECONDS)" in source
    assert "app.server.route" not in source
    assert 'Input("upload-server-route-target", "changedFile")' in source
    assert "Dash(on_error=...)" in source
    assert 'dac.Message(type="error")' in source
    assert "_upload_button" not in Path(demo.layout.__code__.co_filename).read_text(encoding="utf-8")


def test_all_upload_examples_use_the_shared_server_action_and_unique_ids():
    uploads = []
    for demo in DEMOS:
        layout = demo.layout()
        uploads.extend(
            component for component in (layout, *layout._traverse()) if isinstance(component, (dac.Upload, dac.UploadDragger))
        )

    assert len(uploads) == len(UPLOAD_COMPONENT_IDS)
    assert {upload.id for upload in uploads} == set(UPLOAD_COMPONENT_IDS)
    assert all(upload.action == SERVER_UPLOAD_ACTION for upload in uploads)


def test_custom_progress_matches_ant_design_example():
    demo = next(demo for demo in DEMOS if demo.id == "upload-progress")
    upload = demo.layout()

    assert upload.name == "file"
    assert upload.headers == {"authorization": "authorization-text"}
    assert getattr(upload, "defaultFileList", None) is None
    assert upload.progress == {
        "strokeColor": {"0%": "#108ee9", "100%": "#87d068"},
        "strokeWidth": 3,
        "format": {"function": "upload.progressFormat"},
    }
    assert "Number.parseFloat(percent.toFixed(2))" in UPLOAD_JS


def test_server_upload_route_accepts_multipart_files_with_flask_backend(monkeypatch):
    delays = []
    monkeypatch.setattr(upload_examples.time, "sleep", delays.append)
    app = Dash(__name__)
    app.layout = html.Div()
    register_callbacks(app)

    response = app.server.test_client().post(
        SERVER_UPLOAD_ACTION,
        data={"file": (BytesIO(b"upload content"), "demo.txt")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 200
    payload = response.get_json()
    assert payload["success"] is True
    assert payload["files"][0]["name"] == "demo.txt"
    assert delays == [UPLOAD_DELAY_SECONDS]


def test_basic_upload_shows_progress_before_completion(dash_duo, tmp_path):
    upload_path = tmp_path / "basic-upload.txt"
    upload_path.write_text("basic upload progress", encoding="utf-8")

    demo = next(demo for demo in DEMOS if demo.id == "upload-basic")
    app = Dash(__name__)
    app.enable_dev_tools(dev_tools_props_check=True)
    app.layout = dac.App(demo.layout(), component=False)

    @app.server.route(SERVER_UPLOAD_ACTION, methods=["POST"])
    def upload_file():
        time.sleep(0.75)
        return {"success": True}

    dash_duo.start_server(app)
    dash_duo.wait_for_element('#upload-basic-target[type="file"]', timeout=30).send_keys(str(upload_path))

    dash_duo.wait_for_element(".ant-upload-list-item-uploading", timeout=10)
    completed_item = dash_duo.wait_for_element(".ant-upload-list-item-done", timeout=30)
    assert "basic-upload.txt" in completed_item.text
    assert dash_duo.get_logs() == []


def test_avatar_upload_uses_independent_crop_shapes_and_upload_lists():
    demo = next(demo for demo in DEMOS if demo.id == "upload-avatar")
    layout = demo.layout()
    flex = layout.children[1]
    card_container, circle_container = flex.children
    card_crop, card_preview = card_container.children
    circle_crop, circle_preview = circle_container.children
    card = layout["upload-avatar-card"]
    circle = layout["upload-avatar-circle"]
    message = layout["upload-avatar-message"]

    assert isinstance(card_crop, dac.ImgCrop)
    assert isinstance(circle_crop, dac.ImgCrop)
    assert card_crop.children is card
    assert circle_crop.children is circle
    assert card_crop.aspect == circle_crop.aspect == 1
    assert card_crop.cropShape == "rect"
    assert circle_crop.cropShape == "round"
    assert card_crop.rotationSlider is True
    assert circle_crop.rotationSlider is True
    assert card.listType == "picture-card"
    assert circle.listType == "picture-circle"
    assert card.maxCount == circle.maxCount == 1
    assert card.showUploadList is False and circle.showUploadList is False
    assert card.accept == circle.accept == "image/jpeg,image/png"
    assert card.beforeUpload == circle.beforeUpload == {"function": "upload.avatarBeforeUpload"}
    assert card.action == circle.action == SERVER_UPLOAD_ACTION
    assert message.type == "error"
    assert card_preview.id == "upload-avatar-card-preview"
    assert circle_preview.id == "upload-avatar-circle-preview"
    assert card_container.id == "upload-avatar-card-container"
    assert circle_container.id == "upload-avatar-circle-container"
    assert card_preview.preview is True and circle_preview.preview is True
    assert 'Output("upload-avatar-card-preview", "open")' in demo.python_source
    assert 'Output("upload-avatar-circle-preview", "open")' in demo.python_source
    assert 'Output("upload-avatar-card", "children")' in demo.python_source
    assert 'Output("upload-avatar-circle", "children")' in demo.python_source
    assert "dac-avatar-upload-result" in demo.python_source
    assert "data-dac-upload-action" in demo.python_source
    assert 'Output("upload-avatar-card", "fileList")' in demo.python_source
    assert 'Output("upload-avatar-circle", "fileList")' in demo.python_source
    assert 'file.get("thumbUrl") or file.get("url")' in demo.python_source
    assert "ghost=True" not in demo.python_source
    assert demo.title_for("en-us") == "Crop and upload an avatar"
    assert demo.description_for("en-us") == "Crop square and circular avatars independently, with preview and delete actions"
    assert "You can only upload JPG/PNG files!" in demo.python_source_for("en-us")
    assert "Images must be smaller than 2 MB!" in demo.python_source_for("en-us")

    proptypes = (ROOT / "dash_antd_components" / "proptypes.js").read_text(encoding="utf-8")
    upload_proptypes = proptypes.split("pk.Upload.propTypes =", 1)[1].split("pk.UploadDragger.propTypes =", 1)[0]
    runtime_before_upload = "beforeUpload:pt.oneOfType([pt.shape({function:pt.string,options:pt.any}),pt.any])"
    assert runtime_before_upload in upload_proptypes


def test_avatar_upload_keeps_square_and_circle_results_independent(dash_duo, tmp_path):  # noqa: C901
    image_path = tmp_path / "avatar.png"
    image_path.write_bytes(
        base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")
    )

    demo = next(demo for demo in DEMOS if demo.id == "upload-avatar")
    app = Dash(__name__, suppress_callback_exceptions=True)
    app.enable_dev_tools(dev_tools_props_check=True)
    app.index_string = app.index_string.replace(
        "{%renderer%}",
        """<script>
        window.dashAntdFunctions = window.dashAntdFunctions || {};
        window.dashAntdFunctions.upload = window.dashAntdFunctions.upload || {};
        window.dashAntdFunctions.upload.avatarBeforeUpload = function (file) {
            return file.type === "image/png";
        };
        </script>{%renderer%}""",
    )
    app.layout = dac.App(demo.layout(), component=False)

    @app.server.route(SERVER_UPLOAD_ACTION, methods=["POST"])
    def upload_file():
        return {"success": True}

    def avatar_result(file, component_id, round_avatar=False):
        preview_src = (file or {}).get("thumbUrl") or (file or {}).get("url")
        if (file or {}).get("status") != "done" or not preview_src:
            return no_update
        return html.Div(
            [
                html.Img(
                    src=preview_src,
                    alt="avatar",
                    style={"borderRadius": "50%" if round_avatar else 0},
                ),
                html.Div(
                    [
                        dac.Button("Preview", id=f"{component_id}-preview-button"),
                        dac.Button("Delete", id=f"{component_id}-delete-button"),
                    ],
                    **{"data-dac-upload-action": "true"},
                ),
            ],
            className="dac-avatar-upload-result",
        )

    def register_preview(component_id):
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

    register_preview("upload-avatar-card")
    register_preview("upload-avatar-circle")

    def register_state(component_id, round_avatar=False):
        @app.callback(
            Output(component_id, "children"),
            Output(component_id, "fileList"),
            Input(component_id, "changedFile"),
            Input(f"{component_id}-delete-button", "n_clicks", allow_optional=True),
            prevent_initial_call=True,
        )
        def update_state(file, _):
            if ctx.triggered_id == f"{component_id}-delete-button":
                return html.Button("Upload", type="button"), []
            return avatar_result(file, component_id, round_avatar), no_update

    register_state("upload-avatar-card")
    register_state("upload-avatar-circle", round_avatar=True)

    def avatar_images(component_id):
        return dash_duo.find_elements(f"#{component_id}-container .ant-upload-select .dac-avatar-upload-result img")

    dash_duo.start_server(app)
    dash_duo.wait_for_element('#upload-avatar-card[type="file"]', timeout=30).send_keys(str(image_path))
    square_crop = dash_duo.wait_for_element(".reactEasyCrop_CropArea", timeout=30)
    assert "reactEasyCrop_CropAreaRound" not in square_crop.get_attribute("class")
    dash_duo.driver.execute_script(
        "[...document.querySelectorAll('.ant-modal .ant-btn-primary')].find((button) => button.offsetParent !== null).click()"
    )

    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(avatar_images("upload-avatar-card")) == 1)
    assert avatar_images("upload-avatar-circle") == []
    assert dash_duo.find_elements("#upload-avatar-card-container .ant-upload-list-item-container") == []

    dash_duo.find_element("#upload-avatar-card-preview-button").click()
    square_preview = dash_duo.wait_for_element(".ant-image-preview-img", timeout=30)
    assert (square_preview.get_attribute("src") or "").startswith("data:image/")
    dash_duo.find_element(".ant-image-preview-close").click()
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: not driver.find_elements("css selector", ".ant-image-preview-img"))

    dash_duo.find_element("#upload-avatar-card-delete-button").click()
    WebDriverWait(dash_duo.driver, 30).until(lambda _: avatar_images("upload-avatar-card") == [])

    dash_duo.wait_for_element('#upload-avatar-circle[type="file"]', timeout=30).send_keys(str(image_path))
    dash_duo.wait_for_element(".reactEasyCrop_CropAreaRound", timeout=30)
    dash_duo.driver.execute_script(
        "[...document.querySelectorAll('.ant-modal .ant-btn-primary')].find((button) => button.offsetParent !== null).click()"
    )

    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(avatar_images("upload-avatar-circle")) == 1)
    assert avatar_images("upload-avatar-card") == []
    assert dash_duo.find_elements("#upload-avatar-circle-container .ant-upload-list-item-container") == []
    dash_duo.find_element("#upload-avatar-circle-preview-button").click()
    round_preview = dash_duo.wait_for_element(".ant-image-preview-img", timeout=30)
    assert (round_preview.get_attribute("src") or "").startswith("data:image/")
    assert dash_duo.get_logs() == []


def test_picture_circle_uses_dash_image_for_controlled_preview():
    demo = next(demo for demo in DEMOS if demo.id == "upload-picture-circle")
    layout = demo.layout()
    upload = layout["upload-picture-circle"]
    preview = layout["upload-picture-circle-preview"]

    assert upload.fileList
    assert upload.listType == "picture-circle"
    assert preview.src == ""
    assert preview.open is False
    assert preview.preview is True
    assert preview.styles == {"root": {"display": "none"}}
    assert 'Input("upload-picture-circle", "n_previews")' in demo.python_source
    assert 'State("upload-picture-circle", "previewedFile")' in demo.python_source
    assert 'Output("upload-picture-circle-preview", "open")' in demo.python_source
    assert '(file or {}).get("url") or (file or {}).get("thumbUrl")' in demo.python_source

    app = Dash(__name__)
    app.layout = layout
    register_callbacks(app)
    callback = next(
        entry["callback"]
        for callback_id, entry in app.callback_map.items()
        if "upload-picture-circle-preview.open" in callback_id
    )
    while hasattr(callback, "__wrapped__"):
        callback = callback.__wrapped__

    file = {"url": SAMPLE_IMAGE}
    assert callback(1, file) == (SAMPLE_IMAGE, True)
    assert callback(2, file) == (SAMPLE_IMAGE, True)


@pytest.mark.skipif(
    not EXTENDED_UPLOAD_PROPS <= set(dac.Upload()._prop_names)
    or not EXTENDED_DRAGGER_PROPS <= set(dac.UploadDragger()._prop_names),
    reason="Requires shared Upload Props and regenerated Python bindings.",
)
def test_upload_examples_are_executable_dash_layouts():
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)


def test_upload_function_examples_only_show_referenced_javascript():
    function_demos = [demo for demo in DEMOS if demo.javascript]

    assert function_demos
    for demo in function_demos:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        source = demo.javascript_source
        assert references
        assert all(f"dacfuncs.{reference} =" in source for reference in references)


def test_upload_function_references_have_page_definitions():
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(UPLOAD_JS)}

    assert references == {
        "upload.fileSizeExtra",
        "upload.avatarBeforeUpload",
        "upload.pngOnly",
        "upload.previewFile",
        "upload.progressFormat",
        "upload.semanticStyles",
        "upload.sortableItem",
    }
    assert references <= definitions


def test_upload_failures_are_raised_for_dash_on_error():
    assert _raise_for_upload_failure(None) is None
    assert _raise_for_upload_failure({"status": "done"}) is None

    with pytest.raises(RuntimeError, match="文件 demo.txt 上传失败：Server Error 500"):
        _raise_for_upload_failure(
            {
                "name": "demo.txt",
                "status": "error",
                "response": {"message": "Server Error 500"},
            }
        )

    app = Dash(__name__)
    app.layout = html.Div()
    register_callbacks(app)
    error_callbacks = [
        entry for entry in app.callback_map.values() if entry["no_output"] and entry["inputs"][0]["property"] == "changedFile"
    ]
    assert len(error_callbacks) == len(UPLOAD_COMPONENT_IDS)
    assert {entry["inputs"][0]["id"] for entry in error_callbacks} == set(UPLOAD_COMPONENT_IDS)


def test_upload_runtime_maps_json_safe_events_for_upload_and_dragger():
    source = UPLOAD_FRAGMENT_PATH.read_text(encoding="utf-8")
    dragger_source = DRAGGER_FRAGMENT_PATH.read_text(encoding="utf-8")

    for behavior in (
        "normalizeUploadFileList",
        "normalizeDroppedFiles",
        "changedFile: normalizeUploadFile(nextRuntimeFile)",
        "changeEvent: sanitizeForDash(info.event)",
        "previewedFile: normalizeUploadFile(file)",
        "downloadFile: normalizeUploadFile(file)",
        "removedFile: normalizeUploadFile(file)",
        'value === "LIST_IGNORE" ? AntdUpload.LIST_IGNORE : value',
        "renderDashSlot(children)",
        "resolveAntdProps",
        "withDefaultConfigProvider",
        "setRuntimeFileList(nextRuntimeFileList)",
        "emittedFileList.current = normalizedFileList",
        "readUploadThumbnail(runtimeFile)",
        "fileList={runtimeFileList}",
    ):
        assert behavior in source

    assert "n_changes: (n_changes || 0) + 1" in source
    assert "n_previews: (n_previews || 0) + 1" in source
    assert "n_downloads: (n_downloads || 0) + 1" in source
    assert "n_removes: (n_removes || 0) + 1" in source
    assert "n_drops: (n_drops || 0) + 1" in source
    assert "<UploadAdapter" in dragger_source
