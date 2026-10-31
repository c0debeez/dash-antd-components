"""Localized SEO remains correct before and after the Dash renderer mounts."""

import socket

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from src import create_app


def start_docs(dash_duo):
    app = create_app({"TESTING": True, "DEV_TOOLS": False})
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app.state.dash, port=port)
    return dash_duo.driver, WebDriverWait(dash_duo.driver, 25)


def test_localized_routes_navigation_and_language_switch_update_metadata(dash_duo):
    driver, wait = start_docs(dash_duo)
    driver.execute_script("localStorage.setItem('preferences', JSON.stringify({locale:'zh-cn',theme:'light'}))")
    driver.get(f"{dash_duo.server_url}/en-us/components/button")

    def ready(path, locale, title):
        wait.until(
            lambda browser: browser.execute_script(
                """
            const content = document.querySelector('#content');
            const canonical = document.head.querySelector('link[rel="canonical"]');
            const graph = document.querySelector('#docs-structured-data');
            return location.pathname === arguments[0] && content && !content.hidden &&
                document.documentElement.lang === arguments[1] &&
                content.dataset.renderedLocale === arguments[1] && document.title === arguments[2] &&
                canonical && canonical.href.endsWith(arguments[0]) &&
                graph && JSON.parse(graph.textContent)['@graph'][1].url === canonical.href;
        """,
                path,
                locale,
                title,
            )
        )
        assert driver.find_elements(By.CSS_SELECTOR, ".seo-document") == []
        assert len(driver.find_elements(By.CSS_SELECTOR, "#content h1")) == 1
        assert len(driver.find_elements(By.CSS_SELECTOR, 'link[rel="canonical"]')) == 1

    ready("/en-us/components/button", "en-us", "Button | Dash Ant Design")
    assert any(
        "/en-us/components/" in (element.get_attribute("href") or "")
        for element in driver.find_elements(By.CSS_SELECTOR, "#sidebar-menu a")
    )
    driver.find_element(By.ID, "language-trigger").click()
    ready("/zh-cn/components/button", "zh-cn", "Button 按钮 | Dash Ant Design")
    driver.execute_script(
        "window.seoNavigationMarker = true; dash_clientside.set_props('location', {pathname:'/zh-cn/components/form'})"
    )
    ready("/zh-cn/components/form", "zh-cn", "Form 表单 | Dash Ant Design")
    assert driver.execute_script("return window.seoNavigationMarker") is True
    driver.refresh()
    ready("/zh-cn/components/form", "zh-cn", "Form 表单 | Dash Ant Design")
    driver.execute_script("dash_clientside.set_props('location', {pathname:'/zh-cn/missing'})")
    wait.until(
        lambda browser: browser.execute_script("""
        return document.title.startsWith('404') &&
            document.head.querySelector('meta[name="robots"]').content === 'noindex,follow' &&
            !document.head.querySelector('link[rel="canonical"]') && !document.querySelector('#docs-structured-data');
    """)
    )
    driver.execute_script("dash_clientside.set_props('location', {pathname:'/en-us/components/button'})")
    ready("/en-us/components/button", "en-us", "Button | Dash Ant Design")
    assert dash_duo.get_logs() == []


def test_initial_loading_view_does_not_show_a_separate_seo_document(dash_duo, tmp_path):
    driver, wait = start_docs(dash_duo)
    driver.execute_cdp_cmd("Emulation.setScriptExecutionDisabled", {"value": True})
    try:
        driver.get(f"{dash_duo.server_url}/en-us/components/button")
        assert driver.find_elements(By.CSS_SELECTOR, ".seo-document") == []
        assert driver.find_elements(By.CSS_SELECTOR, "#react-entry-point h1") == []
        assert driver.find_element(By.CSS_SELECTOR, "#react-entry-point ._dash-loading")
        assert driver.title == "Button | Dash Ant Design"
        assert (
            driver.find_element(By.CSS_SELECTOR, 'link[rel="canonical"]')
            .get_attribute("href")
            .endswith("/en-us/components/button")
        )
        for width in (1440, 390):
            driver.set_window_size(width, 900)
            driver.save_screenshot(str(tmp_path / f"initial-loading-{width}.png"))
    finally:
        driver.execute_cdp_cmd("Emulation.setScriptExecutionDisabled", {"value": False})
