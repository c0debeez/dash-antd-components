"""Document Anchor navigation restores deep links without replacing page contents."""

from pathlib import Path
from types import SimpleNamespace

from dash import Dash, html
from selenium.webdriver.support.ui import WebDriverWait
from src.layouts.app import configure_dash
from src.utils.renderer import SINGLE_COLUMN_DEMO_PAGES, demo_grid


def test_document_hash_click_refresh_history_and_locale(dash_duo):
    app = Dash(
        __name__,
        assets_folder=str(Path(__file__).parents[1] / "src/assets"),
        suppress_callback_exceptions=True,
    )
    configure_dash(app)
    dash_duo.start_server(app)
    dash_duo.driver.set_window_size(1600, 1000)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/button#demo-button-loading")
    wait = WebDriverWait(dash_duo.driver, 30)

    def aligned(target):
        return dash_duo.driver.execute_script(
            """const target = document.getElementById(arguments[0]);
            const container = document.getElementById('content-scroll');
            return target && container && Math.abs(target.getBoundingClientRect().top
                - container.getBoundingClientRect().top - 96) < 3;""",
            target,
        )

    wait.until(lambda _driver: aligned("demo-button-loading"))
    dash_duo.driver.execute_script("document.getElementById('content').dataset.hashTest = 'retained';")
    # Scroll the directory link into view, not the document's scroll container.
    link = dash_duo.find_element('#document-anchor a[href="#api"]')
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'nearest'});", link)
    link.click()
    wait.until(lambda driver: driver.execute_script("return location.hash") == "#api" and aligned("api"))
    assert dash_duo.driver.execute_script("return document.getElementById('content').dataset.hashTest") == "retained"
    dash_duo.driver.back()
    wait.until(lambda _driver: aligned("demo-button-loading"))
    dash_duo.driver.forward()
    wait.until(lambda _driver: aligned("api"))
    dash_duo.driver.refresh()
    wait.until(lambda _driver: aligned("api"))
    dash_duo.driver.execute_script("dash_clientside.set_props('locale', {data: 'en-us'});")
    wait.until(
        lambda driver: driver.find_element("id", "content").get_attribute("data-rendered-locale") == "en-us" and aligned("api")
    )
    assert dash_duo.driver.execute_script("return location.hash") == "#api"
    dash_duo.driver.set_window_size(390, 844)
    dash_duo.driver.refresh()
    wait.until(lambda _driver: aligned("api"))
    assert not dash_duo.find_element("#document-anchor").is_displayed()
    assert dash_duo.get_logs() == []


def test_api_and_adaptation_links_follow_the_same_order_on_component_pages(dash_duo):
    app = Dash(
        __name__,
        assets_folder=str(Path(__file__).parents[1] / "src/assets"),
        suppress_callback_exceptions=True,
    )
    configure_dash(app)
    dash_duo.start_server(app)
    dash_duo.driver.set_window_size(1600, 1000)
    wait = WebDriverWait(dash_duo.driver, 30)
    for key, component, adapted in [("button", "Button", True), ("switch", "Switch", True), ("tooltip", "Tooltip", False)]:
        dash_duo.driver.get(f"{dash_duo.server_url}/components/{key}")
        dash_duo.wait_for_element(f'#document-anchor a[href="#api-{component}"]', timeout=30)
        links = dash_duo.driver.execute_script(
            "return Array.from(document.querySelectorAll('#document-anchor a'), a => a.getAttribute('href'))"
        )
        assert links.index("#api") < links.index(f"#api-{component}")
        assert ("#dash-adaptation" in links) == adapted
        if adapted:
            assert links.index(f"#api-{component}") < links.index("#dash-adaptation")
        for href in ["#api", f"#api-{component}", *(["#dash-adaptation"] if adapted else [])]:
            link = dash_duo.find_element(f'#document-anchor a[href="{href}"]')
            dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'nearest'});", link)
            link.click()
            wait.until(lambda driver, href=href: driver.execute_script("return location.hash") == href)
            assert dash_duo.driver.execute_script("return document.querySelectorAll(arguments[0]).length === 1", href)
    assert dash_duo.get_logs() == []


def test_complex_document_demos_stack_vertically_on_desktop(dash_duo):
    app = Dash(
        __name__,
        assets_folder=str(Path(__file__).parents[1] / "src/assets"),
        suppress_callback_exceptions=True,
    )
    app.layout = html.Div(
        [
            html.Div(
                demo_grid([(SimpleNamespace(id=f"{key}-{index}"), html.Div(f"Example {index}")) for index in range(2)], key),
                id=f"grid-{key}",
            )
            for key in sorted(SINGLE_COLUMN_DEMO_PAGES)
        ],
        style={"maxWidth": 1100, "margin": "0 auto"},
    )
    dash_duo.start_server(app)
    dash_duo.driver.set_window_size(1600, 1000)
    wait = WebDriverWait(dash_duo.driver, 30)
    for key in sorted(SINGLE_COLUMN_DEMO_PAGES):
        wait.until(
            lambda driver, key=key: driver.execute_script(
                """const cards = document.querySelector(arguments[0]).firstElementChild.children;
                if (cards.length < 2) return false;
                const first = cards[0].getBoundingClientRect();
                const second = cards[1].getBoundingClientRect();
                return first.width > 800 && Math.abs(first.left - second.left) < 1
                    && second.top >= first.bottom;""",
                f"#grid-{key}",
            )
        )
    assert dash_duo.get_logs() == []


def test_directory_sits_twenty_pixels_below_header_before_and_after_scrolling(dash_duo):
    app = Dash(
        __name__,
        assets_folder=str(Path(__file__).parents[1] / "src/assets"),
        suppress_callback_exceptions=True,
    )
    configure_dash(app)
    dash_duo.start_server(app)
    dash_duo.driver.set_window_size(1600, 1000)
    dash_duo.driver.get(f"{dash_duo.server_url}/components/form")
    dash_duo.wait_for_element("#document-anchor a", timeout=30)
    wait = WebDriverWait(dash_duo.driver, 15)
    measure = """const anchor = document.getElementById('document-anchor');
        const header = document.getElementById('header');
        const style = getComputedStyle(anchor);
        const link = anchor.querySelector('a');
        return {
            gap: anchor.getBoundingClientRect().top - header.getBoundingClientRect().bottom,
            blur: style.backdropFilter,
            scrollbarWidth: style.scrollbarWidth,
            scrollbarGutter: style.scrollbarGutter,
            scrollbarColor: style.scrollbarColor,
            pageScrollbarColor: getComputedStyle(document.getElementById('document-scrollbar')).scrollbarColor,
            fontSize: getComputedStyle(link).fontSize,
            reserved: anchor.getBoundingClientRect().left >=
                anchor.parentElement.previousElementSibling.getBoundingClientRect().right,
        };"""
    for theme, color in [("light", "rgb(140, 149, 159)"), ("dark", "rgb(72, 79, 88)")]:
        dash_duo.driver.execute_script("dash_clientside.set_props('theme-menu', {activeKey: arguments[0]});", f"theme-{theme}")
        expected_color = f"{color} rgba(0, 0, 0, 0)"
        wait.until(
            lambda driver, expected_color=expected_color: driver.execute_script(measure)["scrollbarColor"] == expected_color
        )
        for scroll in (0, 800):
            dash_duo.driver.execute_script("document.getElementById('content-scroll').scrollTop = arguments[0];", scroll)
            wait.until(lambda driver: abs(driver.execute_script(measure)["gap"] - 20) < 1)
            style = dash_duo.driver.execute_script(measure)
            assert style["blur"] == "blur(8px)"
            assert style["scrollbarWidth"] == "thin"
            assert style["scrollbarGutter"] == "stable"
            assert style["scrollbarColor"] == style["pageScrollbarColor"] == expected_color
            assert style["fontSize"] == "12px"
            assert style["reserved"] is True
    assert dash_duo.get_logs() == []
