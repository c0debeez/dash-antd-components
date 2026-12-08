import asyncio
from types import SimpleNamespace

from dash import Dash
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from src.__init__ import create_app
from src.callbacks.data_display.card import register_callbacks as register_card_callbacks
from src.callbacks.data_entry.tree_select import register_callbacks as register_tree_select_callbacks
from src.callbacks.data_entry.upload import register_callbacks as register_upload_callbacks
from src.callbacks.extensions.event_source import simulate_openai_stream
from src.callbacks.feedback.message import register_callbacks as register_message_callbacks
from src.callbacks.feedback.notification import register_callbacks as register_notification_callbacks
from src.callbacks.feedback.result import register_callbacks as register_result_callbacks
from src.callbacks.general.button import register_action_callbacks
from src.callbacks.navigation.dropdown import register_callbacks as register_dropdown_callbacks


def callback_by_name(app, name):
    return next(
        callback.__wrapped__
        for entry in app.callback_map.values()
        if (callback := entry.get("callback")) is not None and callback.__wrapped__.__name__ == name
    )


def test_button_running_label_is_localized_by_clientside_callback():
    app = Dash(__name__)
    register_action_callbacks(app)

    loading_callback = next(entry for entry in app._callback_list if entry["no_output"])
    assert loading_callback["running"]["running"] == {"feedback-auto-spin-demo.loading": True}
    label_callback = next(entry for entry in app._callback_list if entry["output"] == "feedback-auto-spin-demo.children")
    assert label_callback["inputs"] == [
        {"id": "feedback-auto-spin-demo", "property": "loading"},
        {"id": "locale", "property": "data"},
    ]
    assert "english ? 'Processing' : '处理中'" in app._inline_scripts[-1]
    assert "english ? 'Button demo' : '按钮示例'" in app._inline_scripts[-1]


def test_message_update_preserves_loading_then_success_in_both_locales():
    app = Dash(__name__)
    register_message_callbacks(app)

    start = callback_by_name(app, "start_message_update")
    finish = callback_by_name(app, "finish_message_update")
    for locale, loading, success in (
        ("zh-cn", "正在处理...", "提示内容已更新"),
        ("en-us", "Processing...", "Prompt content has been updated"),
    ):
        message, disabled, intervals = start(1, locale)
        assert (message.content, disabled, intervals) == (loading, False, 0)
        message, disabled = finish(1, locale)
        assert (message.content, disabled) == (success, True)


def test_other_interactive_examples_use_current_locale():
    app = Dash(__name__)
    for register in (
        register_card_callbacks,
        register_result_callbacks,
        register_notification_callbacks,
        register_dropdown_callbacks,
    ):
        register(app)

    assert callback_by_name(app, "update_first_card_tab")("tab1", "en-us") == "Content 1"
    toggle_result = callback_by_name(app, "toggle_result_status")
    assert toggle_result(1, "en-us") == ("error", "Operation failed")
    assert toggle_result(2, "en-us") == ("success", "Operation successful")
    assert callback_by_name(app, "update_notification")(2, "en-us")[0] == "Notification updated 2 times"
    assert callback_by_name(app, "show_dropdown_selection")([], "en-us") == "Nothing selected"


def test_notification_basic_returns_localized_component(monkeypatch):
    app = Dash(__name__)
    register_notification_callbacks(app)
    monkeypatch.setattr(
        "src.callbacks.feedback.notification.ctx",
        SimpleNamespace(triggered_id={"type": "notification-basic-button", "kind": "success"}),
    )
    render = callback_by_name(app, "open_basic_notification")
    english = render([1, None, None, None], "en-us")
    chinese = render([1, None, None, None], "zh-cn")
    assert english.title == "Success notification"
    assert chinese.title == "成功通知"
    assert english.notificationKey == "success"
    assert english.operation == "open"


def test_notification_state_displays_only_click_and_close_counts():
    app = Dash(__name__)
    register_notification_callbacks(app)
    show_state = callback_by_name(app, "show_notification_state")
    assert show_state(None, None) == "n_clicks=0\nn_close=0"
    assert show_state(2, 1) == "n_clicks=2\nn_close=1"


def test_async_nodes_and_upload_feedback_use_current_locale():
    app = Dash(__name__)
    register_tree_select_callbacks(app)
    register_upload_callbacks(app)

    nodes = callback_by_name(app, "append_tree_nodes")({"id": "parent"}, [{"id": "parent"}], "en-us")
    assert {node["title"] for node in nodes[1:]} == {"Expand to load", "Tree node"}
    message = callback_by_name(app, "show_basic_upload_status")({"status": "done", "name": "demo.png"}, "en-us")
    assert message.content == "File demo.png uploaded successfully"


def test_simulated_stream_uses_current_locale():
    async def collect(locale):
        return "".join([token async for token in simulate_openai_stream("Dash", locale)])

    assert "Topic: Dash" in asyncio.run(collect("en-us"))
    assert "主题：Dash" in asyncio.run(collect("zh-cn"))


def test_button_auto_loading_uses_english_labels_in_browser(dash_duo):
    server = create_app({"testing": True, "dev_tools": False})
    dash_duo.start_server(server.state.dash)
    dash_duo.driver.execute_script("localStorage.setItem('preferences', JSON.stringify({theme: 'light', locale: 'en-us'}));")
    dash_duo.driver.get(f"{dash_duo.server_url}/components/button")
    dash_duo.wait_for_element("#feedback-auto-spin-demo", timeout=30)

    def button_text(driver):
        return driver.find_element(By.ID, "feedback-auto-spin-demo").text

    WebDriverWait(dash_duo.driver, 10).until(lambda driver: button_text(driver) == "Button demo")
    dash_duo.driver.find_element(By.ID, "feedback-auto-spin-demo").click()
    WebDriverWait(dash_duo.driver, 5).until(lambda driver: button_text(driver) == "Processing")
    WebDriverWait(dash_duo.driver, 10).until(lambda driver: button_text(driver) == "Button demo")


def test_message_update_uses_english_labels_in_browser(dash_duo):
    server = create_app({"testing": True, "dev_tools": False})
    dash_duo.start_server(server.state.dash)
    dash_duo.driver.execute_script("localStorage.setItem('preferences', JSON.stringify({theme: 'light', locale: 'en-us'}));")
    dash_duo.driver.get(f"{dash_duo.server_url}/components/message")
    dash_duo.wait_for_element("#message-update-open", timeout=30).click()

    def messages(driver):
        return driver.execute_script(
            "return Array.from(document.querySelectorAll('.ant-message'), element => element.textContent || '').join('\\n');"
        )

    WebDriverWait(dash_duo.driver, 5).until(lambda driver: "Processing..." in messages(driver))
    WebDriverWait(dash_duo.driver, 5).until(lambda driver: "Prompt content has been updated" in messages(driver))
