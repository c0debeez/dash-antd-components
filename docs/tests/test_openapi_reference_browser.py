"""Real contracts drive localized reference views, examples and multipart requests."""

import socket
import threading

import pytest
import uvicorn
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

from src import asgi_app, create_app


class CaptureDashBodies:
    def __init__(self, app, bodies):
        self.app = app
        self.bodies = bodies

    async def __call__(self, scope, receive, send):
        capture = scope.get("type") == "http" and scope.get("path", "").endswith("/_dash-update-component")
        chunks = []

        async def capture_receive():
            message = await receive()
            if capture and message["type"] == "http.request":
                chunks.append(message.get("body", b""))
            return message

        await self.app(scope, capture_receive, send)
        if capture:
            self.bodies.append(b"".join(chunks))


@pytest.fixture
def reference_browser(dash_duo):
    app = create_app({"TESTING": True, "DEV_TOOLS": True})
    bodies = []
    app.add_middleware(CaptureDashBodies, bodies=bodies)
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    server = uvicorn.Server(uvicorn.Config(asgi_app(app), log_config=None, access_log=False))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
    thread.start()
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 40)
    try:
        wait.until(lambda _: server.started)
        driver.set_window_size(1600, 1100)
        driver.get(f"http://127.0.0.1:{listener.getsockname()[1]}/docs")
        wait.until(lambda browser: len(browser.find_elements(By.CSS_SELECTOR, "#openapi-menu .ant-menu-item")) == 8)
        yield driver, wait, bodies
    finally:
        server.should_exit = True
        thread.join(timeout=15)
        listener.close()
        assert not thread.is_alive()


def select_operation(driver, wait, method, path):
    item = driver.find_element(By.CSS_SELECTOR, f'#openapi-menu li[data-menu-id$="{method} {path}"]')
    driver.execute_script("arguments[0].scrollIntoView({block:'center'})", item)
    item.click()
    wait.until(lambda browser: path in browser.find_element(By.ID, "openapi-endpoint").text)


def choose_segment(driver, identity, text):
    option = next(
        item for item in driver.find_element(By.ID, identity).find_elements(By.CSS_SELECTOR, "label") if item.text == text
    )
    driver.execute_script("arguments[0].scrollIntoView({block:'center'})", option)
    option.click()


def open_debugger(driver, wait):
    driver.find_element(By.ID, "openapi-debug").click()
    wait.until(
        lambda browser: browser.execute_script("""
        const panel=document.querySelector('.openapi-debugger.ant-drawer-open .ant-drawer-content-wrapper');
        return panel && panel.getBoundingClientRect().right <= window.innerWidth + 1;
    """)
    )


def close_debugger(driver, wait):
    driver.find_element(By.CSS_SELECTOR, ".openapi-debugger .ant-drawer-close").click()
    wait.until(lambda browser: not browser.find_elements(By.CSS_SELECTOR, ".openapi-debugger.ant-drawer-open"))


def test_reference_localization_examples_upload_and_privacy(reference_browser, dash_duo, tmp_path):
    driver, wait, bodies = reference_browser
    assert "API 文档" in driver.find_element(By.ID, "openapi-title").text
    assert "下载文件" in driver.find_element(By.ID, "openapi-detail").text
    assert "文档示例" in driver.find_element(By.ID, "openapi-menu").text
    assert driver.find_element(By.ID, "header-api-docs").get_attribute("aria-current") == "page"
    assert driver.execute_script("""
        const icon=document.querySelector('#header-api-docs .dac-icon-component > span');
        const style=getComputedStyle(icon);
        return style.maskImage.includes('/assets/images/api-docs.svg') && icon.clientWidth===20 && icon.clientHeight===20;
    """)
    assert not driver.find_elements(By.CSS_SELECTOR, "#sidebar-menu .ant-menu-item-selected")
    assert driver.execute_script("""
        const button=document.getElementById('header-api-docs').getBoundingClientRect();
        const theme=document.getElementById('theme-trigger').getBoundingClientRect();
        return button.left>=theme.right && Math.abs(button.top-theme.top)<2;
    """)
    assert (
        driver.execute_script(
            "return getComputedStyle(document.querySelector('.openapi-grid')).gridTemplateColumns.split(' ').length"
        )
        == 3
    )
    assert not driver.find_element(By.ID, "sider").is_displayed()
    assert driver.find_element(By.ID, "header").is_displayed()
    select_operation(driver, wait, "POST", "/api/upload")
    wait.until(lambda browser: '"success": true' in browser.find_element(By.ID, "openapi-response-example").text)
    assert not driver.find_element(By.ID, "openapi-generated").is_displayed()
    assert "请求正文结构" in driver.find_element(By.ID, "openapi-request-schema").text
    choose_segment(driver, "openapi-example-language", "Python")
    wait.until(lambda browser: "requests.request" in browser.find_element(By.ID, "openapi-request-example").text)
    driver.find_element(By.ID, "openapi-authorize").click()
    token = driver.find_element(By.ID, "openapi-token")
    wait.until(lambda _: token.is_displayed())
    modal_text = driver.execute_script("return arguments[0].closest('[role=dialog]').textContent", token)
    assert "Authorization: Bearer <token>" in modal_text
    assert driver.execute_script("""
        return getComputedStyle(document.getElementById('openapi-auth-clear')).backgroundColor !== 'rgba(0, 0, 0, 0)';
    """)
    driver.save_screenshot(str(tmp_path / "reference-authorization.png"))
    token.send_keys("private-doc-token")
    driver.find_element(By.ID, "openapi-auth-save").click()
    wait.until(lambda browser: "已授权" in browser.find_element(By.ID, "openapi-authorize").text)
    open_debugger(driver, wait)
    file = tmp_path / "upload.txt"
    file.write_text("hello", encoding="utf-8")
    driver.find_element(By.CSS_SELECTOR, '#openapi-files input[type="file"]').send_keys(str(file))
    wait.until(lambda browser: "upload.txt" in browser.find_element(By.ID, "openapi-files-label").text)
    driver.find_element(By.ID, "openapi-send").click()
    wait.until(lambda browser: '"size": 5' in browser.find_element(By.ID, "openapi-response").text)
    assert "200" in driver.find_element(By.ID, "openapi-status").text
    close_debugger(driver, wait)
    assert "private-doc-token" not in driver.find_element(By.ID, "openapi-request-example").text
    assert all(b"private-doc-token" not in body for body in bodies)
    driver.execute_script("dash_clientside.set_props('openapi-response-code', {value:'400'})")
    wait.until(lambda browser: "未提供上传文件" in browser.find_element(By.ID, "openapi-responses").text)
    driver.find_element(By.ID, "language-trigger").click()
    wait.until(lambda browser: "OpenAPI Documentation" in browser.find_element(By.ID, "openapi-title").text)
    assert driver.find_element(By.ID, "header-api-docs").get_attribute("aria-label") == "API Documentation"
    assert "Button Download" in driver.find_element(By.ID, "openapi-detail").text
    select_operation(driver, wait, "POST", "/api/upload")
    wait.until(lambda browser: "Accept upload examples" in browser.find_element(By.ID, "openapi-detail").text)
    assert driver.find_element(By.ID, "openapi-search").get_attribute("placeholder") == "Search endpoints, paths or tags"
    driver.execute_script("dash_clientside.set_props('preferences', {data:{theme:'dark',locale:'en-us'}})")
    wait.until(
        lambda browser: (
            browser.execute_script(
                "return getComputedStyle(document.getElementById('openapi-search')"
                ".closest('.ant-input-affix-wrapper')).backgroundColor"
            )
            == "rgb(22, 27, 34)"
        )
    )
    driver.execute_script("document.getElementById('content-scroll').scrollTop=0")
    driver.save_screenshot(str(tmp_path / "reference-dark.png"))
    driver.execute_script("dash_clientside.set_props('preferences', {data:{theme:'light',locale:'en-us'}})")
    wait.until(
        lambda browser: (
            browser.execute_script(
                "return getComputedStyle(document.getElementById('openapi-search')"
                ".closest('.ant-input-affix-wrapper')).backgroundColor"
            )
            == "rgb(255, 255, 255)"
        )
    )
    driver.save_screenshot(str(tmp_path / "reference-light.png"))
    driver.set_window_size(390, 844)
    assert driver.find_element(By.ID, "header-api-docs").is_displayed()
    wait.until(lambda browser: not browser.execute_script("return document.getElementById('openapi-directory-details').open"))
    assert driver.execute_script("const g=document.querySelector('.openapi-grid'); return g.scrollWidth<=g.clientWidth")
    choose_segment(driver, "openapi-example-view", "Response example")
    wait.until(lambda browser: not browser.find_element(By.ID, "openapi-request-panel").is_displayed())
    assert driver.find_element(By.ID, "openapi-response-panel").is_displayed()
    driver.execute_script("document.getElementById('content-scroll').scrollTop=0")
    driver.save_screenshot(str(tmp_path / "reference-mobile.png"))
    assert dash_duo.get_logs() == []


def test_schema_generated_field_editor_submits_without_python_roundtrip(reference_browser, dash_duo):
    driver, wait, bodies = reference_browser
    select_operation(driver, wait, "POST", "/api/event-source-post")
    open_debugger(driver, wait)
    choose_segment(driver, "openapi-body-mode", "字段")
    field = driver.find_element(By.CSS_SELECTOR, 'input[id*="openapi-body-param"]')
    field.send_keys(Keys.CONTROL, "a")
    field.send_keys("private-stream-prompt")
    field.send_keys(Keys.TAB)
    wait.until(lambda browser: "private-stream-prompt" in browser.find_element(By.ID, "openapi-body").get_attribute("value"))
    driver.find_element(By.ID, "openapi-send").click()
    wait.until(lambda browser: "data:" in browser.find_element(By.ID, "openapi-response").text)
    assert not driver.find_elements(By.ID, "openapi-cancel")
    close_debugger(driver, wait)
    wait.until(lambda browser: "取消" in browser.find_element(By.ID, "openapi-status").get_attribute("textContent"))
    assert all(b"private-stream-prompt" not in body for body in bodies)
    assert dash_duo.get_logs() == []
