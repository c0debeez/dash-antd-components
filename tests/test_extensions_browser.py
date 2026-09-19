import os
import socket

import pytest
from dash import Dash, Input, Output
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


@pytest.mark.parametrize(
    ("component", "props", "selector"),
    [],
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


def test_sheet_updates_canvas_when_config_provider_theme_changes(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.Button("Toggle theme", id="sheet-theme-toggle"),
            dac.Sheet(
                id="sheet-theme-sheet",
                dataCfg={
                    "fields": {"rows": ["region"], "columns": ["year"], "values": ["sales"]},
                    "data": [
                        {"region": "East", "year": "2025", "sales": 120},
                        {"region": "West", "year": "2025", "sales": 96},
                    ],
                },
                style={"height": 320},
            ),
        ],
        id="sheet-theme-provider",
        theme={"algorithm": "default"},
    )

    @app.callback(Output("sheet-theme-provider", "theme"), Input("sheet-theme-toggle", "nClicks"))
    def toggle_theme(n_clicks):
        return {"algorithm": "dark" if n_clicks else "default"}

    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element("#sheet-theme-sheet canvas", timeout=40)

    def canvas_snapshot(driver):
        return driver.execute_script(
            """
            return Array.from(document.querySelectorAll('#sheet-theme-sheet canvas'))
                .map((canvas) => canvas.toDataURL())
                .join('|');
            """
        )

    light_snapshot = WebDriverWait(dash_duo.driver, 20).until(canvas_snapshot)
    dash_duo.find_element("#sheet-theme-toggle").click()
    WebDriverWait(dash_duo.driver, 20).until(lambda driver: canvas_snapshot(driver) != light_snapshot)
    assert dash_duo.get_logs() == []
