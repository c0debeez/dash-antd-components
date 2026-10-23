"""The timestamp demo must keep DatePicker display and submitted values in sync."""

import json
from pathlib import Path

import pytest
from dash import Dash, Input, Output
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from src.layouts.data_entry.form.layout import DEMOS

import dash_antd_components as dac


@pytest.mark.parametrize("timezone", ["UTC", "Asia/Shanghai", "America/New_York"])
def test_timestamp_demo_initial_selection_clear_and_reselection(dash_duo, timezone):
    demo = next(demo for demo in DEMOS if demo.id == "form-value-props-normalize")
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "src" / "assets"))
    app.layout = dac.ConfigProvider(demo.layout())
    exec(demo.python_callback, {"app": app, "Input": Input, "Output": Output})  # noqa: S102 - displayed demo callback.
    driver = dash_duo.driver
    driver.execute_cdp_cmd("Emulation.setTimezoneOverride", {"timezoneId": timezone})
    dash_duo.start_server(app)
    field = dash_duo.wait_for_element(".ant-picker input", timeout=30)
    wait = WebDriverWait(driver, 15)
    expected_initial = "2023-12-31" if timezone == "America/New_York" else "2024-01-01"
    wait.until(lambda _: field.get_attribute("value") == expected_initial)

    def submit():
        dash_duo.find_element("#form-normalize-submit").click()

    def result():
        return json.loads(dash_duo.find_element("#form-normalize-result").text)

    submit()
    wait.until(lambda _: result() == {"date": 1704067200000})
    for index, date in enumerate(("2026-10-23", "2024-01-01")):
        field.click()
        field.send_keys(Keys.CONTROL, "a")
        field.send_keys(date, Keys.ENTER, Keys.TAB)
        wait.until(lambda _, date=date: field.get_attribute("value") == date)
        expected = driver.execute_script("return String(new Date(arguments[0] + 'T00:00:00').getTime())", date)
        submit()
        wait.until(lambda _, expected=expected: result() == {"date": expected})
        assert field.get_attribute("value") == date
        if index == 0:
            ActionChains(driver).move_to_element(dash_duo.find_element(".ant-picker")).perform()
            dash_duo.find_element(".ant-picker-clear").click()
            submit()
            wait.until(lambda _: result() == {"date": None})
            dash_duo.wait_for_element(".ant-form-item-explain-error")
            assert field.get_attribute("value") == ""
    assert dash_duo.get_logs() == []
