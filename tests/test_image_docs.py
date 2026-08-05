from pathlib import Path

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from docs import create_app
from docs.examples.data_display.image import DEMOS, IMAGE_JS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_image_markdown_tracks_examples_and_api():
    markdown = (ROOT / "docs" / "data-display" / "image.md").read_text(encoding="utf-8")
    expected_ids = [
        "image-basic",
        "image-placeholder",
        "image-fallback",
        "image-preview-group",
        "image-gallery",
        "image-preview-src",
        "image-controlled-preview",
        "image-mask",
        "image-style-class",
        "image-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- api:Image,ImagePreviewGroup -->" in markdown
    assert "<!-- i18n:document.image.block-1 -->" in markdown
    assert "<!-- i18n:document.image.block-2 -->" in markdown


def test_image_examples_cover_official_behaviors():
    by_id = {demo.id: demo for demo in DEMOS}

    assert "placeholder=dac.Image(" in by_id["image-placeholder"].python_source
    assert 'placeholder=dac.Spin(size="large")' in by_id["image-placeholder"].python_source
    assert 'src="error"' in by_id["image-fallback"].python_source
    assert "height=200" in by_id["image-fallback"].python_source
    assert "fallback=FALLBACK_IMAGE" in by_id["image-fallback"].python_source
    assert "dac.ImagePreviewGroup(" in by_id["image-preview-group"].python_source
    assert 'preview={"src": PHOTO_URL}' in by_id["image-preview-src"].python_source
    assert '"mask": {"blur": True}' in by_id["image-mask"].python_source
    assert 'styles={"function": "image.semanticStyles"}' in by_id["image-style-class"].python_source


def test_image_dash_state_and_runtime_events_are_documented():
    by_id = {demo.id: demo for demo in DEMOS}
    fragment = (ROOT / "src" / "components" / "fragments" / "Image.tsx").read_text(encoding="utf-8")
    group_fragment = (ROOT / "src" / "components" / "fragments" / "ImagePreviewGroup.tsx").read_text(encoding="utf-8")

    assert 'Output("image-controlled", "open")' in by_id["image-controlled-preview"].python_callback
    assert 'Input("image-state", "n_loads")' in by_id["image-dash-state"].python_callback
    assert 'Input("image-state", "n_errors")' in by_id["image-dash-state"].python_callback
    assert "n_errors: (n_errors || 0) + 1" in fragment
    assert "n_loads: (n_loads || 0) + 1" in fragment
    assert "current: nextCurrent" in group_fragment
    assert "open: nextOpen" in group_fragment


def test_image_placeholder_accepts_dash_components():
    props = (ROOT / "src" / "props" / "dataDisplay.ts").read_text(encoding="utf-8")
    fragment = (ROOT / "src" / "components" / "fragments" / "Image.tsx").read_text(encoding="utf-8")

    assert "placeholder?: React.ReactNode" in props
    assert "renderDashSlot(placeholder as React.ReactNode)" in fragment


def test_image_function_references_have_focused_page_definitions():
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(IMAGE_JS)}

    assert references == {"image.semanticStyles"}
    assert references <= definitions
    for demo in DEMOS:
        demo_references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        shown = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        assert shown == demo_references


def test_image_page_supports_progress_placeholder_and_fallback(dash_duo):
    app = create_app()
    app.enable_dev_tools(dev_tools_serve_dev_bundles=True)

    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/image")
    fallback = WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.find_element(By.CSS_SELECTOR, 'img[alt="basic image"]')
    )
    WebDriverWait(dash_duo.driver, 30).until(lambda _driver: fallback.get_attribute("src").startswith("data:image/png;base64,"))

    assert dash_duo.get_logs() == []
