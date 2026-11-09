"""Date/time defaults and Calendar form binding across the Dash boundary."""

import json

import pytest
from dash import Dash, Input, Output, html
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def test_picker_defaults_and_explicit_clears(dash_duo):
    cases = [
        ("date", dac.DatePicker(defaultValue="2026-10-23"), ["2026-10-23"]),
        ("month", dac.DatePicker(picker="month", defaultValue="2026-10"), ["2026-10"]),
        ("datetime", dac.DatePicker(showTime=True, defaultValue="2026-10-23 12:08:23"), ["2026-10-23 12:08:23"]),
        ("date-range", dac.DateRangePicker(defaultValue=["2026-10-23", "2026-10-24"]), ["2026-10-23", "2026-10-24"]),
        ("time", dac.TimePicker(defaultValue="12:08:23"), ["12:08:23"]),
        ("short-time", dac.TimePicker(format="HH:mm", defaultValue="12:08"), ["12:08"]),
        ("time-range", dac.TimeRangePicker(defaultValue=["12:08:23", "18:30:00"]), ["12:08:23", "18:30:00"]),
        ("12-hour", dac.TimePicker(use12Hours=True, defaultValue="1:20:30 pm"), ["01:20:30 下午"]),
        ("empty-date", dac.DatePicker(value=None, defaultValue="2026-10-23"), [""]),
        ("empty-range", dac.DateRangePicker(value=None, defaultValue=["2026-10-23", "2026-10-24"]), ["", ""]),
        ("empty-time", dac.TimePicker(value=None, defaultValue="12:08:23"), [""]),
        ("empty-time-range", dac.TimeRangePicker(value=None, defaultValue=["12:08:23", "18:30:00"]), ["", ""]),
    ]
    for name, component, _values in cases:
        component.id = f"picker-{name}"
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(html.Div([html.Div(component, id=f"case-{name}") for name, component, _values in cases]))
    dash_duo.start_server(app)
    dash_duo.wait_for_element(".ant-picker input", timeout=30)
    wait = WebDriverWait(dash_duo.driver, 15)
    for name, _component, values in cases:
        wait.until(
            lambda _driver, name=name, values=values: (
                [field.get_attribute("value") for field in dash_duo.find_elements(f"#case-{name} input")] == values
            ),
            message=name,
        )
    meridiem = dash_duo.find_element("#case-12-hour input")
    meridiem.click()
    hour = wait.until(
        lambda _driver: next(
            (
                cell
                for cell in dash_duo.find_elements(
                    ".ant-picker-dropdown:not(.ant-picker-dropdown-hidden) "
                    ".ant-picker-time-panel-column:first-child .ant-picker-time-panel-cell-inner"
                )
                if cell.text == "02"
            ),
            None,
        )
    )
    assert isinstance(hour, WebElement)
    hour.click()
    confirm = wait.until(
        lambda _driver: next(
            (
                button
                for button in dash_duo.find_elements(".ant-picker-dropdown:not(.ant-picker-dropdown-hidden) button.ant-picker-ok")
                if button.is_displayed() and button.is_enabled()
            ),
            None,
        )
    )
    assert isinstance(confirm, WebElement)
    confirm.click()
    dash_duo.find_element("#case-date").click()
    wait.until(
        lambda _driver: dash_duo.find_element("#case-12-hour input").get_attribute("value") == "02:20:30 下午",
        message="12-hour value after confirmation",
    )
    for name, value, expected in [
        ("date", "2026-11-25", ["2026-11-25"]),
        ("date-range", ["2026-11-25", "2026-11-26"], ["2026-11-25", "2026-11-26"]),
        ("time", "08:09:10", ["08:09:10"]),
        ("time-range", ["08:09:10", "11:12:13"], ["08:09:10", "11:12:13"]),
    ]:
        dash_duo.driver.execute_script("dash_clientside.set_props(arguments[0], {value: arguments[1]});", f"picker-{name}", value)
        wait.until(
            lambda _driver, name=name, expected=expected: (
                [field.get_attribute("value") for field in dash_duo.find_elements(f"#case-{name} input")] == expected
            )
        )
        dash_duo.driver.execute_script("dash_clientside.set_props(arguments[0], {value: null});", f"picker-{name}")
        wait.until(
            lambda _driver, name=name, expected=expected: (
                [field.get_attribute("value") for field in dash_duo.find_elements(f"#case-{name} input")] == [""] * len(expected)
            )
        )
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("initial", [None, "2026-10-10"])
def test_calendar_selection_updates_form_including_default_today(dash_duo, initial):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.Form(
                    [
                        dac.FormItem(dac.Calendar(fullscreen=False), name="day", rules=[{"type": "string", "required": True}]),
                        dac.Button("Submit", id="calendar-form-submit", htmlType="submit"),
                    ],
                    id="calendar-form",
                    initialValues={"day": initial} if initial else {},
                    style={"maxWidth": 600},
                ),
                html.Pre(id="calendar-form-result"),
            ]
        )
    )
    app.clientside_callback(
        "function(values) { return JSON.stringify(values || {}); }",
        Output("calendar-form-result", "children"),
        Input("calendar-form", "values"),
    )
    dash_duo.start_server(app)
    dash_duo.wait_for_element(".ant-picker-calendar .ant-picker-cell-in-view", timeout=30)
    selector = ".ant-picker-cell-today" if initial is None else f'.ant-picker-cell[title="{initial}"]'
    cell = dash_duo.find_element(selector)
    selected = cell.get_attribute("title")
    cell.find_element("css selector", ".ant-picker-cell-inner").click()
    dash_duo.find_element("#calendar-form-submit").click()
    wait = WebDriverWait(dash_duo.driver, 15)
    wait.until(lambda driver: json.loads(driver.find_element("id", "calendar-form-result").text) == {"day": selected})
    other = next(cell for cell in dash_duo.find_elements(".ant-picker-cell-in-view") if cell.get_attribute("title") != selected)
    expected = other.get_attribute("title")
    other.find_element("css selector", ".ant-picker-cell-inner").click()
    dash_duo.find_element("#calendar-form-submit").click()
    wait.until(lambda driver: json.loads(driver.find_element("id", "calendar-form-result").text) == {"day": expected})
    assert dash_duo.get_logs() == []
