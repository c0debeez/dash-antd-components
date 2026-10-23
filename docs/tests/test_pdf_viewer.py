"""PDFViewer docs use the DAC component and ordinary Dash pagination."""

from inspect import unwrap
from types import SimpleNamespace

from dash import Dash, get_asset_url, html, no_update
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.extensions.pdf import register_callbacks
from src.config import ASSETS_PATH
from src.layouts.extensions.pdf.layout import DEMOS, basic, pagination
from src.utils.catalog import PAGES_BY_KEY
from src.utils.i18n import document_text

import dash_antd_components as dac

from .component_helpers import component_props, set_component_props


def find_id(component, target):
    if getattr(component, "id", None) == target:
        return component
    children = getattr(component, "children", [])
    for child in children if isinstance(children, (list, tuple)) else [children]:
        result = find_id(child, target)
        if result is not None:
            return result
    return None


def test_pdf_examples_use_only_public_viewer():
    Dash(__name__)
    assert [demo.id for demo in DEMOS] == ["pdf-basic", "pdf-pagination"]
    assert isinstance(basic(), dac.PDFViewer)
    layout = pagination()
    assert component_props(layout)["style"]["height"] == component_props(basic())["style"]["height"] == 480
    viewer = find_id(layout, "pdf-page-viewer")
    pager = find_id(layout, "pdf-page-control")
    assert isinstance(viewer, dac.PDFViewer)
    assert component_props(viewer)["src"].endswith("/assets/documents/demo.pdf?v=2")
    assert component_props(pager)["pageSize"] == 1
    assert component_props(pager)["showSizeChanger"] is False
    for prop in ("rotate", "renderTextLayer", "renderAnnotationLayer"):
        assert getattr(viewer, prop, None) is None
    assert component_props(viewer)["renderForms"] is True
    assert isinstance(find_id(layout, "pdf-subscription-notification"), dac.Fragment)
    assert component_props(viewer)["style"] == {"height": 0, "flex": 1, "minHeight": 0}
    assert getattr(viewer, "scale", None) is None
    scale_control = find_id(layout, "pdf-scale-control")
    assert isinstance(scale_control, dac.Select)
    assert component_props(scale_control)["value"] == "fit"
    assert [option["value"] for option in component_props(scale_control)["options"]] == [
        "fit",
        "0.5",
        "0.75",
        "1",
        "1.25",
        "1.5",
        "1.75",
        "2",
    ]
    for button_id in ("pdf-zoom-out", "pdf-zoom-in", "pdf-rotate"):
        button = find_id(layout, button_id)
        assert isinstance(button, dac.Button)
        assert component_props(button)["shape"] == "round"
    layers = find_id(layout, "pdf-layer-control")
    assert isinstance(layers, dac.CheckableTagGroup)
    assert component_props(layers)["multiple"] is True
    assert component_props(layers)["value"] == ["text", "annotations", "forms"]
    assert [option["value"] for option in component_props(layers)["options"]] == component_props(layers)["value"]
    for demo in DEMOS:
        source = demo.python_source_for("en-us")
        compile(source, f"{demo.id}.py", "exec")
        assert "dash_pdf_components" not in source
    source = next(demo for demo in DEMOS if demo.id == "pdf-pagination").python_source_for("en-us")
    assert '"pdf-page-viewer", "rotate"' in source
    assert '"pdf-page-viewer", "scale"' in source
    assert '"pdf-page-viewer", "renderForms"' in source
    assert '"pdf-page-viewer", "formEvent"' in source
    english_layout = next(demo for demo in DEMOS if demo.id == "pdf-pagination").layout_for("en-us")
    assert component_props(find_id(english_layout, "pdf-rotate"))["aria-label"] == "Rotate clockwise"
    assert component_props(find_id(english_layout, "pdf-scale-control"))["options"][0]["label"] == "Fit width"
    assert component_props(find_id(english_layout, "pdf-layer-control"))["options"][0]["label"] == "Select text"
    assert component_props(find_id(english_layout, "pdf-zoom-in"))["aria-label"] == "Zoom in"
    assert isinstance(find_id(english_layout, "pdf-subscription-notification"), dac.Fragment)


def test_pdf_viewer_page_and_resource_options_are_json_safe():
    viewer = dac.PDFViewer(
        src="/assets/documents/demo.pdf",
        rotate=90,
        renderTextLayer=False,
        renderAnnotationLayer=True,
        renderForms=True,
        formEvent={"name": "subscribe", "checked": True, "pageNumber": 5, "timestamp": 1},
        resourceOptions={
            "cMapUrl": "/assets/pdf/cmaps/",
            "wasmUrl": "/assets/pdf/wasm/",
            "standardFontDataUrl": "/assets/pdf/standard_fonts/",
        },
    )
    props = viewer.to_plotly_json()["props"]
    assert props["rotate"] == 90
    assert props["renderTextLayer"] is False
    assert props["renderAnnotationLayer"] is True
    assert props["renderForms"] is True
    assert props["formEvent"] == {"name": "subscribe", "checked": True, "pageNumber": 5, "timestamp": 1}
    assert set(props["resourceOptions"]) == {"cMapUrl", "wasmUrl", "standardFontDataUrl"}


def test_pdf_callbacks_and_demo_asset(monkeypatch):
    app = Dash(__name__, assets_folder=str(ASSETS_PATH))
    app.layout = html.Div([pagination()])
    register_callbacks(app)
    assert "pdf-page-control.total" in app.callback_map
    assert "pdf-page-viewer.pageNumber" in app.callback_map
    assert "pdf-page-viewer.rotate" in app.callback_map
    assert any("pdf-page-viewer.scale" in key for key in app.callback_map)
    assert "pdf-scale-control.value" in app.callback_map
    assert any("pdf-page-viewer.renderTextLayer" in key for key in app.callback_map)
    rotate = unwrap(app.callback_map["pdf-page-viewer.rotate"]["callback"])
    assert [rotate(clicks) for clicks in (1, 2, 3, 4)] == [90, 180, 270, 0]
    zoom_callback = next(value for key, value in app.callback_map.items() if "pdf-page-viewer.scale" in key)
    set_scale = unwrap(zoom_callback["callback"])
    assert [set_scale(value) for value in ("fit", "0.5", "1", "1.25", "2")] == [1, 0.5, 1, 1.25, 2]
    step_scale = unwrap(app.callback_map["pdf-scale-control.value"]["callback"])
    monkeypatch.setattr("src.callbacks.extensions.pdf.ctx", SimpleNamespace(triggered_id="pdf-zoom-in"))
    assert step_scale(None, 1, "fit") == "1.25"
    assert step_scale(None, 1, "1.5") == "1.75"
    assert step_scale(None, 1, "2") == "2"
    monkeypatch.setattr("src.callbacks.extensions.pdf.ctx", SimpleNamespace(triggered_id="pdf-zoom-out"))
    assert step_scale(1, None, "fit") == "0.75"
    assert step_scale(1, None, "0.5") == "0.5"
    response = app.server.test_client().get("/assets/documents/demo.pdf")
    assert response.status_code == 200
    assert response.data.startswith(b"%PDF-")
    assert b"/AcroForm" in response.data
    layers = next(value for key, value in app.callback_map.items() if "pdf-page-viewer.renderTextLayer" in key)
    configure_layers = unwrap(layers["callback"])
    assert configure_layers(["text", "annotations", "forms"]) == (no_update, True, True, True)
    assert configure_layers(["text", "forms"]) == (["text"], True, False, False)
    assert configure_layers(["annotations"]) == (no_update, False, True, False)
    assert configure_layers(None) == (no_update, False, False, False)
    notice_callback = app.callback_map["pdf-subscription-notification.children"]
    notify_subscription = unwrap(notice_callback["callback"])
    assert notify_subscription(None, "zh-cn") is no_update
    assert notify_subscription({"name": "other", "checked": True, "pageNumber": 5}, "zh-cn") is no_update
    assert notify_subscription({"name": "subscribe", "checked": True, "pageNumber": 4}, "zh-cn") is no_update
    enabled = notify_subscription({"name": "subscribe", "checked": True, "pageNumber": 5}, "zh-cn")
    assert isinstance(enabled, dac.Notification)
    assert component_props(enabled)["title"] == "订阅已开启"
    assert component_props(enabled)["type"] == "success"
    assert enabled.to_plotly_json()["props"]["key"] == "pdf-subscription-True"
    disabled = notify_subscription({"name": "subscribe", "checked": False, "pageNumber": 5}, "en-us")
    assert isinstance(disabled, dac.Notification)
    assert component_props(disabled)["title"] == "Subscription disabled"
    assert component_props(disabled)["type"] == "info"


def test_pdf_document_matches_extension_pages():
    assert PAGES_BY_KEY["pdf"].category == "extensions"
    assert PAGES_BY_KEY["pdf"].title == "PDFViewer PDF 阅读器"
    for locale in ("zh-cn", "en-us"):
        introduction = document_text("document.pdf.block-1", locale)
        assert introduction.startswith("PDFViewer")
        assert not introduction.lstrip().startswith("#")
        resources = document_text("document.pdf.block-2", locale)
        assert "resourceOptions" in resources
    assert not (ASSETS_PATH / "css" / "pdf-api.css").exists()


def test_pdf_viewer_renders_and_reports_page_count(dash_duo):
    app = Dash(__name__, assets_folder=str(ASSETS_PATH))
    app.layout = html.Div(
        [
            dac.PDFViewer(id="pdf-test-viewer", src=get_asset_url("documents/demo.pdf"), style={"height": 400}),
            html.Div(id="pdf-test-count"),
        ]
    )

    from dash import Input, Output

    @app.callback(Output("pdf-test-count", "children"), Input("pdf-test-viewer", "numPages"))
    def show_count(count):
        return str(count or 0)

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#pdf-test-count", "5", timeout=30)
    dash_duo.wait_for_element(".react-pdf__Page__canvas", timeout=30)
    assert dash_duo.get_logs() == []


def test_pdf_pagination_changes_rendered_page(dash_duo):
    app = Dash(__name__, assets_folder=str(ASSETS_PATH))
    app.layout = html.Div([pagination()])
    register_callbacks(app)

    dash_duo.start_server(app)
    dash_duo.wait_for_element('.react-pdf__Page[data-page-number="1"]', timeout=30)
    dash_duo.wait_for_element(".ant-pagination-next:not(.ant-pagination-disabled)", timeout=30)
    dash_duo.find_element(".ant-pagination-next button").click()
    dash_duo.wait_for_element('.react-pdf__Page[data-page-number="2"]', timeout=30)
    assert dash_duo.get_logs() == []


def test_pdf_form_controls_on_fifth_page(dash_duo):
    app = Dash(__name__, assets_folder=str(ASSETS_PATH))
    layout = pagination()
    pager = find_id(layout, "pdf-page-control")
    set_component_props(pager, current=5, total=5)
    set_component_props(find_id(layout, "pdf-page-viewer"), pageNumber=5)
    app.layout = html.Div([layout])
    register_callbacks(app)

    dash_duo.start_server(app)
    dash_duo.wait_for_element('.react-pdf__Page[data-page-number="5"]', timeout=30)
    field = dash_duo.wait_for_element('.react-pdf__Page input[type="text"]', timeout=30)
    field.send_keys("Ada")
    assert field.get_attribute("value") == "Ada"
    dash_duo.find_element("#pdf-layer-control .ant-tag-checkable-group-item:nth-child(2)").click()
    dash_duo.wait_for_no_elements('.react-pdf__Page input[type="text"]', timeout=30)
    form_tag = dash_duo.wait_for_element(
        '#pdf-layer-control .ant-tag-checkable-group-item:nth-child(3)[aria-checked="false"]', timeout=30
    )
    assert form_tag.get_attribute("aria-checked") == "false"
    dash_duo.find_element("#pdf-layer-control .ant-tag-checkable-group-item:nth-child(2)").click()
    dash_duo.find_element("#pdf-layer-control .ant-tag-checkable-group-item:nth-child(3)").click()
    dash_duo.wait_for_element('.react-pdf__Page input[type="text"]', timeout=30)
    subscribe = dash_duo.wait_for_element('.react-pdf__Page input[type="checkbox"][name="subscribe"]', timeout=30)
    subscribe.click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: any(
            title.text == "订阅已开启" for title in driver.find_elements(By.CSS_SELECTOR, ".ant-notification-notice-title")
        )
    )
    dash_duo.find_element('.react-pdf__Page input[type="checkbox"][name="subscribe"]').click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: any(
            title.text == "订阅已取消" for title in driver.find_elements(By.CSS_SELECTOR, ".ant-notification-notice-title")
        )
    )
    assert dash_duo.get_logs() == []
