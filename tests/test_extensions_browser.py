import os
import socket

import pytest
from dash import Dash

import dash_antd_components as dac


@pytest.mark.parametrize(
    ("component", "props", "selector"),
    [
        ("X6", {"data": {"nodes": [{"id": "a", "label": "Alpha", "width": 100, "height": 40}]}}, '[aria-label="Zoom in"]'),
        ("G6", {"data": {"nodes": [{"id": "a"}]}}, "canvas"),
    ],
)
def test_extensions_work_without_config_provider(dash_duo, component, props, selector):
    app = Dash(__name__)
    app.layout = getattr(dac, component)(id="standalone", **props)
    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element(selector, timeout=40)
    assert dash_duo.driver.execute_script("return React.version") == os.environ["REACT_VERSION"]
    assert dash_duo.get_logs() == []
