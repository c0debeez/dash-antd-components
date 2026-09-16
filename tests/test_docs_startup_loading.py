import json

from dash_startup_loading_plugin import get_config, reset_config
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait

from docs import create_app


def test_docs_startup_loading_matches_layout_background():
    try:
        create_app()
        config = get_config()
        assert config.background == "#f5f5f5"
        assert config.dark_background == "#111825"
        assert config.dash_theme_component_id == "usage-preferences"
        assert config.loader == "antd"
    finally:
        reset_config()


def test_message_docs_match_official_demos_without_dash_ribbons(dash_duo):
    try:
        server = create_app()
        dash_duo.start_server(server.extensions["dash"])
        dash_duo.driver.get(f"{dash_duo.server_url}/components/message")
        dash_duo.wait_for_element("#message-basic-open", timeout=30)

        cards = dash_duo.driver.find_elements(By.CSS_SELECTOR, '[data-usage-demo-id^="message-"]')
        assert len(cards) == 8
        assert dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-ribbon") == []

        dash_duo.find_element("#message-basic-open").click()
        dash_duo.wait_for_element(".ant-message-notice-icon-info", timeout=10)

        def message_text(driver):
            return driver.execute_script(
                "return Array.from(document.querySelectorAll('.ant-message'), element => element.textContent || '').join('\\n');"
            )

        dash_duo.find_element("#message-loading-open").click()
        WebDriverWait(dash_duo.driver, 3).until(lambda driver: "正在执行操作" in message_text(driver))
        WebDriverWait(dash_duo.driver, 5).until(lambda driver: "正在执行操作" not in message_text(driver))

        dash_duo.find_element("#message-update-open").click()
        WebDriverWait(dash_duo.driver, 3).until(lambda driver: "正在处理" in message_text(driver))
        WebDriverWait(dash_duo.driver, 5).until(lambda driver: "提示内容已更新" in message_text(driver))
        WebDriverWait(dash_duo.driver, 5).until(lambda driver: "提示内容已更新" not in message_text(driver))

        for count in range(1, 5):
            dash_duo.find_element("#message-stack-open").click()
            WebDriverWait(dash_duo.driver, 3).until(lambda driver, expected=f"第 {count} 条": expected in message_text(driver))
        dash_duo.find_element("#message-stack-destroy").click()
        WebDriverWait(dash_duo.driver, 3).until(lambda driver: "堆叠提示" not in message_text(driver))

        dash_duo.find_element("#message-stack-open").click()
        WebDriverWait(dash_duo.driver, 3).until(lambda driver: "第 5 条堆叠提示" in message_text(driver))
        stack_notice_count = WebDriverWait(dash_duo.driver, 3).until(
            lambda driver: driver.execute_script(
                "const holder = Array.from(document.querySelectorAll('.ant-message'))"
                ".find(element => (element.textContent || '').includes('第 5 条堆叠提示'));"
                "return holder ? holder.querySelectorAll('.ant-message-notice').length : 0;"
            )
        )
        assert stack_notice_count == 1
        dash_duo.find_element("#message-stack-destroy").click()
        WebDriverWait(dash_duo.driver, 3).until(lambda driver: "堆叠提示" not in message_text(driver))

        type_buttons = {}
        for button in dash_duo.find_elements("#message-types .ant-btn"):
            raw_id = button.get_attribute("id")
            if not raw_id.startswith("{"):
                continue
            button_id = json.loads(raw_id)
            if button_id.get("type") == "message-type-button":
                type_buttons[button_id["index"]] = button
        for message_type in ("success", "error", "warning"):
            button = type_buttons[message_type]
            button.click()
            dash_duo.wait_for_element(f".ant-message-notice-icon-{message_type}", timeout=10)

        dash_duo.find_element("#message-sequence-open").click()
        dash_duo.wait_for_contains_text(".ant-message", "操作已完成", timeout=10)

        def find_notice(driver, text):
            return next(
                (notice for notice in driver.find_elements(By.CSS_SELECTOR, ".ant-message-notice") if text in notice.text),
                False,
            )

        def inline_style(element, property_name):
            return dash_duo.driver.execute_script(
                "return arguments[0].style.getPropertyValue(arguments[1]);",
                element,
                property_name,
            )

        dash_duo.find_element("#message-style-object").click()
        object_notice = WebDriverWait(dash_duo.driver, 3).until(
            lambda driver: find_notice(driver, "This is a message with object styles")
        )
        assert "246, 255, 237" in inline_style(object_notice, "background-color")
        assert inline_style(object_notice, "border-radius") == "16px"
        object_title = object_notice.find_element(By.CSS_SELECTOR, ".ant-message-notice-title")
        assert "35, 120, 4" in inline_style(object_title, "color")

        dash_duo.find_element("#message-style-function").click()
        function_notice = WebDriverWait(dash_duo.driver, 3).until(
            lambda driver: find_notice(driver, "This is a message with function styles")
        )
        assert "255, 242, 240" in inline_style(function_notice, "background-color")
        function_title = function_notice.find_element(By.CSS_SELECTOR, ".ant-message-notice-title")
        assert "207, 19, 34" in inline_style(function_title, "color")
        assert dash_duo.get_logs() == []
    finally:
        reset_config()
