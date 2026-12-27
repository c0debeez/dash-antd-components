"""Exercise React 19 with the actual Dash renderer and lazy component bundles."""

import os

import pytest
from dash import Dash, Input, Output, html

import dash_antd_components as dac
from tests.browser_server import start_react19_app

pytestmark = pytest.mark.skipif(os.getenv("DAC_BROWSER_TESTS") != "1", reason="Run pnpm run test:browser")


def test_react19_host_callbacks_and_persistence(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.Input(id="name", persistence=True, persistence_type="session"),
            html.Div(id="echo"),
            dac.Chart(
                id="bars",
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
    assert not dash_duo.get_logs()
