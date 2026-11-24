"""The published Devtools Plus plugin integrates with Flask and FastAPI."""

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


def open_devtools(driver):
    wait = WebDriverWait(driver, 30)
    menu = wait.until(lambda browser: browser.find_element(By.CSS_SELECTOR, ".dash-debug-menu__outer"))
    if "collapsed" in menu.get_attribute("class"):
        driver.find_element(By.CSS_SELECTOR, ".dash-debug-menu__toggle").click()
    driver.find_element(By.ID, "dash-devtools-plus-button").click()
    wait.until(lambda browser: browser.find_element(By.CSS_SELECTOR, ".ddp-drawer .ant-drawer-body").is_displayed())


def test_published_devtools_opens_on_flask(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div("Plugin integration", id="plugin-integration")
    dash_duo.start_server(app, debug=True, use_reloader=False, dev_tools_hot_reload=False)
    open_devtools(dash_duo.driver)
    assert dash_duo.find_element("#plugin-integration").text == "Plugin integration"
    assert dash_duo.get_logs() == []


def test_published_devtools_opens_on_docs_fastapi(dash_duo):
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
        open_devtools(driver)
        for mode in ("dark", "light"):
            driver.execute_script(
                "dash_clientside.set_props('preferences', {data: {theme: arguments[0], locale: 'zh-cn'}})", mode
            )
            wait.until(
                lambda browser, mode=mode: browser.execute_script(
                    "return document.documentElement.classList.contains(arguments[0])", mode
                )
            )
            assert driver.find_element(By.CSS_SELECTOR, ".ddp-drawer .ant-drawer-body").is_displayed()
        assert dash_duo.get_logs() == []
    finally:
        server.should_exit = True
        thread.join(timeout=15)
        listener.close()
        assert not thread.is_alive()
