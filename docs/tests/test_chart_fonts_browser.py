import socket
from typing import cast

import pytest
from dash import Dash, Input, Output, html
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
from dash_antd_components.Chart import ChartSpecType


@pytest.mark.parametrize("dark", [False, True])
def test_chart_canvas_fonts_follow_scoped_provider_and_preserve_overrides(dash_duo, dark, tmp_path):
    app = Dash(__name__)
    app.index_string = app.index_string.replace(
        "</head>",
        """<style>
        #font-scope { --chart-font: "Courier New", monospace; --next-font: Georgia, serif; }
        </style><script>
        window.chartFontDraws = [];
        const fillText = CanvasRenderingContext2D.prototype.fillText;
        CanvasRenderingContext2D.prototype.fillText = function(text, ...args) {
            const root = this.canvas.closest('[id]');
            if (root) window.chartFontDraws.push({id: root.id, text: String(text), font: this.font});
            return fillText.call(this, text, ...args);
        };
        </script></head>""",
    )
    algorithm = "dark" if dark else "default"
    options = {
        "type": "interval",
        "data": [{"name": "January", "value": 10, "group": "Series A"}],
        "encode": {"x": "name", "y": "value", "color": "group"},
        "title": "Chart title",
        "animate": False,
    }
    app.layout = html.Div(
        [
            html.Button("Change font", id="change-font"),
            dac.ConfigProvider(
                [
                    dac.Button("Provider font", id="provider-text"),
                    dac.Chart(id="chart-font", options=cast(ChartSpecType, options), style={"height": 300}),
                    dac.Chart(
                        id="chart-override",
                        options=cast(ChartSpecType, {**options, "theme": {"legendCategory": {"itemLabelFontFamily": "serif"}}}),
                        style={"height": 300},
                    ),
                ],
                id="font-provider",
                theme={"algorithm": algorithm, "token": {"fontFamily": "var(--chart-font)"}},
            ),
        ],
        id="font-scope",
    )

    @app.callback(Output("font-provider", "theme"), Input("change-font", "n_clicks"), prevent_initial_call=True)
    def change_font(_):
        return {"algorithm": algorithm, "token": {"fontFamily": "var(--next-font)"}}

    dash_duo.server.host = "127.0.0.1"
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app, port=port)
    dash_duo.wait_for_element("#chart-font canvas", timeout=30)

    def assert_fonts(expected):
        for label in ("Series A", "January", "Chart title"):
            WebDriverWait(dash_duo.driver, 15).until(
                lambda driver, label=label: driver.execute_script(
                    """const draws = window.chartFontDraws.filter(x => x.id === 'chart-font' && x.text === arguments[0]);
                    return draws.length > 0 && draws.at(-1).font.includes(arguments[1]) &&
                        !draws.at(-1).font.includes('var(');""",
                    label,
                    expected,
                )
            )
        assert expected in dash_duo.driver.execute_script(
            "return getComputedStyle(document.querySelector('#provider-text')).fontFamily"
        )
        WebDriverWait(dash_duo.driver, 15).until(
            lambda driver: driver.execute_script("""
                const draws = window.chartFontDraws.filter(x => x.id === 'chart-override' && x.text === 'Series A');
                return draws.length > 0 && draws.at(-1).font.endsWith(' serif');
            """)
        )

    assert_fonts("Courier New")
    dash_duo.driver.execute_script("window.chartFontDraws = []")
    dash_duo.find_element("#change-font").click()
    assert_fonts("Georgia")
    dash_duo.driver.save_screenshot(str(tmp_path / f"chart-fonts-{'dark' if dark else 'light'}.png"))
    assert dash_duo.get_logs() == []
