import json

import pytest
from dash import Dash
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.extensions.transition import register_callbacks
from src.layouts.extensions.transition.layout import DEMOS

import dash_antd_components as dac


@pytest.mark.parametrize("width", [390, 1280])
def test_transition_examples_interactions(dash_duo, tmp_path, width):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(dac.Flex([demo.layout() for demo in DEMOS], vertical=True, gap="large"))
    register_callbacks(app)
    dash_duo.start_server(app)
    driver = dash_duo.driver
    driver.set_window_size(width, 1000)
    wait = WebDriverWait(driver, 15)
    dash_duo.wait_for_element("#transition-visible", timeout=30)

    for effect in ("slide", "scale", "fade"):
        driver.execute_script("dash_clientside.set_props('transition-effect', {value: arguments[0]});", effect)
        dash_duo.find_element("#transition-visible").click()
        wait.until(lambda d: d.execute_script("return document.querySelector('#transition-presence').hidden"))
        dash_duo.find_element("#transition-visible").click()
        wait.until(lambda d: d.execute_script("return !document.querySelector('#transition-presence').hidden"))

    field = dash_duo.find_element("#transition-filter-keyword")
    field.send_keys("draft")
    dash_duo.find_element("#transition-filter-toggle").click()
    wait.until(lambda d: d.execute_script("return document.querySelector('#transition-collapse').hidden"))
    dash_duo.find_element("#transition-filter-toggle").click()
    wait.until(lambda d: d.execute_script("return !document.querySelector('#transition-collapse').hidden"))
    assert field.get_attribute("value") == "draft"

    for name in ("kept", "removed"):
        dash_duo.find_element(f"#transition-{name}-input").send_keys("draft")
    dash_duo.find_element("#transition-retain-visible").click()
    wait.until(lambda d: d.execute_script("return !document.querySelector('#transition-removed-input')"))
    dash_duo.find_element("#transition-retain-visible").click()
    dash_duo.wait_for_element("#transition-removed-input")
    assert dash_duo.find_element("#transition-kept-input").get_attribute("value") == "draft"
    assert dash_duo.find_element("#transition-removed-input").get_attribute("value") == ""

    for mode in ("detail", "summary"):
        driver.execute_script("dash_clientside.set_props('transition-content-mode', {value: arguments[0]});", mode)
        wait.until(
            lambda d, expected=mode == "summary": d.execute_script(
                "return document.querySelector('#transition-task-detail').hidden === arguments[0] && "
                "!document.documentElement.hasAttribute('data-dac-view-transition')",
                expected,
            )
        )

    driver.execute_script("dash_clientside.set_props('transition-duration', {value: 0});")
    dash_duo.find_element("#transition-play").click()
    wait.until(lambda d: d.execute_script("return document.querySelector('#transition-configured').hidden"))
    state = json.loads(dash_duo.find_element("#transition-lifecycle").text)
    assert state["status"] == "finished" and state["completed"] >= 1 and state["error"] is None
    assert driver.execute_script("return document.documentElement.scrollWidth <= innerWidth")
    driver.save_screenshot(str(tmp_path / f"transition-examples-{width}.png"))
    assert dash_duo.get_logs() == []
