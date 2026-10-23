import html
import json
import re
import shutil
import subprocess
from pathlib import Path
from threading import Thread
from time import sleep

import pytest
from dash import Dash, Input, Output
from flask import send_file
from selenium.webdriver.support.ui import WebDriverWait
from src.layouts.extensions.sheet.layout import population_analysis
from src.layouts.extensions.sheet.population import POPULATION_ANALYSIS_JS, population_config
from werkzeug.serving import make_server

import dash_antd_components as dac

from .component_helpers import component_props


def population_test_app(mode="drill", probe=""):
    app = Dash(__name__)
    example = population_analysis()
    component_props(example)["children"][0].value = mode
    data, options, sheet_type, *_rest = population_config(mode)
    component_props(example)["children"][2].dataCfg = data
    component_props(example)["children"][2].options = {**options, "layoutCoordinate": {"function": "s2.capturePopulationSheet"}}
    component_props(example)["children"][2].sheetType = sheet_type
    app.layout = dac.ConfigProvider(example, theme={"algorithm": "dark", "token": {"fontFamily": "var(--font-sans)"}})
    app.index_string = app.index_string.replace(
        "{%scripts%}",
        """{%scripts%}<style>
@font-face { font-family: AlibabaSans; src: url('/_test-font.woff2'); font-display: swap; }
:root { --font-sans: AlibabaSans, Arial, sans-serif; }
</style><script>"""
        + POPULATION_ANALYSIS_JS
        + """
window.dashAntdFunctions.s2.capturePopulationSheet = function (spreadsheet) {
    window.populationSheetUnderTest = spreadsheet;
};
"""
        + probe
        + "</script>",
    )

    @app.server.route("/_test-font.woff2")
    def serve_test_font():
        sleep(0.2)
        return send_file(Path(__file__).resolve().parents[1] / "src/assets/fonts/alibaba-sans.woff2")

    return app


def test_population_sheet_widths_follow_content_in_all_modes(dash_duo):
    app = population_test_app()

    @app.callback(
        Output("sheet-population-sheet", "dataCfg"),
        Output("sheet-population-sheet", "options"),
        Output("sheet-population-sheet", "sheetType"),
        Input("sheet-population-mode", "value"),
    )
    def change_mode(mode):
        data, options, sheet_type, *_rest = population_config(mode)
        return data, {**options, "layoutCoordinate": {"function": "s2.capturePopulationSheet"}}, sheet_type

    dash_duo.start_server(app)
    for mode, value_field in (
        ("drill", "value"),
        ("single", "count"),
        ("indicator", "price"),
        ("multiple", "people-group-a"),
    ):
        dash_duo.wait_for_element(f'#sheet-population-mode input[value="{mode}"]', timeout=30).click()
        WebDriverWait(dash_duo.driver, 30).until(
            lambda driver, value_field=value_field: driver.execute_script(
                """
const sheet = window.populationSheetUnderTest;
return !!sheet && sheet.dataCfg.fields.values[0] === arguments[0]
    && sheet.options.style.layoutWidthType === 'compact'
    && sheet.facet.getColLeafNodes().length > 0
    && sheet.facet.getColLeafNodes().every(node => node.width > 0);
""",
                value_field,
            ),
        )
        assert dash_duo.driver.execute_script(
            """
const cells = window.populationSheetUnderTest.facet.getCells();
return cells.every(cell => cell.children.filter(shape => shape.nodeName === 'text').every(shape =>
    shape.parsedStyle.metrics.lines.join('') === String(shape.getAttribute('text'))
));
"""
        )
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("mode", ["drill", "single", "indicator", "multiple"])
def test_population_rendered_text_fits_with_css_variable_fonts(mode, tmp_path):
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    if not chrome:
        pytest.skip("A Chromium browser is required for rendered Sheet measurements")
    probe = r"""
const sizingErrors = [];
const originalError = console.error;
console.error = (...args) => {
    sizingErrors.push(args.map(String).join(' '));
    originalError(...args);
};
window.addEventListener('error', event => sizingErrors.push(event.message));
function collectSheetSizing() {
    const sheet = window.populationSheetUnderTest;
    if (!sheet || !sheet.facet.getDataCells().length || document.fonts.status !== 'loaded') {
        setTimeout(collectSheetSizing, 50);
        return;
    }
    const cells = sheet.facet.getCells();
    const shapes = cells.flatMap(cell => cell.children.filter(shape => shape.nodeName === 'text'));
    if (!shapes.length || shapes.some(shape => !shape.parsedStyle.metrics)) {
        setTimeout(collectSheetSizing, 50);
        return;
    }
    const clipped = shapes.map(shape => ({
        expected: String(shape.getAttribute('text')),
        actual: shape.parsedStyle.metrics.lines.join(''),
        fontFamily: shape.parsedStyle.fontFamily,
        width: shape.parsedStyle.wordWrapWidth
    })).filter(shape => shape.expected !== shape.actual);
    const result = document.createElement('pre');
    result.id = 'sheet-sizing-result';
    result.textContent = JSON.stringify({
        count: shapes.length,
        dataCells: sheet.facet.getDataCells().length,
        clipped,
        errors: sizingErrors,
        fontFamily: sheet.theme.dataCell.text.fontFamily
    });
    document.body.appendChild(result);
}
setTimeout(collectSheetSizing, 50);
"""
    app = population_test_app(mode, probe)
    with make_server("127.0.0.1", 0, app.server, threaded=True) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = subprocess.run(  # noqa: S603 - trusted installed browser and local test server.
                [
                    chrome,
                    "--headless",
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                    "--force-device-scale-factor=1.5",
                    "--window-size=3200,1600",
                    "--virtual-time-budget=15000",
                    f"--user-data-dir={tmp_path / 'chrome-profile'}",
                    "--dump-dom",
                    f"http://127.0.0.1:{server.server_port}",
                ],
                capture_output=True,
                text=True,
                timeout=60,
                check=True,
            )
        finally:
            server.shutdown()
            thread.join(timeout=5)
    match = re.search(r'<pre id="sheet-sizing-result">(.*?)</pre>', result.stdout, re.DOTALL)
    assert match, result.stdout[-5000:] + result.stderr[-1000:]
    measurements = json.loads(html.unescape(match.group(1)))
    data_cfg, *_rest = population_config(mode)
    assert measurements["dataCells"] == len(data_cfg["data"]) * len(data_cfg["fields"]["values"])
    assert measurements["count"] >= measurements["dataCells"]
    assert "AlibabaSans" in measurements["fontFamily"]
    assert "var(" not in measurements["fontFamily"]
    assert measurements["clipped"] == []
    assert measurements["errors"] == []
