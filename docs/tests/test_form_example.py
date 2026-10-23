import json

from dash import Dash, Input, Output, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.data_entry.form import register_callbacks
from src.layouts.data_entry.form.layout import basic

from .component_helpers import component_props


def test_form_basic_remember_toggles_and_submits_current_value(dash_duo):
    example = basic()
    checkbox = component_props(component_props(component_props(example)["children"][0])["children"][2])["children"]
    checkbox.id = "form-basic-remember"
    app = Dash(__name__, suppress_callback_exceptions=True)
    app.layout = html.Div([example, html.Pre(id="remember-output")])
    register_callbacks(app)

    @app.callback(Output("remember-output", "children"), Input("form-basic-remember", "checked"))
    def show_checked(checked):
        return json.dumps(checked)

    dash_duo.start_server(app)
    selector = '#form-basic input[type="checkbox"]'
    checkbox_input = dash_duo.wait_for_element(selector, timeout=30)
    assert checkbox_input.is_selected()
    dash_duo.find_element('#form-basic input[type="text"]').send_keys("tester")
    dash_duo.find_element('#form-basic input[type="password"]').send_keys("password")
    dash_duo.find_element(".ant-collapse-header").click()

    for expected in (False, True, False):
        dash_duo.find_element("#form-basic .ant-checkbox-wrapper").click()
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver, expected=expected: driver.find_element(By.CSS_SELECTOR, selector).is_selected() == expected
        )
        dash_duo.wait_for_text_to_equal("#remember-output", json.dumps(expected))
        dash_duo.find_element('#form-basic button[type="submit"]').click()
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver, expected=expected: (
                (json.loads(driver.find_element(By.ID, "form-basic-output").text).get("values") or {}).get("remember") is expected
            )
        )

    assert dash_duo.get_logs() == []
