"""Form scrolling, error focus and reset match the upstream example."""

from dash import Dash, Input, Output, html
from selenium.webdriver.support.ui import WebDriverWait
from src.layouts.data_entry.form.layout import DEMOS

import dash_antd_components as dac


def test_scroll_to_bio_validation_focus_and_reset(dash_duo):
    demo = next(demo for demo in DEMOS if demo.id == "form-scroll-to-error")
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(html.Div(demo.layout(), id="scroll-container", style={"height": 250, "overflowY": "auto"}))
    exec(demo.python_callback, {"app": app, "Input": Input, "Output": Output})  # noqa: S102 - displayed example callback.
    dash_duo.start_server(app)
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 10)
    dash_duo.wait_for_element("#scroll_to_error_username", timeout=30)
    dash_duo.find_element("#form-scroll-to-bio").click()
    wait.until(lambda browser: browser.execute_script("return document.getElementById('scroll-container').scrollTop > 0"))
    assert driver.execute_script("""
        const field = document.getElementById('scroll_to_error_bio').getBoundingClientRect();
        const container = document.getElementById('scroll-container').getBoundingClientRect();
        return field.top >= container.top - 1 && field.bottom <= container.bottom + 1;
    """)

    dash_duo.find_element("#form-scroll-submit").click()
    wait.until(lambda browser: browser.execute_script("return document.activeElement.id") == "scroll_to_error_username")
    dash_duo.find_element("#scroll_to_error_username").send_keys("Alice")
    dash_duo.find_element("#form-scroll-submit").click()
    wait.until(lambda browser: browser.execute_script("return document.activeElement.id") == "scroll_to_error_bio")
    dash_duo.find_element("#scroll_to_error_bio").send_keys("Biography")
    dash_duo.find_element("#scroll_to_error_motto").send_keys("Keep learning")
    dash_duo.find_element("#form-scroll-reset").click()
    wait.until(
        lambda _: all(
            dash_duo.find_element(f"#scroll_to_error_{name}").get_attribute("value") == ""
            for name in ("username", "motto", "bio")
        )
    )
    assert dash_duo.find_elements(".ant-form-item-explain-error") == []
    dash_duo.find_element("#form-scroll-submit").click()
    wait.until(lambda browser: browser.execute_script("return document.activeElement.id") == "scroll_to_error_username")
    assert dash_duo.get_logs() == []
