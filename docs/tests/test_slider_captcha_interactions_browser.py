import json

import pytest
from dash import Dash, Input, Output, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


@pytest.mark.parametrize("direction", ["ltr", "rtl"])
def test_slider_captcha_sizes_constraints_and_single_completion(dash_duo, direction):
    app = Dash(__name__)
    calls = []
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.SliderCaptcha(id="captcha", value=False, text="A long instruction " * 20),
                dac.SliderCaptcha(id="medium", size="medium"),
                dac.SliderCaptcha(id="large", size="large"),
                dac.SliderCaptcha(id="narrow", style={"width": 20}),
                html.Pre(id="events"),
            ],
            style={"width": 320, "padding": 20},
        ),
        componentSize="small",
        direction=direction,
    )

    @app.callback(Output("events", "children"), Input("captcha", "value"), Input("captcha", "n_success"))
    def events(value, count):
        calls.append((value, count))
        return json.dumps([value, count or 0])

    dash_duo.start_server(app)
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 15)
    handle = dash_duo.wait_for_element("#captcha button", timeout=30)
    dash_duo.wait_for_text_to_equal("#events", "[false, 0]")
    assert driver.execute_script("""
        return ['captcha', 'medium', 'large'].map(id => document.getElementById(id).offsetHeight);
    """) == [24, 32, 40]
    assert driver.execute_script("""
        const root = document.getElementById('captcha');
        return root.scrollWidth === root.clientWidth;
    """)
    wait.until(lambda browser: browser.find_element("css selector", "#narrow button").get_property("disabled"))
    driver.execute_script("dash_clientside.set_props('narrow', {style: {width: 200}})")
    wait.until(lambda browser: not browser.find_element("css selector", "#narrow button").get_property("disabled"))

    # Constraint updates do not republish an unchanged value.
    driver.execute_script("dash_clientside.set_props('captcha', {disabled: true})")
    wait.until(lambda browser: browser.find_element("css selector", "#captcha button").get_property("disabled"))
    driver.execute_script("dash_clientside.set_props('captcha', {disabled: false})")
    wait.until(lambda browser: not browser.find_element("css selector", "#captcha button").get_property("disabled"))
    assert calls == [(False, None)]

    handle.send_keys(Keys.ARROW_UP)
    wait.until(lambda browser: browser.find_element("css selector", "#captcha button").get_attribute("aria-valuenow") == "10")
    assert driver.execute_script("""
        const root = document.getElementById('captcha');
        return getComputedStyle(root, '::after').boxShadow !== 'none' &&
            getComputedStyle(root.querySelector('button')).outlineStyle === 'none';
    """)
    handle.send_keys(Keys.ESCAPE)
    wait.until(lambda browser: browser.find_element("css selector", "#captcha button").get_attribute("aria-valuenow") == "0")
    offset = -60 if direction == "rtl" else 60
    ActionChains(driver).click_and_hold(handle).move_by_offset(offset, 0).perform()
    driver.execute_script("dash_clientside.set_props('captcha', {disabled: true})")
    ActionChains(driver).release().perform()
    wait.until(lambda browser: browser.find_element("css selector", "#captcha button").get_attribute("aria-valuenow") == "0")
    driver.execute_script("dash_clientside.set_props('captcha', {disabled: false})")
    wait.until(lambda browser: not browser.find_element("css selector", "#captcha button").get_property("disabled"))
    handle.send_keys(Keys.END)
    dash_duo.wait_for_text_to_equal("#events", "[true, 1]")
    handle.send_keys(Keys.END)
    assert driver.execute_script("return getComputedStyle(document.querySelector('#captcha button')).cursor") == "default"
    assert calls == [(False, None), (True, 1)]
    driver.execute_script("dash_clientside.set_props('captcha', {value: false})")
    dash_duo.wait_for_text_to_equal("#events", "[false, 1]")
    handle.send_keys(Keys.END)
    dash_duo.wait_for_text_to_equal("#events", "[true, 2]")
    assert calls == [(False, None), (True, 1), (False, 1), (True, 2)]
    assert dash_duo.get_logs() == []


def test_slider_captcha_touch_and_resize_cancel(dash_duo):
    app = Dash(__name__)
    app.layout = dac.SliderCaptcha(id="captcha", style={"width": 320})
    dash_duo.start_server(app)
    driver = dash_duo.driver
    dash_duo.wait_for_element("#captcha button", timeout=30)
    wait = WebDriverWait(driver, 15)

    def touch(kind, x=None, y=None):
        driver.execute_cdp_cmd(
            "Input.dispatchTouchEvent",
            {
                "type": kind,
                "touchPoints": [] if x is None else [{"x": x, "y": y}],
            },
        )

    def geometry():
        return driver.execute_script("""
            const root = document.getElementById('captcha');
            const box = root.querySelector('button').getBoundingClientRect();
            return [box.x + box.width / 2, box.y + box.height / 2, root.clientWidth - box.width];
        """)

    x, y, distance = geometry()
    touch("touchStart", x, y)
    touch("touchMove", x + distance / 2, y)
    driver.execute_script("dash_clientside.set_props('captcha', {style: {width: 260}})")
    wait.until(lambda browser: browser.find_element("css selector", "#captcha button").get_attribute("aria-valuenow") == "0")
    touch("touchEnd")
    x, y, distance = geometry()
    touch("touchStart", x, y)
    touch("touchMove", x + distance + 5, y)
    touch("touchEnd")
    wait.until(lambda browser: browser.find_element("css selector", "#captcha button").get_attribute("aria-valuenow") == "100")
    assert dash_duo.get_logs() == []


def test_login_controls_load_one_shared_async_group(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Form(
        [
            dac.FormItem(dac.Input(id="username"), name="username"),
            dac.FormItem(dac.PasswordInput(id="password"), name="password"),
            dac.FormItem(dac.Checkbox(id="remember"), name="remember", valuePropName="checked"),
            dac.FormItem(dac.SliderCaptcha(id="captcha"), name="captcha"),
        ],
        initialValues={"captcha": False},
    )
    dash_duo.start_server(app)
    dash_duo.wait_for_element("#captcha button", timeout=30)
    dash_duo.wait_for_element("#username")
    dash_duo.wait_for_element("#password")
    dash_duo.wait_for_element("#remember")
    requests = dash_duo.driver.execute_script("""
        return performance.getEntriesByType('resource').map(item => new URL(item.name).pathname);
    """)
    assert sum(path.endswith("/async-form-controls.js") for path in requests) == 1
    assert not any(path.endswith(("/async-data-entry.js", "/async-form-upload.js")) for path in requests)
    assert dash_duo.get_logs() == []
