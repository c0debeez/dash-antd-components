import ast
import json
from pathlib import Path

import pytest
from dash import Dash, dcc, html
from dash.development.base_component import Component
from plotly.utils import PlotlyJSONEncoder
from src.callbacks.data_display.table import register_callbacks
from src.layouts.data_display.table import layout as table
from src.utils.i18n import localize_component

import dash_antd_components as dac

from .component_helpers import component_props
from .test_form_validation_browser import run_form_probe


def components(value):
    if isinstance(value, Component):
        yield value
        yield from components(value.to_plotly_json()["props"])
    elif isinstance(value, dict):
        for child in value.values():
            yield from components(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            yield from components(child)


def tables(layout):
    return [component for component in components(layout) if isinstance(component, dac.Table)]


@pytest.mark.parametrize("demo", table.DEMOS, ids=lambda demo: demo.id)
@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_every_table_preview_is_self_contained_and_matches_runtime(demo, locale):
    source = demo.python_source_for(locale)
    assert "from src." not in source
    assert "from ..." not in source
    assert "preferences" not in source
    app = Dash(__name__, suppress_callback_exceptions=True)
    namespace = {"app": app, "dac": dac, "html": html, "dcc": dcc}
    exec(compile(ast.parse(source), demo.id, "exec"), namespace)  # noqa: S102 - repository-owned demos.
    runtime = demo.layout_for(locale)
    preview = namespace.get("layout")
    if preview is not None:
        assert json.dumps(tables(preview), cls=PlotlyJSONEncoder, sort_keys=True) == json.dumps(
            tables(runtime), cls=PlotlyJSONEncoder, sort_keys=True
        )
    for node in tables(runtime):
        rows = node.to_plotly_json()["props"].get("dataSource", [])
        row_key = node.to_plotly_json()["props"].get("rowKey", "key")
        if isinstance(row_key, str):
            assert len({row[row_key] for row in rows}) == len(rows)


def test_official_demo_coverage_and_order():
    assert len([demo for demo in table.DEMOS if demo.source == "antd"]) == 42
    markdown = (Path(__file__).parents[1] / "src/resources/markdown/data-display/table.md").read_text()
    markers = [
        line.removeprefix("<!-- demo:").removesuffix(" -->") for line in markdown.splitlines() if line.startswith("<!-- demo:")
    ]
    assert markers == [demo.id for demo in table.DEMOS]
    assert table.DEMOS[1].title == "JSX 风格的 API"
    grouped = table.column_definitions()
    assert [column["dataIndex"] for column in component_props(grouped)["columns"][0]["children"]] == ["surname", "givenName"]
    assert all(row["surname"] == "胡" for row in component_props(grouped)["dataSource"])


def test_selection_disabled_rows_and_all_official_presets():
    selection = tables(table.row_selection())[0]
    assert component_props(selection)["dataSource"][-1]["disabled"] is True
    assert component_props(selection)["dataSource"][-1]["age"] == 99
    assert component_props(selection)["rowSelection"]["getCheckboxProps"] == {"function": "table.checkboxProps"}
    custom = table.custom_selection()
    assert len(component_props(custom)["dataSource"]) == 46
    assert [item["preset"] for item in component_props(custom)["rowSelection"]["selections"]] == [
        "all",
        "invert",
        "none",
        "odd",
        "even",
    ]
    assert len(component_props(tables(table.selection_actions())[0])["dataSource"]) == 46
    reload_button = next(component for component in components(table.selection_actions()) if isinstance(component, dac.Button))
    assert component_props(reload_button)["disabled"] is True


def test_filters_scores_and_server_page_shapes():
    columns = table.filter_columns()
    assert columns[0]["filters"][-1]["children"]
    assert columns[0]["sortDirections"] == ["descend"]
    assert columns[1]["defaultSortOrder"] == "descend"
    for layout in (table.tree_filter(), table.filter_search()):
        assert component_props(layout)["columns"][0]["filterMode"] == "tree"
        assert component_props(layout)["columns"][0]["filterSearch"] is True
        assert component_props(layout)["columns"][2]["filterSearch"] is True
    score = table.multiple_sorter()
    assert [column.get("sorter", {}).get("multiple") for column in component_props(score)["columns"][1:]] == [3, 2, 1]
    sorted_rows = table.sorted_score_rows(
        [{"columnKey": "math", "order": "descend"}, {"columnKey": "chinese", "order": "descend"}]
    )
    assert [(row["chinese"], row["math"]) for row in sorted_rows] == [(98, 90), (98, 66), (98, 60), (88, 99)]
    rows, page = table.remote_page({"current": 2, "pageSize": 7}, {"gender": ["female"]}, {"order": "descend"})
    assert len(rows) == 7
    assert page == {"current": 2, "pageSize": 7, "total": 50}
    assert all(row["gender"] == "female" and "email" in row for row in rows)
    last, page = table.remote_page({"current": 100, "pageSize": 7}, {"gender": ["male"]})
    assert len(last) == 1
    assert page["current"] == 8
    assert all(column["filteredValue"] is None for column in table.controlled_columns() if "filteredValue" in column)
    assert (
        len(
            [
                column
                for column in table.controlled_columns({"name": ["王"]}, {"columnKey": "age", "order": "descend"})
                if column["sortOrder"]
            ]
        )
        == 1
    )


def test_merge_fixed_grouped_and_summary_contracts():
    merged = table.merged_cells()
    assert len(component_props(merged)["columns"]) == 6
    assert component_props(merged)["columns"][3]["colSpan"] == 2 and component_props(merged)["columns"][4]["colSpan"] == 0
    assert component_props(merged)["dataSource"][1]["cellProps"]["name"] == {"colSpan": 5}
    assert component_props(merged)["dataSource"][3]["cellProps"]["tel"] == {"rowSpan": 2}
    assert component_props(merged)["dataSource"][4]["cellProps"]["tel"] == {"rowSpan": 0}
    fixed = table.fixed_header()
    assert len(component_props(fixed)["dataSource"]) == 100 and component_props(fixed)["pagination"]["pageSize"] == 50
    assert len(component_props(table.fixed_columns())["columns"]) == 23
    assert len(component_props(table.stacked_fixed_columns())["columns"]) == 25
    assert len(component_props(table.fixed_header_columns())["dataSource"]) == 100
    assert len(table.HIDDEN_COLUMNS) == 8
    group = table.grouping_columns()
    assert len(component_props(group)["dataSource"]) == 100
    assert component_props(group)["columns"][1]["children"][1]["children"][1]["children"][1]["dataIndex"] == "number"
    borrowed, fixed_summary = tables(table.summary())
    assert len(component_props(borrowed)["summary"].children) == 2
    assert component_props(borrowed)["summary"].children[0].children[1].children.children == "195"
    assert component_props(borrowed)["summary"].children[0].children[2].children.children == "88"
    assert component_props(borrowed)["summary"].children[1].children[1].children.children == "107"
    assert component_props(fixed_summary)["summary"].fixed == "bottom"


def test_edit_nested_virtual_dynamic_and_style_contracts():
    assert "dataSource[]{}" in dac.Table._children_props
    assert "locale{}" in dac.Table._children_props
    cells = tables(table.editable_cells())[0]
    assert len(component_props(cells)["dataSource"]) == 2
    cell_props = cells.to_plotly_json()["props"]
    assert cell_props["style"] == {"width": "100%"}
    assert cell_props["tableLayout"] == "fixed"
    assert [column["width"] for column in cell_props["columns"]] == ["30%", "15%", "35%", "20%"]
    assert component_props(cells)["columns"][0]["editable"] == {"saveOnBlur": True, "requiredMessage": "请输入姓名。"}
    assert isinstance(component_props(cells)["dataSource"][0]["operation"], dac.Popconfirm)
    assert len(component_props(tables(table.editable_rows())[0])["dataSource"]) == 100
    parents = [node for node in tables(table.nested_table()) if getattr(node, "expandedRowKeys", None)]
    assert [component_props(parent)["size"] for parent in parents] == ["large", "medium", "small"]
    assert all(component_props(parent)["expandedRowKeys"] == ["0"] for parent in parents)
    virtual_layout = table.virtual_list()
    virtual = tables(virtual_layout)[0]
    # Only a small seed is serialized; the clientside callback expands it to 10,000 rows.
    assert len(component_props(virtual)["dataSource"]) == 4
    count = next(node for node in components(virtual_layout) if getattr(node, "id", None) == "table-virtual-count")
    assert component_props(count)["value"] == 10000
    assert component_props(virtual)["rowKey"] == "id"
    assert component_props(virtual)["scroll"] == {"x": 2000, "y": 400}
    assert component_props(virtual)["dataSource"][0]["cellProps"]["group"]["rowSpan"] == 4
    assert component_props(virtual)["dataSource"][1]["cellProps"]["group"]["rowSpan"] == 0
    assert all("onCell" not in column for column in table.virtual_columns(expanded=True))
    controls = list(components(table.dynamic_settings()))
    assert len([control for control in controls if isinstance(control, dac.Switch)]) == 10
    assert len([control for control in controls if isinstance(control, dac.RadioGroup)]) == 5
    assert [component_props(node)["size"] for node in tables(table.semantic_style())] == ["small", "medium"]
    assert component_props(table.unified_column_config())["columns"][-1]["align"] == "left"
    assert all(isinstance(value, (str, int)) for row in table.dynamic_rows() for value in row.values())
    assert table.dynamic_columns()[-1]["render"] == {"function": "table.dynamicActions"}
    assert all(
        column["shouldCellUpdate"] == {"function": "table.cellChanged", "options": {"field": column["dataIndex"]}}
        for column in table.dynamic_columns()
    )


PROBE_HEADER = r"""
const errors = [];
const originalError = console.error;
console.error = (...args) => {
    errors.push(args.map(String).join(" "));
    originalError(...args);
};
window.addEventListener("error", (event) => errors.push(event.message));
window.addEventListener("unhandledrejection", (event) => errors.push(String(event.reason)));
const delay = () => new Promise((resolve) => setTimeout(resolve, 50));
async function until(predicate, description) {
    if (window.pythonProbeState) window.pythonProbeState.waiting = description;
    const deadline = Date.now() + 8000;
    for (let attempt = 0; attempt < 120 && Date.now() < deadline; attempt++) {
        if (window.pythonProbeState) {
            window.pythonProbeState.attempt = attempt;
        }
        if (predicate()) return;
        await delay();
    }
    throw new Error(description);
}
function fill(input, value) {
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, "value").set.call(input, value);
    input.dispatchEvent(new Event("input", { bubbles: true }));
    input.dispatchEvent(new Event("change", { bubbles: true }));
}
function enter(input) {
    for (const type of ["keydown", "keyup"]) {
        input.dispatchEvent(new KeyboardEvent(type, {
            key: "Enter", code: "Enter", keyCode: 13, which: 13, bubbles: true,
        }));
    }
}
function row(id, key) {
    return document.querySelector(`#${id} [data-row-key="${key}"]`);
}
function page(id, number) {
    return document.getElementById(id).closest(".ant-table-wrapper")
        .querySelector(`.ant-pagination-item-${number}`);
}
function control(type, key) {
    return document.getElementById(JSON.stringify({ key: String(key), type }));
}
function input(field, key) {
    return document.getElementById(
        JSON.stringify({ field, key: String(key), type: "table-row-input" })
    );
}
function reportTableProbe(checks) {
    const output = document.createElement("pre");
    output.id = "form-probe-result";
    output.textContent = JSON.stringify({ checks, errors, waiting: window.pythonProbeState?.waiting });
    document.body.appendChild(output);
}
"""

SELECTION_PROBE = (
    PROBE_HEADER
    + r"""
async function probe() {
    const checks = [];
    window.pythonProbeState = { checks, errors };
    window.pythonProbeState = { checks, errors };
    try {
        await until(() => row("table-selection", 4), "Selection rows missing");
        if (!row("table-selection", 4).querySelector("input").disabled)
            throw new Error("Disabled checkbox is enabled");
        row("table-selection", 1).querySelector("input").click();
        await until(
            () => document.querySelector("#table-selection-output")?.textContent.includes("'1'"),
            "Selection not published"
        );
        document.querySelectorAll("#table-selection-type input")[1].click();
        await until(
            () => row("table-selection", 4).querySelector("input[type=radio]")?.disabled,
            "Radio did not keep disabled row"
        );
        checks.push("disabled-checkbox-radio");
        const reload = document.querySelector("#table-selection-reload");
        if (!reload.disabled) throw new Error("Reload enabled with no selection");
        row("table-selection-action", 0).querySelector("input").click();
        await until(() => !reload.disabled, "Reload was not enabled");
        reload.click();
        await until(() => reload.classList.contains("ant-btn-loading"), "Loading not shown");
        await until(
            () =>
                reload.disabled && !row("table-selection-action", 0).querySelector("input").checked,
            "Reload did not clear selection"
        );
        checks.push("reload-loading-and-reset");
        async function selection(index) {
            document.querySelector("#table-custom-selection .ant-table-selection-extra > span")
              .dispatchEvent(new MouseEvent("mouseover", {bubbles: true}));
            await until(
                () =>
                    [...document.querySelectorAll(".ant-dropdown:not(.ant-dropdown-hidden) .ant-dropdown-menu-item")]
                        .length >= 5,
                "Selection menu missing"
            );
            [...document.querySelectorAll(".ant-dropdown:not(.ant-dropdown-hidden) .ant-dropdown-menu-item")][
                index
            ].click();
            document.querySelector("#table-custom-selection .ant-table-selection-extra > span")
                .dispatchEvent(new MouseEvent("mouseout", {bubbles: true, relatedTarget: document.body}));
        }
        await selection(0);
        await until(
            () =>
                [...document.querySelectorAll("#table-custom-selection tbody input")].every(
                    (input) => input.checked
                ),
            "All selection failed"
        );
        page("table-custom-selection", 2).click();
        await until(
            () => row("table-custom-selection", 10)?.querySelector("input")?.checked,
            "All did not select across pages"
        );
        await selection(1);
        await until(
            () =>
                [...document.querySelectorAll("#table-custom-selection tbody input")].every(
                    (input) => !input.checked
                ),
            "Invert selection failed"
        );
        page("table-custom-selection", 1).click();
        await until(
            () => row("table-custom-selection", 0)?.querySelector("input")?.checked,
            "Invert discarded other pages"
        );
        await selection(2);
        await until(
            () =>
                [...document.querySelectorAll("#table-custom-selection tbody input")].every(
                    (input) => !input.checked
                ),
            "None selection failed"
        );
        await selection(3);
        await until(
            () =>
                row("table-custom-selection", 0).querySelector("input").checked &&
                !row("table-custom-selection", 1).querySelector("input").checked,
            "Odd selection failed"
        );
        await selection(4);
        await until(
            () =>
                !row("table-custom-selection", 0).querySelector("input").checked &&
                row("table-custom-selection", 1).querySelector("input").checked,
            "Even selection failed"
        );
        checks.push("all-invert-none-odd-even");
        document.querySelector("#table-controlled-sort").click();
        await until(
            () =>
                row("table-controlled", 2) ===
                document.querySelector("#table-controlled tbody tr[data-row-key]"),
            "Controlled age sort failed"
        );
        document.querySelector("#table-controlled-filter").click();
        await delay();
        if (
            row("table-controlled", 2) !==
            document.querySelector("#table-controlled tbody tr[data-row-key]")
        )
            throw new Error("Clear filters also cleared sorting");
        document.querySelector("#table-controlled-clear").click();
        await until(
            () =>
                row("table-controlled", 1) ===
                document.querySelector("#table-controlled tbody tr[data-row-key]"),
            "Clear all did not restore original order"
        );
        checks.push("controlled-sort-and-clear");
        page("table-remote", 2).click();
        await until(() => row("table-remote", 10), "Server pagination failed");
        row("table-remote", 10).querySelector("input").click();
        page("table-remote", 1).click();
        await until(() => row("table-remote", 0), "Server first page missing");
        page("table-remote", 2).click();
        await until(
            () => row("table-remote", 10)?.querySelector("input")?.checked,
            "Server pagination lost selection"
        );
        checks.push("server-pagination-selection");
    } catch (error) {
        errors.push(error.stack || String(error));
    }
    reportTableProbe(checks);
}
setTimeout(probe, 100);
"""
)

EDIT_PROBE = (
    PROBE_HEADER
    + r"""
async function probe() {
    const checks = [];
    window.pythonProbeState = { checks, errors };
    try {
        await until(() => control("table-row-edit", 0), "Edit controls missing");
        control("table-row-edit", 0).click();
        await until(() => input("name", 0), "Row did not enter edit mode");
        if (!control("table-row-edit", 1).disabled)
            throw new Error("Another row can edit concurrently");
        fill(input("name", 0), "");
        control("table-row-save", 0).click();
        await until(
            () => document.querySelector("#table-row-error").textContent.length > 0,
            "Required validation missing"
        );
        fill(input("name", 0), "张小明");
        fill(input("address", 0), "北京市测试路 9 号");
        control("table-row-save", 0).click();
        await until(
            () => !input("name", 0) && row("table-editable-row", 0).textContent.includes("张小明"),
            "Row save failed"
        );
        control("table-row-edit", 0).click();
        await until(() => input("name", 0), "Row re-edit failed");
        fill(input("name", 0), "未保存");
        row("table-editable-row", 0).querySelectorAll("td:last-child button")[1].click();
        await until(
            () => document.querySelector(".ant-popconfirm button.ant-btn-primary"),
            "Cancel confirmation missing"
        );
        document.querySelector(".ant-popconfirm button.ant-btn-primary").click();
        await until(
            () => !input("name", 0) && row("table-editable-row", 0).textContent.includes("张小明"),
            "Cancel changed saved data"
        );
        control("table-row-edit", 0).click();
        await until(() => input("name", 0), "Edit before pagination failed");
        page("table-editable-row", 2).click();
        await until(
            () => control("table-row-edit", 10) && !control("table-row-edit", 10).disabled,
            "Pagination did not cancel edit"
        );
        checks.push("row-validation-save-cancel-pagination");
        const cell = () => row("table-editable-cell", 0).querySelectorAll("td")[0];
        const cellWidths = () => Array.from(row("table-editable-cell", 0).cells,
            (element) => element.getBoundingClientRect().width);
        const initialWidths = cellWidths();
        const assertStableWidths = () => {
            if (cellWidths().some((width, index) => Math.abs(width - initialWidths[index]) > 1))
                throw new Error("Cell editing changed column widths");
        };
        cell().querySelector("button").click();
        await until(() => cell().querySelector("input"), "Cell edit did not open");
        assertStableWidths();
        fill(cell().querySelector("input"), "");
        await delay();
        enter(cell().querySelector("input"));
        await until(() => cell().querySelector("[role=alert]"), "Cell required validation missing");
        assertStableWidths();
        fill(cell().querySelector("input"), "李小华");
        await delay();
        enter(cell().querySelector("input"));
        await until(
            () => !cell().querySelector("input") && cell().textContent.includes("李小华"),
            "Cell save failed"
        );
        assertStableWidths();
        document.querySelector("#table-cell-add").click();
        await until(() => row("table-editable-cell", 2), "Add row failed");
        if (!cell().textContent.includes("李小华"))
            throw new Error("Add discarded previous cell edit");
        row("table-editable-cell", 1).querySelector("td:last-child button").click();
        await until(
            () => document.querySelector(".ant-popconfirm button.ant-btn-primary"),
            "Delete confirmation missing"
        );
        document.querySelector(".ant-popconfirm button.ant-btn-primary").click();
        await until(() => !row("table-editable-cell", 1), "Delete row failed");
        document.querySelector("#table-cell-add").click();
        await until(() => row("table-editable-cell", 3), "Added key was reused");
        checks.push("cell-validation-save-add-delete");
        document.querySelector("#table-empty-toggle").click();
        await until(
            () => document.querySelector("#table-empty .ant-empty-description"),
            "Empty state did not render"
        );
        document.querySelector("#table-empty-toggle").click();
        await until(() => row("table-empty", 4), "Empty state did not restore data");
        checks.push("empty-data-toggle");
        await until(
            () =>
                document.querySelectorAll(
                    "#table-nested-probe .ant-table-expanded-row .ant-table-tbody tr[data-row-key]"
                ).length >= 3,
            "Prepared nested table missing"
        );
        checks.push("prepared-nested-tables");
        document.querySelector("#table-dynamic-title").click();
        await until(
            () => document.querySelector("#table-dynamic .ant-table-title"),
            "Dynamic title missing"
        );
        document.querySelector("#table-dynamic-footer").click();
        await until(
            () => !document.querySelector("#table-dynamic .ant-table-footer"),
            "Dynamic footer did not hide"
        );
        document.querySelector("#table-dynamic-data").click();
        await until(() => !row("table-dynamic", 0), "Dynamic data did not clear");
        document.querySelector("#table-dynamic-data").click();
        await until(() => row("table-dynamic", 0), "Dynamic data did not return");
        checks.push("dynamic-title-footer-data");
    } catch (error) {
        errors.push(error.stack || String(error));
    }
    reportTableProbe(checks);
}
setTimeout(probe, 100);
"""
)

VIRTUAL_PROBE = (
    PROBE_HEADER
    + r"""
async function probe() {
    const checks = [];
    window.pythonProbeState = { checks, errors };
    try {
        await until(() => row("table-virtual", 0), "Virtual rows missing");
        if (document.querySelectorAll("#table-virtual tr[data-row-key]").length > 40)
            throw new Error("Virtual table rendered all rows");
        document.querySelector("#table-virtual-scroll").click();
        await until(() => row("table-virtual", 999), "ScrollTo index failed");
        checks.push("10000-rows-and-scrollTo");
        const count = [...document.querySelectorAll("#table-virtual-count input")];
        count[1].click();
        await until(
            () => row("table-virtual", 0) && !row("table-virtual", 4),
            "Virtual count did not shrink"
        );
        if (!document.querySelector("#table-virtual-scroll").disabled)
            throw new Error("Scroll button enabled with four rows");
        document.querySelector("#table-virtual-expanded").click();
        await until(
            () => row("table-virtual", 0)?.querySelector(".ant-table-row-expand-icon"),
            "Virtual expansion missing"
        );
        if (!row("table-virtual", 1).querySelector(".ant-table-row-expand-icon-spaced"))
            throw new Error("Odd row can expand");
        row("table-virtual", 0).querySelector(".ant-table-row-expand-icon").click();
        await until(
            () => document.querySelector("#table-virtual .ant-table-expanded-row"),
            "Virtual expansion did not render"
        );
        document.querySelector("#table-virtual-empty").click();
        await until(() => !row("table-virtual", 0), "Virtual empty did not clear");
        document.querySelector("#table-virtual-empty").click();
        await until(() => row("table-virtual", 0), "Virtual empty did not restore");
        checks.push("virtual-count-expand-empty");
        document.querySelector("#table-sticky-top").click();
        await until(
            () => document.querySelector("#table-sticky .ant-table-header tfoot.ant-table-summary"),
            "Sticky summary not moved to top"
        );
        document.querySelector("#table-sticky-top").click();
        await until(
            () => document.querySelector("#table-sticky .ant-table-summary.ant-table-sticky-holder tfoot"),
            "Sticky summary not returned to bottom"
        );
        checks.push("sticky-summary-top-bottom");
        const merged = document.querySelector("#table-merged-probe");
        if (!merged.querySelector('td[colspan="5"]') || !merged.querySelector('td[rowspan="2"]'))
            throw new Error("Merged cells missing");
        checks.push("row-and-column-merge");
    } catch (error) {
        errors.push(String(error));
    }
    reportTableProbe(checks);
}
setTimeout(probe, 100);
"""
)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
@pytest.mark.parametrize("group", ["selection", "editing", "virtual"])
def test_official_table_interactions_in_chrome(group, locale, tmp_path):
    groups = {
        "selection": (
            [
                table.row_selection(),
                table.selection_actions(),
                table.custom_selection(),
                table.controlled_filter_sorter(),
                table.remote_data(),
            ],
            SELECTION_PROBE,
            [
                "disabled-checkbox-radio",
                "reload-loading-and-reset",
                "all-invert-none-odd-even",
                "controlled-sort-and-clear",
                "server-pagination-selection",
            ],
        ),
        "editing": (
            [
                table.editable_rows(),
                table.editable_cells(),
                table.custom_empty(),
                html.Div(table.nested_table(), id="table-nested-probe"),
                table.dynamic_settings(),
            ],
            EDIT_PROBE,
            [
                "row-validation-save-cancel-pagination",
                "cell-validation-save-add-delete",
                "empty-data-toggle",
                "prepared-nested-tables",
                "dynamic-title-footer-data",
            ],
        ),
        "virtual": (
            [table.virtual_list(), table.sticky(), html.Div(table.merged_cells(), id="table-merged-probe")],
            VIRTUAL_PROBE,
            ["10000-rows-and-scrollTo", "virtual-count-expand-empty", "sticky-summary-top-bottom", "row-and-column-merge"],
        ),
    }
    examples, probe, expected = groups[group]
    report = run_form_probe(
        locale,
        [dcc.Store(id="preferences", data={"locale": locale}), *examples],
        probe,
        {},
        tmp_path,
        register=register_callbacks,
        javascript=localize_component(table.TABLE_JS, locale),
    )
    assert report["errors"] == [], report
    assert report["checks"] == expected
