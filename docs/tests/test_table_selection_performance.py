import json
from pathlib import Path

import pytest
from dash import Input, Output, dcc, html
from dash.development.base_component import Component
from src.callbacks.data_display.table import register_callbacks
from src.layouts.data_display.table import layout as table
from src.utils.i18n import localize_component

import dash_antd_components as dac

from .test_form_validation_browser import run_form_probe
from .test_table_official_demos import PROBE_HEADER

SELECTION_PERFORMANCE_PROBE = (
    PROBE_HEADER
    + r"""
let actionRenders = 0;
const renderActions = window.dashAntdFunctions.table.dynamicActions;
window.dashAntdFunctions.table.dynamicActions = (...args) => {
    actionRenders++;
    return renderActions(...args);
};
async function probe() {
    const checks = [];
    try {
        await until(() => document.querySelector("#table-dynamic tbody input[type=checkbox]"),
            "Selection checkboxes missing");
        await delay();
        const settled = () => !document.querySelector("#table-dynamic [data-dash-is-loading=true]");
        await until(settled, "Initial table callback did not settle");
        await new Promise(resolve => setTimeout(resolve, 500));
        const initialActionRenders = actionRenders;
        const samples = [];
        for (let index = 0; index < 6; index++) {
            const checkbox = document.querySelector("#table-dynamic tbody input[type=checkbox]");
            const checked = checkbox.checked;
            const start = performance.now();
            checkbox.click();
            await until(() => document.querySelector("#table-dynamic tbody input[type=checkbox]").checked !== checked,
                "Checkbox selection did not update");
            await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
            samples.push(performance.now() - start);
        }
        checks.push({ selectionLatencyMs: samples });
        const header = document.querySelector("#table-dynamic thead input[type=checkbox]");
        header.click();
        await until(() => Array.from(document.querySelectorAll("#table-dynamic tbody input[type=checkbox]"))
            .every(checkbox => checkbox.checked), "Select all did not update");
        await until(() => {
            const rows = JSON.parse(document.querySelector("#selection-payload").textContent || "[]");
            return rows.length === 10;
        }, "Selected rows did not reach the Dash callback");
        const payload = document.querySelector("#selection-payload").textContent;
        if (payload.includes("_owner") || payload.includes("_store") || payload.includes("$$typeof"))
            throw new Error("Selection payload contains React internals");
        if (payload.length > 12000)
            throw new Error(`Selection payload is too large: ${payload.length}`);
        if (actionRenders !== initialActionRenders)
            throw new Error(`Selection rerendered unchanged actions: ${actionRenders - initialActionRenders}`);
    } catch (error) {
        errors.push(error.stack || String(error));
    }
    reportTableProbe(checks);
}
setTimeout(probe, 100);
"""
)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
@pytest.mark.parametrize("many_tables", [False, True], ids=["standalone", "many-tables"])
def test_dynamic_table_selection_latency(locale, many_tables, tmp_path):
    def register(app):
        register_callbacks(app)

        @app.callback(Output("selection-payload", "children"), Input("table-dynamic", "selectedRows"))
        def show_selection(rows):
            return json.dumps(rows or [], ensure_ascii=False)

    examples: list[Component] = [table.dynamic_settings()]
    if many_tables:
        examples.extend(dac.Table(columns=table.BASIC_COLUMNS, dataSource=table.generated_rows(100)) for _ in range(30))
        examples.append(table.virtual_list())
    report = run_form_probe(
        locale,
        [dcc.Store(id="preferences", data={"locale": locale}), *examples, html.Pre(id="selection-payload")],
        SELECTION_PERFORMANCE_PROBE,
        {},
        tmp_path,
        register=register,
        javascript=localize_component(table.TABLE_JS, locale),
        assets_folder=Path(__file__).parents[1] / "src/assets",
    )
    assert report["errors"] == [], report
    samples = report["checks"][0]["selectionLatencyMs"]
    print(f"{locale}: selection latency (ms): {samples}")
    assert max(samples) < 250, report
