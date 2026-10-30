"""Native generator streaming and incremental form edits in the docs shell."""

import socket
import threading

import uvicorn
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from src import asgi_app, create_app


def test_streaming_and_patch_preserve_browser_state(dash_duo):
    app = create_app({"TESTING": True})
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
        driver.find_element(By.ID, "event-source-native-stop").click()
        wait.until(lambda browser: browser.find_element(By.ID, "event-source-native-start").is_enabled())
        assert driver.find_element(By.ID, "event-source-native-stop").is_enabled() is False
        start.click()
        wait.until(lambda browser: "标签页关闭" in browser.find_element(By.ID, "event-source-native-output").text)
        wait.until(lambda browser: browser.find_element(By.ID, "event-source-native-start").is_enabled())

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
