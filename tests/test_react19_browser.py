"""Exercise React 19 with the actual Dash renderer and lazy component bundles."""

import os

import pytest
from dash import Dash, Input, Output, dcc, html

import dash_antd_components as dac
from tests.browser_server import start_react19_app

pytestmark = pytest.mark.skipif(os.getenv("DAC_BROWSER_TESTS") != "1", reason="Run pnpm run test:browser")


def test_typography_and_selection_rerenders(dash_duo):
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Text("Example", id="sample", copyable=True),
            html.Div(id="copies"),
            html.Div(
                dac.Select(
                    id="tags",
                    mode="multiple",
                    options=[
                        {"value": "a", "label": "Alpha"},
                        {"value": "b", "label": "Beta"},
                    ],
                    value=["a"],
                ),
                id="tag-container",
            ),
            html.Div(
                dac.TreeSelect(
                    id="tree",
                    multiple=True,
                    treeData=[
                        {"key": "a", "value": "a", "title": "Alpha"},
                        {"key": "b", "value": "b", "title": "Beta"},
                    ],
                    value=["a"],
                ),
                id="tree-container",
            ),
        ]
    )

    @app.callback(Output("copies", "children"), Input("sample", "n_copy"))
    def show_count(count):
        return str(count or 0)

    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    driver.execute_script("Object.defineProperty(navigator,'clipboard',{value:{writeText: async () => {}}})")
    dash_duo.wait_for_element("#sample .ant-typography-copy").click()
    dash_duo.wait_for_text_to_equal("#copies", "1")
    for name, container in [("tags", "#tag-container"), ("tree", "#tree-container")]:
        root = dash_duo.wait_for_element(container)
        WebDriverWait(driver, 5).until(lambda _, node=root: "Alpha" in node.text)
        driver.execute_script("dash_clientside.set_props(arguments[0], {value:['b']})", name)
        WebDriverWait(driver, 5).until(lambda _, node=root: "Beta" in node.text and "Alpha" not in node.text)
    assert not dash_duo.get_logs()


def test_controlled_updates_keep_focus_and_discard_pending_edits(dash_duo):
    from selenium.webdriver.common.keys import Keys
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)
    app.layout = html.Div(
        [
            dcc.Store(id="server"),
            dac.Input(id="draft", value="", debounce=True),
            dac.Switch(id="toggle", checked=False, value=False),
            html.Div(id="observed"),
        ]
    )

    @app.callback(Output("draft", "value"), Input("server", "data"), prevent_initial_call=True)
    def replace(value):
        return value

    @app.callback(Output("observed", "children"), Input("draft", "value"))
    def show(value):
        return value or ""

    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    field = dash_duo.wait_for_element("#draft")
    field.send_keys("pending")
    driver.execute_script("dash_clientside.set_props('server', {data: 'committed'})")
    dash_duo.wait_for_text_to_equal("#observed", "committed")
    assert driver.switch_to.active_element == field
    assert field.get_property("value") == "committed"
    field.send_keys(Keys.TAB)
    toggle = dash_duo.wait_for_element("#toggle")
    wait = WebDriverWait(driver, 5)
    for update, expected in [
        ({"value": True}, "true"),
        ({"className": "updated"}, "true"),
        ({"checked": True, "value": False}, "true"),
        ({"checked": False}, "false"),
    ]:
        driver.execute_script("dash_clientside.set_props('toggle', arguments[0])", update)
        if "className" in update:
            wait.until(lambda _: "updated" in toggle.get_attribute("class").split())
        wait.until(lambda _, state=expected: toggle.get_attribute("aria-checked") == state)
    assert field.get_property("value") == "committed"
    assert dash_duo.find_element("#observed").text == "committed"
    assert not dash_duo.get_logs()


def test_react19_host_callbacks_and_persistence(dash_duo):
    from selenium.webdriver.support.ui import WebDriverWait

    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.Input(id="name", persistence=True, persistence_type="session"),
            html.Div(id="echo"),
            dac.Chart(
                id="bars",
                responsive=True,
                style={"width": 350},
                **{"aria-label": "Population", "data-test": "chart"},
                options={
                    "type": "interval",
                    "data": [{"x": "A", "y": 1}],
                    "encode": {"x": "x", "y": "y"},
                    "animate": False,
                },
            ),
        ]
    )

    @app.callback(Output("echo", "children"), Input("name", "value"))
    def echo(value):
        return value or ""

    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    dash_duo.wait_for_element("#name").send_keys("React")
    dash_duo.wait_for_text_to_equal("#echo", "React")
    driver.refresh()
    dash_duo.wait_for_text_to_equal("#echo", "React")
    canvas = dash_duo.wait_for_element("#bars canvas")
    assert canvas.size["width"] > 0 and canvas.size["height"] > 0
    dash_duo.wait_for_element('#bars[aria-label="Population"][data-test="chart"]')
    driver.execute_script("window.dash_clientside.set_props('bars', {style: {width: 220}})")
    WebDriverWait(driver, 8).until(
        lambda browser: browser.execute_script("return document.querySelector('#bars canvas')?.clientWidth === 220")
    )
    assert not dash_duo.get_logs()


def test_react19_subscription_updates(dash_duo):
    app = Dash(__name__)
    requests = []

    @app.server.post("/stream")
    def stream():
        requests.append(True)
        return "data: abcdef\n\n", {"Content-Type": "text/event-stream"}

    app.layout = html.Div(
        [
            dac.Command(id="commands", shortcut="ctrl+k", items=[{"key": "a", "label": "Alpha"}]),
            dac.EventSource(id="feed", url="/stream", method="POST"),
            html.Div(id="received"),
        ]
    )

    @app.callback(Output("received", "children"), Input("feed", "streamData"))
    def received(data):
        return data or ""

    start_react19_app(dash_duo, app)
    driver = dash_duo.driver
    dash_duo.wait_for_text_to_equal("#received", "abcdef")
    driver.execute_script("window.dash_clientside.set_props('feed', {streamDataMaxLength: 3})")
    dash_duo.wait_for_text_to_equal("#received", "def")
    assert len(requests) == 1

    dash_duo.wait_for_element("#commands input")
    press = "document.dispatchEvent(new KeyboardEvent('keydown', {key:'k', ctrlKey:true, cancelable:true}))"
    driver.execute_script(press)
    dash_duo.wait_for_element('#commands[data-open="true"]')
    driver.execute_script(press)
    assert driver.execute_script("return document.activeElement === document.querySelector('#commands input')")
    assert not dash_duo.get_logs()
