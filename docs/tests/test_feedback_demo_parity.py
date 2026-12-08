import re
from importlib import import_module
from pathlib import Path

import pytest
from dash import Dash, dcc, html
from plotly.io.json import to_json_plotly
from selenium.common.exceptions import TimeoutException
from selenium.webdriver import ActionChains, Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac

PAGES = (
    "alert",
    "drawer",
    "message",
    "modal",
    "notification",
    "popconfirm",
    "progress",
    "result",
    "skeleton",
    "spin",
    "watermark",
)


def demos_for(page):
    return import_module(f"src.layouts.feedback.{page}.layout").DEMOS


@pytest.mark.parametrize("page", PAGES)
def test_feedback_demos_mount_and_serialize(page):
    markdown = Path(__file__).resolve().parents[1] / "src" / "resources" / "markdown" / "feedback" / f"{page}.md"
    card_ids = re.findall(r"<!-- demo:([\w-]+) -->", markdown.read_text())
    demos = {demo.id: demo for demo in demos_for(page)}
    assert len(card_ids) == len(demos)
    assert set(card_ids) == set(demos)
    for card_id in card_ids:
        demo = demos[card_id]
        for locale in ("zh-cn", "en-us"):
            assert to_json_plotly(demo.layout_for(locale))
            assert demo.python_source_for(locale)


def start_page(dash_duo, tmp_path, page, selected=None):
    demos = [demo for demo in demos_for(page) if selected is None or demo.id in selected]
    js = "\n".join(demo.javascript_source for demo in demos if demo.javascript)
    if js:
        (tmp_path / "feedback-demo-functions.js").write_text(js)
    app = Dash(__name__, assets_folder=str(tmp_path), suppress_callback_exceptions=True)
    app.layout = html.Div(
        dac.ConfigProvider(
            dac.App([dcc.Store(id="locale", data="zh-cn"), *[html.Div(demo.layout_for("zh-cn")) for demo in demos]]),
            locale="zh_CN",
        ),
        id="feedback-test-root",
    )
    import_module(f"src.callbacks.feedback.{page}").register_callbacks(app)
    dash_duo.start_server(app)
    try:
        dash_duo.wait_for_element("#feedback-test-root")
    except TimeoutException as error:
        raise AssertionError(dash_duo.get_logs()) from error
    return WebDriverWait(dash_duo.driver, 7, poll_frequency=0.05)


def test_message_sequence_waits_for_each_close_and_can_repeat(dash_duo, tmp_path):
    wait = start_page(dash_duo, tmp_path, "message", {"message-sequence"})
    button = dash_duo.wait_for_element("#message-sequence-open")
    selector = ".ant-message-notice"
    expected = ["正在执行操作", "加载完成", "操作已完成"]
    for _ in range(2):
        dash_duo.driver.execute_script(
            """
            window.feedbackMessages = [];
            window.feedbackObserver?.disconnect();
            window.feedbackObserver = new MutationObserver(() => {
                for (const el of document.querySelectorAll(".ant-message-notice")) {
                    if (el.dataset.feedbackSeen) continue;
                    el.dataset.feedbackSeen = "true";
                    window.feedbackMessages.push(el.textContent);
                }
            });
            window.feedbackObserver.observe(document.body, {childList: true, subtree: true});
            """
        )
        button.click()
        for message in expected:
            wait.until(
                lambda driver, message=message: (
                    len(notices := driver.find_elements(By.CSS_SELECTOR, selector)) == 1 and message in notices[0].text
                )
            )
            assert not button.is_enabled()
        wait.until(lambda _: button.is_enabled())
        wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, selector)))
        seen = dash_duo.driver.execute_script("return window.feedbackMessages")
        assert len(seen) == len(expected)
        assert all(message in notice for message, notice in zip(expected, seen, strict=True))
    assert not dash_duo.get_logs()


def test_modal_loading_recovers_on_each_open(dash_duo, tmp_path):
    wait = start_page(dash_duo, tmp_path, "modal", {"modal-loading"})
    skeleton = (By.CSS_SELECTOR, ".ant-modal .ant-skeleton")
    dialog = (By.CSS_SELECTOR, ".ant-modal-container")
    for _ in range(2):
        dash_duo.wait_for_element("#modal-loading-open").click()
        wait.until(EC.visibility_of_element_located(skeleton))
        wait.until(EC.invisibility_of_element_located(skeleton))
        assert "内容加载完成。" in wait.until(EC.visibility_of_element_located(dialog)).text
        dash_duo.wait_for_element(".ant-modal-close").click()
        wait.until(EC.invisibility_of_element_located(dialog))
    assert not dash_duo.get_logs()


def test_drawer_footer_closes_and_loading_can_reload(dash_duo, tmp_path):
    wait = start_page(dash_duo, tmp_path, "drawer", {"drawer-size", "drawer-loading"})
    drawer = (By.CSS_SELECTOR, ".ant-drawer-open .ant-drawer-content-wrapper")
    skeleton = (By.CSS_SELECTOR, ".ant-drawer .ant-skeleton")
    for action in ("cancel", "ok"):
        dash_duo.wait_for_element("#drawer-size-open").click()
        button = wait.until(EC.element_to_be_clickable((By.ID, f"drawer-size-{action}")))
        assert button.find_element(By.XPATH, "ancestor::*[contains(@class, 'ant-drawer-footer')]")
        button.click()
        wait.until(EC.invisibility_of_element_located(drawer))

    dash_duo.wait_for_element("#drawer-loading-open").click()
    for attempt in range(2):
        if attempt:
            dash_duo.wait_for_element("#drawer-loading-reload").click()
        wait.until(EC.visibility_of_element_located(skeleton))
        wait.until(EC.invisibility_of_element_located(skeleton))
        dash_duo.wait_for_contains_text(".ant-drawer-open .ant-drawer-body", "这是抽屉中的内容。")
    assert not dash_duo.get_logs()


def test_notification_action_destroys_only_its_notice(dash_duo, tmp_path):
    wait = start_page(dash_duo, tmp_path, "notification", {"notification-icon-actions", "notification-destroy"})
    dash_duo.wait_for_element("#notification-destroy-open").click()
    for action, result in (("later", "已安排稍后处理。"), ("view", "文件预览：示例报告")):
        dash_duo.wait_for_element("#notification-custom-actions").click()
        button = wait.until(EC.element_to_be_clickable((By.ID, f"notification-action-{action}")))
        button.click()
        wait.until(EC.invisibility_of_element_located((By.ID, f"notification-action-{action}")))
        dash_duo.wait_for_contains_text("#notification-action-result", result)
        assert len(dash_duo.find_elements(".ant-notification-notice")) == 1
    assert not dash_duo.get_logs()


def test_alert_reopens_after_close_animation(dash_duo, tmp_path):
    wait = start_page(dash_duo, tmp_path, "alert", {"alert-smooth-close"})
    notice = (By.CSS_SELECTOR, "#alert-smooth-slot .ant-alert")
    reopen = dash_duo.wait_for_element("#alert-smooth-reopen")
    for _ in range(2):
        assert not reopen.is_enabled()
        dash_duo.wait_for_element("#alert-smooth-slot .ant-alert-close-icon").click()
        wait.until(EC.invisibility_of_element_located(notice))
        wait.until(lambda _: reopen.is_enabled())
        reopen.click()
        wait.until(EC.visibility_of_element_located(notice))
    assert not dash_duo.get_logs()


def test_popconfirm_async_completion_and_keyboard_focus(dash_duo, tmp_path):
    wait = start_page(dash_duo, tmp_path, "popconfirm", {"popconfirm-async", "popconfirm-promise", "popconfirm-trigger"})
    for kind in ("async", "promise"):
        trigger = dash_duo.wait_for_element(f"#popconfirm-{kind}-trigger")
        trigger.send_keys(Keys.ENTER)
        popup = (By.CSS_SELECTOR, ".ant-popconfirm:not(.ant-popover-hidden)")
        confirm = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, f"{popup[1]} .ant-btn-primary")))
        confirm.send_keys(Keys.ENTER)
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, f"{popup[1]} .ant-btn-loading")))
        wait.until(EC.invisibility_of_element_located(popup))
        result = "#popconfirm-async-output" if kind == "async" else "#popconfirm-promise-result"
        dash_duo.wait_for_contains_text(result, "已确认执行")
        if kind == "promise":
            assert dash_duo.driver.switch_to.active_element == trigger
    focus_trigger = dash_duo.wait_for_element("#popconfirm-focus-trigger")
    dash_duo.driver.execute_script("arguments[0].focus()", focus_trigger)
    wait.until(EC.visibility_of_element_located(popup))
    assert dash_duo.driver.switch_to.active_element == focus_trigger
    assert not dash_duo.get_logs()


def test_modal_named_footer_and_drag(dash_duo, tmp_path):
    wait = start_page(dash_duo, tmp_path, "modal", {"modal-footer-render", "modal-draggable"})
    dash_duo.wait_for_element("#modal-footer-render-open").click()
    summary = (By.CSS_SELECTOR, ".ant-modal-footer summary")
    wait.until(EC.element_to_be_clickable(summary)).send_keys(Keys.ENTER)
    assert dash_duo.wait_for_element(".ant-modal-footer code").text == "footer(...)"
    dash_duo.wait_for_element("#modal-footer-render-ok").click()
    wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, ".ant-modal-container")))

    dash_duo.wait_for_element("#modal-draggable-open").click()
    title_selector = ".dac-feedback-modal-drag-handle"
    wait.until(
        lambda driver: driver.execute_script(
            "const dialog = document.querySelector(arguments[0])?.closest('[role=dialog]');"
            "return dialog && getComputedStyle(dialog).transform === 'none';",
            title_selector,
        )
    )
    title = dash_duo.wait_for_element(title_selector)
    ActionChains(dash_duo.driver).move_to_element(title).click_and_hold().move_by_offset(50, 40).release().perform()
    wait.until(
        lambda driver: driver.execute_script(
            "const panel = document.querySelector(arguments[0])?.closest('.ant-modal-render > div');"
            "return panel && Number(panel.dataset.x) >= 45 && Number(panel.dataset.y) >= 35;",
            title_selector,
        )
    )
    assert not dash_duo.get_logs()


def test_skeleton_starts_with_content_and_recovers(dash_duo, tmp_path):
    wait = start_page(dash_duo, tmp_path, "skeleton", {"skeleton-children"})
    title = (By.XPATH, "//h4[contains(., '设计语言')]")
    wait.until(EC.visibility_of_element_located(title))
    dash_duo.wait_for_element("#skeleton-children-toggle").click()
    wait.until(EC.invisibility_of_element_located(title))
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".ant-skeleton")))
    wait.until(EC.visibility_of_element_located(title))
    assert not dash_duo.get_logs()
