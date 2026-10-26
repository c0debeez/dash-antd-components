import json
import socket

from dash_splash_plugin import get_config, reset_config
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.wait import WebDriverWait
from src.callbacks.app import preferences
from src.config import ASSETS_PATH
from src.layouts.app.root import index_string

from src import create_app


def test_docs_startup_loading_matches_layout_background():
    try:
        create_app()
        config = get_config()
        assert config.library == "antd"
        assert config.loader == "antd"
        if hasattr(config, "background"):
            assert config.background == "#ffffff"
            assert config.dark_background == "#0d1117"
        assert config.color == "#1890ff"
        assert config.dark_color is None
        index = index_string()
        assert ":root.light{--layout-bg:#ffffff}" in index
        assert ":root.dark{--layout-bg:#0d1117}" in index
    finally:
        reset_config()


def test_docs_startup_preserves_layout_constraints_without_app_loading_overrides():
    index = index_string()

    assert "#usage-layout{display:flex;flex-direction:row;height:100vh" in index
    assert '<html class="bg-white dark:bg-[#0d1117]">' in index
    assert '<body class="bg-white dark:bg-[#0d1117]">' in index
    assert "#sider{transition:width" in index
    assert "usage-initializing" not in index
    assert "#sidebar-menu .ant-menu-item-icon" in index
    assert "classList.toggle('dark'" in index
    assert "style.colorScheme" in index
    assert "--layout-bg:#0d1117" in index
    assert "--sider-bg" not in index
    assert "html,body,#react-entry-point" in index
    assert "--usage-header-height:4rem" in index
    assert ':root[lang="en-us"] [data-locale]:not([data-locale="en-us"])' in index
    assert ':root[lang="zh-cn"] [data-locale]:not([data-locale="zh-cn"])' in index
    assert "#sidebar-menu .ant-menu-item-selected" not in index


def test_header_layer_stays_below_drawer():
    app = create_app({"TESTING": True})
    header = next(component for component in app.state.dash.layout._traverse_ids() if component.id == "header")
    assert "z-[900]" in header.className
    assert ".z-\\[900\\]{z-index:900}" in (ASSETS_PATH / "css" / "bundle.css").read_text(encoding="utf-8")


def test_theme_callbacks_do_not_override_root_background():
    source = preferences.register_callbacks.__code__.co_consts

    assert all("document.documentElement.style.backgroundColor" not in value for value in source if isinstance(value, str))


def test_english_preferences_do_not_flash_chinese_chrome(dash_duo):
    server = create_app()
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(server.state.dash, port=port)
    dash_duo.driver.execute_script(
        """
        localStorage.setItem(
            'preferences',
            JSON.stringify({
                theme: 'system',
                compact: false,
                happy: false,
                locale: 'en-us',
                direction: 'ltr'
            })
        );
        """
    )
    dash_duo.driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": """
                window.__visibleLocalizedChrome = [];
                const installLocalizedChromeObserver = () => {
                    if (!document.documentElement) {
                        setTimeout(installLocalizedChromeObserver, 0);
                        return;
                    }
                    const recordVisibleChrome = () => {
                        document.querySelectorAll('[data-locale]').forEach((element) => {
                            if (getComputedStyle(element).visibility === 'hidden') return;
                            const value = element.textContent || element.getAttribute('placeholder') || '';
                            const snapshot = `${element.id}:${element.dataset.locale}:${value}`;
                            if (!window.__visibleLocalizedChrome.includes(snapshot)) {
                                window.__visibleLocalizedChrome.push(snapshot);
                            }
                        });
                    };
                    new MutationObserver(recordVisibleChrome).observe(
                        document.documentElement,
                        {attributes: true, childList: true, subtree: true}
                    );
                    recordVisibleChrome();
                };
                installLocalizedChromeObserver();
            """
        },
    )

    dash_duo.driver.refresh()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.execute_script(
            """
            const menu = document.querySelector('#sidebar-menu[data-locale="en-us"]');
            const search = document.querySelector('#search-query[data-locale="en-us"]');
            const breadcrumb = document.querySelector('#page-header[data-locale="en-us"]');
            return Boolean(
                menu &&
                search &&
                breadcrumb &&
                getComputedStyle(menu).visibility === 'visible' &&
                getComputedStyle(search).visibility === 'visible' &&
                getComputedStyle(breadcrumb).visibility === 'visible'
            );
            """
        )
    )

    snapshots = dash_duo.driver.execute_script("return window.__visibleLocalizedChrome")
    assert snapshots
    assert all(":zh-cn:" not in snapshot for snapshot in snapshots)
    assert any(snapshot.startswith("sidebar-menu:en-us:") for snapshot in snapshots)
    assert any(snapshot.startswith("search-query:en-us:") for snapshot in snapshots)
    assert any(snapshot.startswith("page-header:en-us:") for snapshot in snapshots)


def test_language_switch_preserves_sidebar_menu_nodes(dash_duo):
    server = create_app()
    dash_duo.start_server(server.state.dash)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.execute_script("return document.querySelector('#sidebar-menu .ant-menu-item-selected') !== null")
    )
    dash_duo.driver.execute_script(
        """
        window.__menuBefore = document.getElementById('sidebar-menu');
        window.__selectedBefore = window.__menuBefore.querySelector('.ant-menu-item-selected');
        """
    )
    dash_duo.find_element("#language-trigger").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.execute_script("return document.getElementById('sidebar-menu')?.dataset.locale === 'en-us'")
    )
    assert dash_duo.driver.execute_script(
        """
        const menu = document.getElementById('sidebar-menu');
        return menu === window.__menuBefore &&
            menu.querySelector('.ant-menu-item-selected') === window.__selectedBefore &&
            menu.textContent.includes('Overview') &&
            getComputedStyle(menu).visibility === 'visible';
        """
    )


def test_message_docs_match_official_demos_without_dash_ribbons(dash_duo):
    try:
        server = create_app()
        dash_duo.start_server(server.state.dash)
        dash_duo.driver.execute_script(
            "localStorage.setItem('preferences', JSON.stringify({theme:'system', locale:'zh-cn'}));"
        )
        dash_duo.driver.get(f"{dash_duo.server_url}/components/message")
        dash_duo.wait_for_element("#message-basic-open", timeout=30)

        cards = dash_duo.driver.find_elements(By.CSS_SELECTOR, '[data-usage-demo-id^="message-"]')
        assert {card.get_attribute("data-usage-demo-id") for card in cards} == {
            "message-basic",
            "message-duration",
            "message-loading",
            "message-types",
            "message-config",
            "message-stack",
            "message-update",
            "message-sequence",
            "message-semantic-style",
        }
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
            dash_duo.driver.execute_script("arguments[0].scrollIntoView({block:'center'});", button)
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
        assert isinstance(object_notice, WebElement)
        assert "246, 255, 237" in inline_style(object_notice, "background-color")
        assert inline_style(object_notice, "border-radius") == "16px"
        object_title = object_notice.find_element(By.CSS_SELECTOR, ".ant-message-notice-title")
        assert "35, 120, 4" in inline_style(object_title, "color")

        dash_duo.find_element("#message-style-python").click()
        function_notice = WebDriverWait(dash_duo.driver, 3).until(
            lambda driver: find_notice(driver, "This is a message with Python styles")
        )
        assert isinstance(function_notice, WebElement)
        assert "255, 242, 240" in inline_style(function_notice, "background-color")
        function_title = function_notice.find_element(By.CSS_SELECTOR, ".ant-message-notice-title")
        assert "207, 19, 34" in inline_style(function_title, "color")
        assert dash_duo.get_logs() == []
    finally:
        reset_config()
