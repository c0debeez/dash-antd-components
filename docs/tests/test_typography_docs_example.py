from dash import Dash, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.general.typography import register_callbacks
from src.layouts.general.typography.layout import EDITABLE_CALLBACK, ELLIPSIS_CALLBACK, copyable, editable, ellipsis

from .component_helpers import component_props


def test_typography_editable_example_matches_antd_scenarios():
    children = component_props(editable())["children"]
    editable_items = {
        child.id["index"]: child
        for child in children
        if isinstance(getattr(child, "id", None), dict) and child.id.get("type") == "typography-editable-item"
    }

    assert editable_items["basic"].editableText == "This is an editable text."
    assert editable_items["suffix"].ellipsis == {"suffix": "with suffix."}
    assert editable_items["custom-icon"].editable["tooltip"] == "click to edit text"
    assert editable_items["trigger"].editable["triggerType"] == ["icon"]
    assert editable_items["custom-enter-icon"].editable["enterIcon"].icon == "check-outlined"
    assert editable_items["no-enter-icon"].editable["enterIcon"] is None
    assert editable_items["hidden-tooltip"].editable == {"tooltip": False}
    assert editable_items["limited"].editable == {
        "maxLength": 50,
        "autoSize": {"maxRows": 5, "minRows": 3},
    }
    assert [editable_items[f"title-{level}"].level for level in range(1, 6)] == [1, 2, 3, 4, 5]
    assert all(editable_items[f"title-{level}"].style == {"margin": 0} for level in range(1, 6))

    assert 'Input({"type": "typography-editable-item", "index": ALL}, "editing")' in EDITABLE_CALLBACK
    assert 'Input({"type": "typography-editable-item", "index": ALL}, "editableText")' in EDITABLE_CALLBACK
    assert '"start" if editing else "end"' in EDITABLE_CALLBACK
    assert '{"editableText": editable_values[component_index]}' in EDITABLE_CALLBACK
    assert "editEvent" not in EDITABLE_CALLBACK
    assert "n_edit" not in EDITABLE_CALLBACK
    assert "editAction" not in EDITABLE_CALLBACK
    for prop in ("n_edit_start", "n_edit_change", "n_edit_cancel", "n_edit_end"):
        assert prop not in EDITABLE_CALLBACK
    assert '"events"' not in EDITABLE_CALLBACK
    assert 'Input({"type": "typography-editable-item", "index": MATCH}, "editableText")' in EDITABLE_CALLBACK


def test_typography_ellipsis_example_uses_state_props_directly():
    assert component_props(ellipsis())["children"][-1].id == "typography-ellipsis-output"
    assert 'Input("typography-ellipsis-basic", "ellipsisVisible")' in ELLIPSIS_CALLBACK
    assert 'Input("typography-ellipsis-expandable", "ellipsisExpanded")' in ELLIPSIS_CALLBACK
    assert "n_ellipsis_change" not in ELLIPSIS_CALLBACK
    assert "n_ellipsis_expand" not in ELLIPSIS_CALLBACK
    assert '"ellipsisVisible": bool(visible)' in ELLIPSIS_CALLBACK
    assert '"ellipsisExpanded": bool(expanded)' in ELLIPSIS_CALLBACK


def test_typography_copyable_example_displays_the_replacement_text():
    replacement = component_props(copyable())["children"][2]

    assert replacement.copyable == {"text": "Hello, Ant Design!"}
    assert component_props(component_props(replacement)["children"][1])["children"] == "Hello, Ant Design!"


def test_typography_editable_example_syncs_text_and_displays_state(dash_duo):
    app = Dash(__name__, suppress_callback_exceptions=True)
    app.layout = html.Div(editable())
    register_callbacks(app)

    dash_duo.start_server(app)
    first_paragraph = dash_duo.wait_for_element(".ant-typography")
    first_paragraph.find_element("css selector", ".ant-typography-edit").click()
    editor = dash_duo.wait_for_element(".ant-typography-edit-content textarea")
    editor.send_keys(Keys.CONTROL, "a")
    editor.send_keys("Edited through the documentation example")
    editor.send_keys(Keys.ENTER)

    dash_duo.wait_for_contains_text(".ant-typography", "Edited through the documentation example")
    dash_duo.wait_for_contains_text(
        "#typography-editable-text-output",
        '"editableText": "Edited through the documentation example"',
    )
    dash_duo.wait_for_contains_text("#typography-editable-output", '"action": "end"')

    trigger_control = dash_duo.find_element("#typography-editable-trigger-control")
    text_trigger = next(
        label for label in trigger_control.find_elements(By.CSS_SELECTOR, ".ant-radio-wrapper") if label.text == "text"
    )
    text_trigger.click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: "ant-radio-wrapper-checked" in text_trigger.get_attribute("class"))

    trigger_text = "Text or icon as trigger - click to start editing."
    trigger_xpath = f"//*[contains(@class, 'ant-typography') and normalize-space()='{trigger_text}']"
    ActionChains(dash_duo.driver).double_click(dash_duo.driver.find_element(By.XPATH, trigger_xpath)).perform()

    dash_duo.wait_for_element(".ant-typography-edit-content textarea")
    dash_duo.wait_for_contains_text("#typography-editable-output", '"action": "start"')
    dash_duo.find_element("#typography-editable-output").click()
    dash_duo.wait_for_contains_text("#typography-editable-output", '"action": "end"')

    basic_xpath = "//*[contains(@class, 'ant-typography') and normalize-space()='Edited through the documentation example']"
    dash_duo.driver.find_element(By.XPATH, basic_xpath).find_element(By.CSS_SELECTOR, ".ant-typography-edit").click()
    dash_duo.wait_for_element(".ant-typography-edit-content textarea")
    dash_duo.wait_for_contains_text("#typography-editable-output", '"action": "start"')
    dash_duo.find_element("#typography-editable-output").click()
    dash_duo.wait_for_contains_text("#typography-editable-output", '"action": "end"')
