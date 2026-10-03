import json
import subprocess
from pathlib import Path

import pytest
from src.layouts.extensions.sheet.population import POPULATION_ANALYSIS_JS, population_config

ROOT = Path(__file__).resolve().parents[1]


def test_population_sheet_modes_use_content_based_widths():
    for mode in ("drill", "single", "indicator", "multiple"):
        _data, options, *_rest = population_config(mode)
        style = options["style"]
        assert style["layoutWidthType"] == "compact"
        assert "width" not in style.get("dataCell", {})
        if mode == "drill":
            assert style["colCell"]["width"] == {"function": "s2.populationGridColumnWidth"}
            assert style["dataCell"]["valuesCfg"]["widthPercent"] == [40, 20, 20, 20]
        else:
            assert "width" not in style.get("colCell", {})


@pytest.mark.parametrize("drilled", [False, True])
def test_population_grid_width_fits_nested_content_and_changes_with_text(drilled):
    data_cfg, *_rest = population_config("drill", drilled)
    script = (
        "global.window = {};\n"
        + POPULATION_ANALYSIS_JS
        + "\nconst dataCfg = "
        + json.dumps(data_cfg)
        + r""";
const assert = require('node:assert/strict');
const text = { fontSize: 12, fontWeight: 400, fontFamily: 'ExampleFont' };
const bolderText = { ...text, fontWeight: 700 };
const minorText = { ...text, fontSize: 11 };
const cell = { padding: { left: 8, right: 8 }, verticalBorderWidth: 1 };
const spreadsheet = {
    dataCfg,
    theme: {
        dataCell: { text, bolderText, minorText, cell, icon: { size: 12, margin: { left: 4, right: 6 } } },
        colCell: { bolderText, cell }
    },
    options: { style: { dataCell: { valuesCfg: { widthPercent: [40, 20, 20, 20] } } } },
    measureTextWidth(value, font) {
        assert.equal(font.fontFamily, 'ExampleFont');
        const units = [...String(value)].reduce((width, char) => width + (char.charCodeAt(0) > 255 ? 12 : 6), 0);
        return units * font.fontSize / 12 * (font.fontWeight === 700 ? 1.1 : 1);
    }
};
const field = dataCfg.fields.columns[0];
const columns = [...new Set(dataCfg.data.map(record => record[field]))];
const widths = () => columns.map(value => window.dashAntdFunctions.s2.populationGridColumnWidth({
    spreadsheet, value, query: { [field]: value }
}));
const baseline = widths();
baseline.forEach((width, index) => {
    assert.ok(Number.isFinite(width));
    const contentWidth = width - cell.padding.left - cell.padding.right - cell.verticalBorderWidth * 2;
    dataCfg.data.filter(record => record[field] === columns[index]).forEach(record => {
        const value = record.value;
        assert.ok(spreadsheet.measureTextWidth(value.label, bolderText) <= contentWidth);
        value.values.forEach(row => row.forEach((value, index) => {
            const available = contentWidth * [0.4, 0.2, 0.2, 0.2][index] - 12 - 4;
            [text, bolderText, minorText].forEach(font => {
                assert.ok(spreadsheet.measureTextWidth(value, font) < available);
            });
        }));
    });
});
const value = dataCfg.data[0].value;
const originalLabel = value.label;
value.label = originalLabel.repeat(30);
const withLongTitle = widths();
assert.ok(withLongTitle[0] > baseline[0]);
assert.deepEqual(withLongTitle.slice(1), baseline.slice(1));
value.label = originalLabel;
value.values[0][1] = '123456789012345678901234567890';
assert.ok(widths()[0] > baseline[0]);
text.fontSize *= 2;
assert.ok(widths()[1] > baseline[1]);
"""
    )
    subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)  # noqa: S603, S607


def test_sheet_theme_demo_keeps_explicit_default_selection():
    callbacks = (ROOT / "src/callbacks/extensions/sheet.py").read_text(encoding="utf-8")
    layout = (ROOT / "src/layouts/extensions/sheet/layout.py").read_text(encoding="utf-8")

    assert 'id="sheet-theme-control"' in layout
    assert 'value="default"' in layout
    assert 'Output("sheet-theme-control", "value")' not in callbacks
    assert 'Output("sheet-theme-control", "value")' not in layout


def test_sheet_mini_chart_neutral_values_inherit_current_theme_text_color():
    layout = (ROOT / "src/layouts/extensions/sheet/layout.py").read_text(encoding="utf-8")

    assert "dacfuncs.s2.miniChartTextColor" in layout
    assert "return {};" in layout
    assert "return { fill: token.colorText };" not in layout
