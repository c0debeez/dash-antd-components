"""Native generator streaming and incremental form edits in the docs shell."""

import socket
import threading

import uvicorn
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from src import asgi_app, create_app


def test_streaming_and_patch_preserve_browser_state(dash_duo):
    app = create_app({"TESTING": True})
    assert app.state.dash.config.update_title is None
    native_http_requests = []

    @app.middleware("http")
    async def record_native_http(request, call_next):
        if request.method == "POST" and request.url.path.endswith("/_dash-update-component"):
            payload = await request.json()
            if payload.get("output") == "event-source-native-output.children":
                native_http_requests.append(payload)
        return await call_next(request)

    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    server = uvicorn.Server(uvicorn.Config(asgi_app(app), log_config=None, access_log=False))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
    thread.start()
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 30)
    base = f"http://127.0.0.1:{listener.getsockname()[1]}"
    try:
        wait.until(lambda _: server.started)
        driver.get(base + "/components/event-source")
        wait.until(lambda browser: browser.find_element(By.ID, "content").get_attribute("data-route-ready") == "event-source")
        start = wait.until(lambda browser: browser.find_element(By.ID, "event-source-native-start"))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'})", start)
        start.click()
        wait.until(lambda browser: browser.find_element(By.ID, "event-source-native-output").text.startswith("主题："))
        wait.until(lambda browser: "关闭标签页" in browser.find_element(By.ID, "event-source-native-output").text)
        wait.until(lambda browser: start.is_enabled())
        start.click()
        wait.until(lambda browser: not start.is_enabled())
        wait.until(lambda browser: browser.find_element(By.ID, "event-source-native-start").is_enabled())
        assert len(native_http_requests) == 2

        for prefix in ("event-source-get", "event-source-post"):
            begin = driver.find_element(By.ID, f"{prefix}-start")
            driver.execute_script("arguments[0].scrollIntoView({block:'center'})", begin)
            begin.click()
            wait.until(lambda browser, prefix=prefix: browser.find_element(By.ID, f"{prefix}-stop").is_enabled())
            wait.until(lambda browser, begin=begin: begin.is_enabled())
            original = driver.find_element(By.ID, f"{prefix}-output").get_attribute("textContent")
            assert original is not None and original.startswith("主题：") and original.endswith("幂等处理。")
            begin.click()
            wait.until(lambda browser, prefix=prefix: browser.find_element(By.ID, f"{prefix}-stop").is_enabled())
            wait.until(lambda browser, begin=begin: begin.is_enabled())
            assert driver.find_element(By.ID, f"{prefix}-output").get_attribute("textContent") == original

        driver.get(base + "/components/socket-io")
        wait.until(lambda browser: browser.find_element(By.ID, "content").get_attribute("data-route-ready") == "socket-io")
        native_start = wait.until(lambda browser: browser.find_element(By.ID, "socket-io-native-start"))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'})", native_start)
        native_start.click()
        wait.until(lambda browser: browser.find_element(By.ID, "socket-io-native-output").text.startswith("主题："))
        driver.find_element(By.ID, "socket-io-native-stop").click()
        wait.until(lambda browser: native_start.is_enabled())
        assert not driver.find_element(By.ID, "socket-io-native-stop").is_enabled()

        driver.get(base + "/components/form")
        wait.until(lambda browser: browser.find_element(By.ID, "content").get_attribute("data-route-ready") == "form")
        add = wait.until(lambda browser: browser.find_element(By.ID, "form-users-add"))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'})", add)
        add.click()
        wait.until(lambda browser: len(browser.find_elements(By.CSS_SELECTOR, "#form-users-list input")) == 2)
        first = driver.find_element(By.CSS_SELECTOR, "#form-users-list input")
        first.send_keys("Alice")
        driver.execute_script("window.originalFormInput = arguments[0]", first)
        add.click()
        wait.until(lambda browser: len(browser.find_elements(By.CSS_SELECTOR, "#form-users-list input")) == 4)
        assert first.get_attribute("value") == "Alice"
        assert driver.execute_script("return window.originalFormInput === document.querySelector('#form-users-list input')")
        driver.find_elements(By.CSS_SELECTOR, "#form-users-list .anticon-minus-circle")[1].click()
        wait.until(lambda browser: len(browser.find_elements(By.CSS_SELECTOR, "#form-users-list input")) == 2)
        assert first.get_attribute("value") == "Alice"
        add.click()
        wait.until(lambda browser: len(browser.find_elements(By.CSS_SELECTOR, "#form-users-list input")) == 4)
        second = driver.find_elements(By.CSS_SELECTOR, "#form-users-list input")[2]
        second.send_keys("Bob")
        driver.find_elements(By.CSS_SELECTOR, "#form-users-list .anticon-minus-circle")[0].click()
        wait.until(lambda browser: len(browser.find_elements(By.CSS_SELECTOR, "#form-users-list input")) == 2)
        assert driver.find_element(By.CSS_SELECTOR, "#form-users-list input").get_attribute("value") == "Bob"
        assert dash_duo.get_logs() == []
    finally:
        server.should_exit = True
        thread.join(timeout=15)
        listener.close()
        assert not thread.is_alive()
