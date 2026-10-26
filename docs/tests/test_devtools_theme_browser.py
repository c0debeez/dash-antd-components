"""The source-based devtools plugin follows host themes without resetting skins."""

import socket
import threading

import pytest
import uvicorn
from dash import Dash, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from src import asgi_app, create_app


@pytest.fixture(autouse=True)
def devtools_environment(monkeypatch):
    monkeypatch.setenv("DASH_DISABLE_VERSION_CHECK", "true")
    monkeypatch.setenv("DASH_HOT_RELOAD", "false")


def test_devtools_dark_theme_and_skin_roundtrip(dash_duo, tmp_path):
    app = Dash(__name__)
    app.layout = html.Div("Theme integration", id="theme-integration")
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port, debug=True, use_reloader=False, dev_tools_hot_reload=False)
    driver = dash_duo.driver
    driver.set_window_size(1440, 1000)
    wait = WebDriverWait(driver, 20)

    def mode(value):
        driver.execute_script("document.documentElement.className=arguments[0]", value)
        wait.until(
            lambda browser: (
                browser.execute_script("return document.documentElement.getAttribute('data-ddp-color-scheme')") == value
            )
        )

    def background(selector):
        return driver.execute_script("return getComputedStyle(document.querySelector(arguments[0])).backgroundColor", selector)

    dash_duo.wait_for_element(".dash-debug-menu__outer", timeout=20)
    if "collapsed" in driver.find_element(By.CSS_SELECTOR, ".dash-debug-menu__outer").get_attribute("class"):
        driver.find_element(By.CSS_SELECTOR, ".dash-debug-menu__toggle").click()
    driver.find_element(By.ID, "dash-devtools-plus-button").click()
    dash_duo.wait_for_element(".ddp-drawer .ant-drawer-body")
    mode("dark")
    wait.until(lambda _: background(".ddp-drawer") == "rgb(22, 27, 34)")
    driver.find_element(By.CSS_SELECTOR, '.ddp-drawer [data-node-key="appearance"]').click()
    dash_duo.wait_for_element(".ddp-toolbar-theme-card.is-mint")
    for name, theme_id, dark in [
        ("native", None, "rgb(22, 27, 34)"),
        ("luminous", "luminous-dock", "rgb(22, 27, 34)"),
        ("paper", "paper-atelier", "rgb(32, 30, 27)"),
        ("mint", "mint-circuit", "rgb(17, 30, 28)"),
        ("coral", "coral-studio", "rgb(36, 27, 28)"),
    ]:
        card = driver.find_element(By.CSS_SELECTOR, f".ddp-toolbar-theme-card.is-{name}")
        driver.execute_script("arguments[0].click()", card)
        wait.until(
            lambda browser, theme_id=theme_id: (
                browser.execute_script("return document.documentElement.getAttribute('data-ddp-native-toolbar-theme')")
                == theme_id
            )
        )
        wait.until(lambda _, dark=dark: background(".dash-debug-menu__outer") == dark)
        assert background(f".ddp-toolbar-theme-card.is-{name} .ddp-toolbar-preview-dock") == dark
        mode("light")
        wait.until(lambda _: background(".ddp-drawer") == "rgb(255, 255, 255)")
        wait.until(lambda _, dark=dark: background(".dash-debug-menu__outer") != dark)
        mode("dark")
        wait.until(lambda _, dark=dark: background(".dash-debug-menu__outer") == dark)
        assert card.get_attribute("aria-checked") == "true"
    driver.save_screenshot(str(tmp_path / "devtools-dark.png"))
    driver.set_window_size(390, 844)
    wait.until(
        lambda browser: browser.execute_script("""
        const panel=document.querySelector('.ddp-drawer').getBoundingClientRect();
        return panel.right <= window.innerWidth && panel.width < window.innerWidth;
    """)
    )
    assert driver.execute_script("return document.documentElement.scrollWidth <= window.innerWidth")
    assert driver.execute_script("""
        const header=document.querySelector('.ddp-drawer-header');
        return header.scrollWidth <= header.clientWidth;
    """)
    driver.save_screenshot(str(tmp_path / "devtools-dark-mobile.png"))
    driver.refresh()
    wait.until(
        lambda browser: (
            browser.execute_script("return document.documentElement.getAttribute('data-ddp-native-toolbar-theme')")
            == "coral-studio"
        )
    )
    assert dash_duo.get_logs() == []


def test_devtools_follows_docs_preferences_on_fastapi(dash_duo, tmp_path):
    app = create_app({"TESTING": True, "DEV_TOOLS": True})
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    server = uvicorn.Server(uvicorn.Config(asgi_app(app), log_config=None, access_log=False))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
    thread.start()
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 30)
    try:
        wait.until(lambda _: server.started)
        driver.set_window_size(1440, 1000)
        driver.get(f"http://127.0.0.1:{listener.getsockname()[1]}/components/button")
        wait.until(lambda browser: browser.find_elements(By.ID, "document-anchor"))
        menu = driver.find_element(By.CSS_SELECTOR, ".dash-debug-menu__outer")
        if "collapsed" in menu.get_attribute("class"):
            driver.find_element(By.CSS_SELECTOR, ".dash-debug-menu__toggle").click()
        driver.find_element(By.ID, "dash-devtools-plus-button").click()
        wait.until(lambda browser: browser.find_elements(By.CSS_SELECTOR, ".ddp-drawer .ant-drawer-body"))
        driver.find_element(By.CSS_SELECTOR, '.ddp-drawer [data-node-key="server"]').click()
        wait.until(lambda browser: browser.find_elements(By.CSS_SELECTOR, ".ddp-resource-chart canvas"))
        for mode in ("dark", "light", "dark"):
            driver.execute_script(
                """
                dash_clientside.set_props('preferences', {data:{theme:arguments[0],locale:'zh-cn'}});
            """,
                mode,
            )
            wait.until(
                lambda browser, mode=mode: browser.execute_script(
                    """
                return document.documentElement.getAttribute('data-ddp-color-scheme') === arguments[0]
                    && getComputedStyle(document.querySelector('.ddp-drawer')).backgroundColor === arguments[1];
            """,
                    mode,
                    "rgb(22, 27, 34)" if mode == "dark" else "rgb(255, 255, 255)",
                )
            )
            assert driver.execute_script(
                """
                return [...document.querySelectorAll('.ddp-resource-card, .ddp-metric-card')]
                    .every(panel => getComputedStyle(panel).backgroundColor === arguments[0]);
            """,
                "rgb(22, 27, 34)" if mode == "dark" else "rgba(255, 255, 255, 0.94)",
            )
            wait.until(
                lambda browser: browser.execute_script("""
                const canvas=document.querySelector('.ddp-resource-chart canvas');
                if (!canvas?.width) return false;
                const pixels=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
                return pixels.some((value,index)=>index%4===3 && value>0);
            """)
            )
            driver.save_screenshot(str(tmp_path / f"docs-devtools-{mode}.png"))
        assert dash_duo.get_logs() == []
    finally:
        server.should_exit = True
        thread.join(timeout=15)
        listener.close()
        assert not thread.is_alive()
