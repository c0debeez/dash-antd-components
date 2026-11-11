import pytest
from dash import Dash
from src.callbacks import callback_modules
from src.config import ASSETS_PATH
from src.layouts.app.overview import overview
from src.layouts.registry import demo_pages
from src.utils.catalog import PAGES_BY_KEY
from src.utils.translation import LOCALE_ROOT, catalog_messages, load_po_catalog

import dash_antd_components as dac


@pytest.mark.parametrize("page", ["pdf", "slider-captcha"])
def test_removed_pages_have_no_navigation_demos_or_callbacks(page):
    assert page not in PAGES_BY_KEY
    assert page not in demo_pages().values()
    assert f"src.callbacks.extensions.{page.replace('-', '_')}" not in callback_modules()


@pytest.mark.parametrize(
    ("page", "component", "demo_prefix"), [("pdf", "PDFViewer", "pdf-"), ("slider-captcha", "SliderCaptcha", "captcha-")]
)
def test_removed_translations_are_not_retained(page, component, demo_prefix):
    paths = [LOCALE_ROOT / "docs.pot", *LOCALE_ROOT.glob("*/LC_MESSAGES/docs.po")]
    for path in paths:
        keys = catalog_messages(load_po_catalog(path))
        assert not any(
            key.startswith((f"api.{component}.", f"document.{page}.", f"demo.{demo_prefix}", f"page.{page}.")) for key in keys
        ), path


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_overview_react_18_browser_has_no_removed_components(dash_duo, locale):
    app = Dash(__name__, assets_folder=str(ASSETS_PATH), assets_ignore=r".*")
    app.layout = dac.ConfigProvider(overview(locale))
    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("body", "Dash >= 3.0.0")
    dash_duo.wait_for_contains_text("body", "Python >= 3.10")
    assert dash_duo.driver.execute_script("return window.React.version") == "18.3.1"
    assert dash_duo.driver.execute_script("return window.dash_antd_components.PDFViewer === undefined")
    assert dash_duo.driver.execute_script("return window.dash_antd_components.SliderCaptcha === undefined")
    assert dash_duo.driver.execute_script("""
        return ![...document.querySelectorAll('a[href]')]
            .some(link => ['/components/pdf', '/components/slider-captcha']
                .some(path => link.getAttribute('href').endsWith(path)));
    """)
    assert not dash_duo.get_logs()
