"""Native requests, errors, cancellation, download and shared appearance."""

import asyncio
import socket
import threading

import uvicorn
from fastapi import APIRouter, Body, Header
from fastapi.responses import Response, StreamingResponse
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

from src import asgi_app, create_app


def explorer_routes():
    router = APIRouter()

    @router.get("/api/explorer-test/{record}", tags=["Explorer test"])
    async def echo(record: str, q: str, authorization: str | None = Header(None)):
        return {"record": record, "q": q, "authenticated": authorization == "Bearer test-token"}

    @router.post("/api/explorer-test", tags=["Explorer test"])
    async def post_echo(value: dict = Body()):
        return value

    @router.get("/api/explorer-stream", tags=["Explorer test"])
    async def stream():
        async def chunks():
            for index in range(100):
                yield f"data: {index}\n\n"
                await asyncio.sleep(0.2)

        return StreamingResponse(chunks(), media_type="text/event-stream")

    @router.get("/api/explorer-binary", tags=["Explorer test"])
    async def binary():
        return Response(b"binary-response", media_type="application/octet-stream")

    return router.routes


def test_native_openapi_requests_and_theme(dash_duo, tmp_path):
    app = create_app({"TESTING": True, "DEV_TOOLS": True})
    app.router.routes[0:0] = explorer_routes()
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    server = uvicorn.Server(uvicorn.Config(asgi_app(app), log_config=None, access_log=False))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
    thread.start()
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 40)
    base = f"http://127.0.0.1:{listener.getsockname()[1]}"

    def fill(selector, value):
        element = driver.find_element(By.CSS_SELECTOR, selector)
        driver.execute_script("arguments[0].scrollIntoView({block:'center'})", element)
        element.send_keys(Keys.CONTROL, "a")
        element.send_keys(value)
        element.send_keys(Keys.TAB)

    def select(path, method="GET"):
        if driver.find_elements(By.CSS_SELECTOR, ".openapi-debugger.ant-drawer-open"):
            driver.find_element(By.CSS_SELECTOR, ".openapi-debugger .ant-drawer-close").click()
            wait.until(lambda browser: not browser.find_elements(By.CSS_SELECTOR, ".openapi-debugger.ant-drawer-open"))
        item = next(
            element
            for element in driver.find_elements(By.CSS_SELECTOR, "#openapi-menu .ant-menu-item")
            if element.get_attribute("data-menu-id").endswith(f"{method} {path}")
        )
        driver.execute_script("arguments[0].scrollIntoView({block:'center'})", item)
        item.click()
        wait.until(lambda browser: path in browser.find_element(By.ID, "openapi-endpoint").text)
        driver.find_element(By.ID, "openapi-debug").click()
        wait.until(lambda browser: browser.find_elements(By.CSS_SELECTOR, ".openapi-debugger.ant-drawer-open"))
        wait.until(
            lambda browser: browser.execute_script("""
            const panel=document.querySelector('.openapi-debugger .ant-drawer-content-wrapper');
            return panel && panel.getBoundingClientRect().right <= window.innerWidth + 1;
        """)
        )

    def send():
        wait.until(lambda browser: browser.find_element(By.ID, "openapi-send").is_enabled())
        button = driver.find_element(By.ID, "openapi-send")
        driver.execute_script("arguments[0].scrollIntoView({block:'center'})", button)
        button.click()

    try:
        wait.until(lambda _: server.started)
        driver.set_window_size(1440, 1000)
        driver.get(base + "/docs")
        wait.until(lambda browser: browser.find_elements(By.CSS_SELECTOR, "#openapi-menu .ant-menu-item"))
        assert "AlibabaSans" in driver.execute_script(
            "return getComputedStyle(document.querySelector('#openapi-title')).fontFamily"
        )
        assert not driver.find_elements(By.ID, "openapi-reload")
        assert not driver.find_elements(By.CSS_SELECTOR, '#openapi-explorer a[href$="/api/openapi.json"]')
        driver.refresh()
        wait.until(lambda browser: browser.find_elements(By.CSS_SELECTOR, "#openapi-menu .ant-menu-item"))
        fill("#openapi-search", "no-endpoint-matches")
        wait.until(lambda browser: browser.find_element(By.ID, "openapi-empty").is_displayed())
        wait.until(lambda browser: not browser.find_element(By.ID, "openapi-send").is_enabled())
        fill("#openapi-search", "Explorer test")
        wait.until(lambda browser: len(browser.find_elements(By.CSS_SELECTOR, "#openapi-menu .ant-menu-item")) == 4)
        assert not driver.find_element(By.ID, "sider").is_displayed()
        driver.find_element(By.ID, "openapi-authorize").click()
        wait.until(lambda browser: browser.find_element(By.ID, "openapi-token").is_displayed())
        fill("#openapi-token", "test-token")
        driver.find_element(By.ID, "openapi-auth-save").click()
        wait.until(lambda browser: "已授权" in browser.find_element(By.ID, "openapi-authorize").text)
        assert driver.find_elements(By.CSS_SELECTOR, "#openapi-debug .anticon-caret-right")
        select("/api/explorer-test/{record}")
        for index, value in enumerate(["hello", "a & b"]):
            fill(f"input[id*=openapi-param][id*='\"index\":{index}']", value)
        send()
        wait.until(lambda browser: '"authenticated": true' in browser.find_element(By.ID, "openapi-response").text)
        assert driver.find_elements(By.CSS_SELECTOR, "#openapi-send .anticon-caret-right")
        assert "200" in driver.find_element(By.ID, "openapi-status").text
        select("/api/explorer-test", "POST")
        wait.until(lambda browser: browser.find_element(By.ID, "openapi-body").is_displayed())
        fill("#openapi-body", '{"message":"native"}')
        send()
        wait.until(lambda browser: '"message": "native"' in browser.find_element(By.ID, "openapi-response").text)
        fill("#openapi-body", "invalid JSON")
        send()
        wait.until(lambda browser: "JSON" in browser.find_element(By.ID, "openapi-status").text)
        select("/api/explorer-stream")
        send()
        wait.until(lambda browser: "data:" in browser.find_element(By.ID, "openapi-response").text)
        assert not driver.find_elements(By.ID, "openapi-cancel")
        driver.find_element(By.CSS_SELECTOR, ".openapi-debugger .ant-drawer-close").click()
        wait.until(lambda browser: "取消" in browser.find_element(By.ID, "openapi-status").get_attribute("textContent"))
        select("/api/explorer-binary")
        send()
        wait.until(lambda browser: browser.find_element(By.ID, "openapi-download").is_displayed())
        assert driver.find_element(By.ID, "openapi-download").get_attribute("href").startswith("blob:")
        driver.find_element(By.CSS_SELECTOR, ".openapi-debugger .ant-drawer-close").click()
        wait.until(lambda browser: not browser.find_elements(By.CSS_SELECTOR, ".openapi-debugger.ant-drawer-open"))
        driver.execute_script("document.getElementById('content-scroll').scrollTop=0")
        driver.find_element(By.ID, "openapi-authorize").click()
        wait.until(lambda browser: browser.find_element(By.ID, "openapi-token").is_displayed())
        assert driver.find_element(By.ID, "openapi-token").get_attribute("value") == "test-token"
        driver.find_element(By.ID, "openapi-auth-clear").click()
        wait.until(lambda browser: browser.find_element(By.ID, "openapi-authorize").text == "授权")
        select("/api/explorer-test/{record}")
        for index, value in enumerate(["hello", "a & b"]):
            fill(f"input[id*=openapi-param][id*='\"index\":{index}']", value)
        send()
        wait.until(lambda browser: '"authenticated": false' in browser.find_element(By.ID, "openapi-response").text)
        driver.find_element(By.CSS_SELECTOR, ".openapi-debugger .ant-drawer-close").click()
        wait.until(lambda browser: not browser.find_elements(By.CSS_SELECTOR, ".openapi-debugger.ant-drawer-open"))
        for mode in ("dark", "light"):
            driver.execute_script("dash_clientside.set_props('preferences', {data:{theme:arguments[0],locale:'zh-cn'}})", mode)
            wait.until(
                lambda browser, mode=mode: browser.execute_script(
                    "return document.documentElement.classList.contains(arguments[0])", mode
                )
            )
            wait.until(
                lambda browser, mode=mode: (
                    browser.execute_script(
                        "return getComputedStyle(document.getElementById('openapi-search')"
                        ".closest('.ant-input-affix-wrapper')).backgroundColor"
                    )
                    == ("rgb(22, 27, 34)" if mode == "dark" else "rgb(255, 255, 255)")
                )
            )
            driver.execute_script("document.getElementById('content-scroll').scrollTop=0")
            driver.save_screenshot(str(tmp_path / f"openapi-native-{mode}.png"))
        driver.set_window_size(390, 844)
        assert driver.execute_script("return document.documentElement.scrollWidth <= window.innerWidth")
        driver.save_screenshot(str(tmp_path / "openapi-native-mobile.png"))
        driver.set_window_size(1440, 1000)
        driver.get(base + "/")
        wait.until(lambda browser: browser.find_element(By.ID, "header-api-docs").is_displayed())
        assert driver.find_element(By.ID, "header-api-docs").get_attribute("aria-label") == "API 文档"
        driver.execute_script("window.openapiNavigationMarker='same-document'")
        driver.find_element(By.ID, "header-api-docs").click()
        wait.until(lambda browser: browser.current_url == base + "/docs")
        wait.until(lambda browser: browser.find_elements(By.CSS_SELECTOR, "#openapi-menu .ant-menu-item"))
        assert driver.execute_script("return window.openapiNavigationMarker") == "same-document"
        assert not driver.find_element(By.ID, "sider").is_displayed()
        assert dash_duo.get_logs() == []
    except Exception:
        driver.save_screenshot(str(tmp_path / "openapi-failure.png"))
        raise
    finally:
        server.should_exit = True
        thread.join(timeout=15)
        listener.close()
        assert not thread.is_alive()
