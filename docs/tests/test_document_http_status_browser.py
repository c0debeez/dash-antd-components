"""A real 404 document response must still mount Dash's error page."""

import socket
import threading

import uvicorn
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from src import asgi_app, create_app


def test_missing_document_loads_the_404_ui_and_can_return_home(dash_duo):
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    port = listener.getsockname()[1]
    app = create_app({"TESTING": True})
    server = uvicorn.Server(uvicorn.Config(asgi_app(app), log_config=None, access_log=False))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
    thread.start()
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 30)
    base = f"http://127.0.0.1:{port}"
    try:
        wait.until(lambda _: server.started)
        driver.get(base + "/missing-document")
        wait.until(
            lambda browser: any(
                element.is_displayed() and element.text == "404"
                for element in browser.find_elements(By.CSS_SELECTOR, "#content .ant-result-title")
            )
        )
        driver.find_element(By.CSS_SELECTOR, '#content a[href="/"]').click()
        wait.until(lambda browser: browser.current_url == base + "/")
        wait.until(lambda browser: not browser.find_elements(By.CSS_SELECTOR, "#content .ant-result-title"))
        errors = [
            entry
            for entry in dash_duo.get_logs()
            if not (
                "Failed to load resource" in entry["message"]
                and "404" in entry["message"]
                and base + "/missing-document" in entry["message"]
            )
        ]
        assert errors == []
    finally:
        server.should_exit = True
        thread.join(timeout=15)
        listener.close()
        assert not thread.is_alive()
