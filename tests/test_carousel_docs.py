from __future__ import annotations

from pathlib import Path

from dash.development.base_component import Component
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from docs import create_app
from docs.examples.data_display.carousel import DEMOS

ROOT = Path(__file__).resolve().parents[1]


def test_carousel_page_covers_official_examples_and_dash_state():
    assert [demo.id for demo in DEMOS] == [
        "carousel-basic",
        "carousel-placement",
        "carousel-autoplay",
        "carousel-fade",
        "carousel-arrows",
        "carousel-dot-duration",
        "carousel-dash-state",
    ]
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)


def test_carousel_markdown_renders_every_demo_and_api():
    markdown = (ROOT / "docs/data-display/carousel.md").read_text(encoding="utf-8")

    assert "<!-- empty-demo -->" not in markdown
    assert all(f"<!-- demo:{demo.id} -->" in markdown for demo in DEMOS)
    assert "<!-- i18n:document.carousel.block-1 -->" in markdown
    assert "<!-- i18n:document.carousel.block-2 -->" in markdown
    assert "<!-- api:Carousel -->" in markdown


def test_carousel_runtime_reports_completed_slide_changes():
    source = (ROOT / "src/components/fragments/Carousel.tsx").read_text(encoding="utf-8")

    assert "beforeChange={(previous) => setProps?.({ previous })}" in source
    assert "afterChange={(current) => setProps?.({ current, n_changes:" in source
    assert "ref.current?.goTo(slickGoTo, true)" in source
    assert "delete resolved.current" in source


def test_carousel_dash_demo_uses_explicit_callbacks():
    demo = next(item for item in DEMOS if item.id == "carousel-dash-state")

    assert demo.source == "dash"
    assert 'Output("carousel-state", "slickGoTo")' in demo.python_callback
    assert 'Input("carousel-state", "current")' in demo.python_callback
    assert 'Input("carousel-state", "n_changes")' in demo.python_callback


def test_carousel_controls_keep_intrinsic_width_and_need_no_browser_functions():
    placement = next(item for item in DEMOS if item.id == "carousel-placement")

    assert 'style={"width": "fit-content"}' in placement.python_source
    assert '"function"' not in placement.python_source
    assert placement.javascript_source == ""


def test_carousel_document_page_does_not_emit_console_errors(dash_duo):
    app = create_app()
    app.enable_dev_tools(dev_tools_serve_dev_bundles=True)

    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/carousel")
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-carousel")) >= 7)

    assert dash_duo.get_logs() == []
