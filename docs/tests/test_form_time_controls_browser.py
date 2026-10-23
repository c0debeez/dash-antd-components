"""Picker selections must survive Form-controlled renders and submit as JSON strings."""

import json

from dash import Dash, Input, Output, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.data_entry.form import TIME_CONTROLS_JS
from src.layouts.data_entry.form.additional import time_controls

import dash_antd_components as dac


def test_time_controls_retain_selections_and_submit_formatted_values(dash_duo):
    app = Dash(__name__)
    layout = time_controls()
    app.layout = dac.ConfigProvider(layout)
    app.clientside_callback(TIME_CONTROLS_JS, Output("form-time-result", "code"), Input("form-time-controls-form", "values"))
    dash_duo.start_server(app)
    wait = WebDriverWait(dash_duo.driver, 15)
    fields = [
        ("date-picker", ["2026-10-23"]),
        ("date-time-picker", ["2026-10-23 10:20:30"]),
        ("month-picker", ["2026-10"]),
        ("range-picker", ["2026-10-23", "2026-10-24"]),
        ("range-time-picker", ["2026-10-23 10:20:30", "2026-10-24 11:22:33"]),
        ("time-picker", ["10:20:30"]),
    ]
    expected = {}
    dash_duo.wait_for_element(".ant-picker input", timeout=30)
    for index, (name, values) in enumerate(fields):
        selector = f".ant-form-item:nth-child({index + 1}) input"
        for position, value in enumerate(values):
            field = dash_duo.find_elements(selector)[position]
            field.click()
            field.send_keys(Keys.CONTROL, "a")
            field.send_keys(value)
            field.send_keys(Keys.ENTER)
        buttons = dash_duo.find_elements(".ant-picker-dropdown:not(.ant-picker-dropdown-hidden) .ant-picker-ok button")
        for button in buttons:
            if (
                button.is_displayed()
                and button.is_enabled()
                and dash_duo.driver.execute_script(
                    """
                const rect = arguments[0].getBoundingClientRect();
                return arguments[0].contains(document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2));
            """,
                    button,
                )
            ):
                button.click()
        dash_duo.find_element("#form-time-result").click()
        wait.until(
            lambda _driver, selector=selector, values=values: (
                [node.get_attribute("value") for node in dash_duo.find_elements(selector)] == values
            )
        )
        expected[name] = values if len(values) > 1 else values[0]
    dash_duo.find_element("#form-time-submit").click()
    wait.until(lambda driver: json.loads(driver.find_element("id", "form-time-result").text) == expected)
    # A Form rerender after another field changes must not erase existing picker values.
    assert dash_duo.find_element(".ant-form-item:first-child input").get_attribute("value") == expected["date-picker"]
    assert dash_duo.get_logs() == []


def test_time_range_initial_values_and_clearing_keep_form_state_json_safe(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.Form(
                    [
                        dac.FormItem(dac.TimeRangePicker(), name="shift", rules=[{"required": True, "type": "array"}]),
                        dac.Button("Submit", id="time-range-submit", type="primary", htmlType="submit"),
                    ],
                    id="time-range-form",
                    initialValues={"shift": ["09:10:11", "10:20:30"]},
                ),
                html.Pre(id="time-range-result"),
            ]
        )
    )
    app.clientside_callback(
        "function(values, failed) { return JSON.stringify({values, failed}); }",
        Output("time-range-result", "children"),
        Input("time-range-form", "values"),
        Input("time-range-form", "n_finish_failed"),
    )
    dash_duo.start_server(app)
    dash_duo.wait_for_element(".ant-picker input", timeout=30)
    wait = WebDriverWait(dash_duo.driver, 15)
    wait.until(
        lambda _driver: (
            [field.get_attribute("value") for field in dash_duo.find_elements(".ant-picker input")] == ["09:10:11", "10:20:30"]
        )
    )
    dash_duo.find_element("#time-range-submit").click()
    wait.until(
        lambda driver: (
            json.loads(driver.find_element("id", "time-range-result").text).get("values") == {"shift": ["09:10:11", "10:20:30"]}
        )
    )
    ActionChains(dash_duo.driver).move_to_element(dash_duo.find_element(".ant-picker")).perform()
    dash_duo.find_element(".ant-picker-clear").click()
    dash_duo.find_element("#time-range-submit").click()
    wait.until(lambda driver: json.loads(driver.find_element("id", "time-range-result").text).get("failed") == 1)
    assert json.loads(dash_duo.find_element("#time-range-result").text)["values"] == {"shift": None}
    assert [field.get_attribute("value") for field in dash_duo.find_elements(".ant-picker input")] == ["", ""]
    assert dash_duo.get_logs() == []
