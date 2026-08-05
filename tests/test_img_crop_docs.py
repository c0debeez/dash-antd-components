import base64
from io import BytesIO
from pathlib import Path

from dash import Dash, Input, Output, html
from dash.development.base_component import Component
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
from docs.catalog import PAGES
from docs.examples.extensions.img_crop import (
    DEMOS,
    IMG_CROP_UPLOAD_ACTION,
    IMG_CROP_UPLOAD_IDS,
    _raise_for_upload_failure,
    register_callbacks,
)
from docs.i18n import component_api_description, demo_text, page_title
from tests.component_cases import ASSETS_FOLDER

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = ROOT / "docs" / "extensions" / "img-crop.md"
SOURCE_PATH = ROOT / "src" / "components" / "core" / "other" / "ImgCrop.tsx"


def test_img_crop_page_registers_all_examples_and_api():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")
    expected_ids = [
        "img-crop-basic",
        "img-crop-shape",
        "img-crop-controls",
        "img-crop-modal",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- api:ImgCrop -->" in markdown
    assert any(page.key == "img-crop" and page.category == "extensions" and page.components == ("ImgCrop",) for page in PAGES)


def test_img_crop_page_demo_and_api_text_are_bilingual():
    page = next(page for page in PAGES if page.key == "img-crop")
    demo = next(demo for demo in DEMOS if demo.id == "img-crop-basic")

    assert page_title(page, "zh-cn") == "ImgCrop 图片裁切"
    assert page_title(page, "en-us") == "ImgCrop"
    assert demo_text(demo, "zh-cn")[0] == "基本用法"
    assert demo_text(demo, "en-us")[0] == "Basic"
    assert component_api_description("ImgCrop", "rotationSlider", "", "zh-cn") == "是否显示旋转滑杆"


def test_img_crop_serializes_upload_child_and_public_configuration():
    crop = dac.ImgCrop(
        dac.Upload("Upload", beforeUpload={"function": "imgCrop.preventRequest"}),
        id="crop",
        aspect=16 / 9,
        cropShape="round",
        showGrid=True,
        zoomSlider=True,
        rotationSlider=True,
        aspectSlider=True,
        showReset=True,
        cropperProps={"objectFit": "contain"},
        modalProps={"centered": True},
        beforeCrop={"function": "imgCrop.beforeCrop"},
    )
    payload = crop.to_plotly_json()["props"]

    assert payload["children"].to_plotly_json()["type"] == "Upload"
    assert payload["aspect"] == 16 / 9
    assert payload["cropShape"] == "round"
    assert payload["showGrid"] is True
    assert payload["cropperProps"] == {"objectFit": "contain"}
    assert payload["modalProps"] == {"centered": True}
    assert payload["beforeCrop"] == {"function": "imgCrop.beforeCrop"}


def test_img_crop_wrapper_resolves_functions_renders_dash_child_and_counts_events():
    source = SOURCE_PATH.read_text(encoding="utf-8")

    assert 'from "antd-img-crop"' in source
    assert "resolveAntdProps(props" in source
    assert "renderDashSlot(children)" in source
    assert "n_modal_oks: (n_modal_oks || 0) + 1" in source
    assert "n_modal_cancels: (n_modal_cancels || 0) + 1" in source


def test_img_crop_examples_use_upload_route_preview_and_register_callbacks():
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)
    for demo in DEMOS:
        uploads = [component for component in _walk_components(demo.layout()) if isinstance(component, dac.Upload)]
        assert uploads
        assert all(upload.action == IMG_CROP_UPLOAD_ACTION for upload in uploads)

    app = Dash(__name__)
    app.layout = html.Div()
    register_callbacks(app)

    assert len(app.callback_map) == 1 + 2 * len(IMG_CROP_UPLOAD_IDS)


def _walk_components(component):
    if isinstance(component, Component):
        yield component
        children = getattr(component, "children", None)
        if isinstance(children, (list, tuple)):
            for child in children:
                yield from _walk_components(child)
        elif children is not None:
            yield from _walk_components(children)


def test_img_crop_upload_failures_are_raised_for_dash_on_error():
    assert _raise_for_upload_failure(None) is None
    assert _raise_for_upload_failure({"status": "done"}) is None

    try:
        _raise_for_upload_failure({"name": "crop.png", "status": "error", "response": {"message": "HTTP 500"}})
    except RuntimeError as error:
        assert str(error) == "文件 crop.png 上传失败：HTTP 500"
    else:
        raise AssertionError("Upload errors must be routed through Dash on_error")


def test_img_crop_upload_route_accepts_posted_images():
    app = Dash(__name__)
    app.layout = html.Div([demo.layout() for demo in DEMOS])
    register_callbacks(app)

    response = app.server.test_client().post(
        IMG_CROP_UPLOAD_ACTION,
        data={"file": (BytesIO(b"cropped-image"), "crop.png")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 200
    assert response.get_json()["files"][0]["name"] == "crop.png"


def test_img_crop_opens_modal_for_a_selected_image_and_emits_cancel(dash_duo, tmp_path):
    image_path = tmp_path / "crop.png"
    image_path.write_bytes(
        base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")
    )
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.enable_dev_tools(dev_tools_props_check=True)
    app.layout = html.Div(
        [
            dac.ImgCrop(
                dac.Upload(
                    "+ Upload",
                    id="runtime-crop-upload",
                    accept="image/*",
                    listType="picture-card",
                    beforeUpload={"function": "testBeforeUpload"},
                ),
                id="runtime-crop",
                modalTitle="Crop image",
                rotationSlider=True,
            ),
            html.Div("0", id="runtime-crop-cancels"),
        ]
    )

    @app.callback(Output("runtime-crop-cancels", "children"), Input("runtime-crop", "n_modal_cancels"))
    def show_cancel_count(count):
        return str(count or 0)

    dash_duo.start_server(app)
    file_input = dash_duo.wait_for_element('#runtime-crop-upload[type="file"]', timeout=30)
    file_input.send_keys(str(image_path))

    dash_duo.wait_for_text_to_equal(".ant-modal-title", "Crop image", timeout=30)
    assert len(dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-modal .ant-slider")) == 2
    dash_duo.find_element(".ant-modal .ant-btn-default").click()
    dash_duo.wait_for_text_to_equal("#runtime-crop-cancels", "1", timeout=30)
    assert dash_duo.get_logs() == []


def test_img_crop_uploaded_image_can_be_previewed_repeatedly(dash_duo, tmp_path):
    image_path = tmp_path / "preview.png"
    image_path.write_bytes(
        base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")
    )
    app = Dash(__name__)
    app.enable_dev_tools(dev_tools_props_check=True)
    app.layout = dac.App(html.Div([demo.layout() for demo in DEMOS]), component=False)
    register_callbacks(app)

    dash_duo.start_server(app)
    dash_duo.wait_for_element('#img-crop-basic-upload[type="file"]', timeout=30).send_keys(str(image_path))
    dash_duo.wait_for_element(".reactEasyCrop_CropArea", timeout=30)
    dash_duo.driver.execute_script(
        "[...document.querySelectorAll('.ant-modal .ant-btn-primary')].find((button) => button.offsetParent !== null).click()"
    )

    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: (
            driver.execute_script(
                "return document.querySelector('#img-crop-basic-upload')"
                ".closest('.ant-upload-wrapper')"
                ".querySelectorAll('.ant-upload-list-item-container').length"
            )
            >= 2
        )
    )

    def open_latest_preview():
        dash_duo.driver.execute_script(
            "const items = document.querySelector('#img-crop-basic-upload')"
            ".closest('.ant-upload-wrapper')"
            ".querySelectorAll('.ant-upload-list-item-container');"
            "const icon = items[items.length - 1].querySelector('.anticon-eye');"
            "icon.closest('button, a').click();"
        )
        preview = dash_duo.wait_for_element(".ant-image-preview-img", timeout=30)
        assert (preview.get_attribute("src") or "").startswith("data:image/")

    open_latest_preview()
    dash_duo.find_element(".ant-image-preview-close").click()
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: not driver.find_elements(By.CSS_SELECTOR, ".ant-image-preview-img"))
    open_latest_preview()
    assert dash_duo.get_logs() == []
