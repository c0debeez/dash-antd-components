import ast
import json
from pathlib import Path

import pytest
from dash import Dash, Input, Output, dcc, html
from src.callbacks.data_display.table import register_callbacks
from src.layouts.data_display.table.layout import auto_height, auto_height_rows, tree_data
from src.layouts.registry import DEMOS
from src.utils.i18n import localize_component

import dash_antd_components as dac

from .test_form_validation_browser import run_form_probe


def flatten_rows(rows):
    for row in rows:
        yield row
        yield from flatten_rows(row.get("children", []))


def test_tree_example_matches_upstream_hierarchy_and_strict_selection():
    controls, table = tree_data().to_plotly_json()["props"]["children"]
    props = table.to_plotly_json()["props"]
    rows = list(flatten_rows(props["dataSource"]))
    assert [row["key"] for row in rows] == [1, 11, 12, 121, 13, 131, 1311, 1312, 2]
    assert [row["age"] for row in rows] == [60, 42, 30, 16, 72, 42, 25, 18, 32]
    assert controls.children[0].children == "严格选择（CheckStrictly）"
    assert controls.children[1].to_plotly_json()["props"]["checked"] is False
    assert props["rowSelection"] == {"type": "checkbox", "checkStrictly": False}
    assert props["columns"][1]["width"] == "12%"
    assert props["columns"][2]["width"] == "30%"
    english = localize_component(props["dataSource"], "en-us")
    assert english[0]["name"] == "胡建国"
    assert english[0]["children"][2]["children"][0]["children"][1]["name"] == "李华"
    assert english[1]["address"] == "杭州湖畔公园 1 号"


def test_auto_height_uses_bounded_layout_and_callback_data():
    switch, container = auto_height().to_plotly_json()["props"]["children"]
    assert switch.to_plotly_json()["props"]["checked"] is True
    assert container.style["height"] == 400
    props = container.children.to_plotly_json()["props"]
    assert props["scroll"] == {"y": "100%"}
    assert props["style"]["height"] == "100%"
    assert props["styles"]["section"]["minHeight"] == 0
    assert props["pagination"] == {"pageSize": 10}
    assert len(props["dataSource"]) == 30
    assert len(auto_height_rows(2)) == 2
    assert "100vh" not in DEMOS["table-auto-height"].python_source
    assert localize_component(auto_height_rows(2), "en-us")[1] == {
        "key": 1,
        "name": "王明 1",
        "age": 33,
        "address": "北京市朝阳区公园路 1 号",
    }


@pytest.mark.parametrize("demo_id", ["table-tree", "table-auto-height"])
@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_table_example_previews_are_standalone(demo_id, locale):
    namespace = {
        "app": Dash(__name__, suppress_callback_exceptions=True),
        "dac": dac,
        "html": html,
        "Input": Input,
        "Output": Output,
    }
    source = DEMOS[demo_id].python_source_for(locale)
    assert "from src." not in source
    exec(compile(ast.parse(source), "<table-demo>", "exec"), namespace)  # noqa: S102 - repository-owned previews


TABLE_PROBE = r"""
const errors = [];
const originalError = console.error;
console.error = (...args) => { errors.push(args.map(String).join(' ')); originalError(...args); };
window.addEventListener('error', event => errors.push(event.message));
window.addEventListener('unhandledrejection', event => errors.push(String(event.reason)));
const delay = () => new Promise(resolve => setTimeout(resolve, 50));
async function until(predicate, description) {
    for (let attempt = 0; attempt < 100; attempt++) {
        if (predicate()) return;
        await delay();
    }
    throw new Error(description);
}
const row = key => document.querySelector(`#table-tree-data tr[data-row-key="${key}"]`);
const checked = key => Boolean(row(key)?.querySelector('input[type=checkbox]')?.checked);
function expand(key) { row(key).querySelector('.ant-table-row-expand-icon').click(); }
function checkBounds() {
    const container = document.querySelector('#table-auto-height-container');
    const body = container.querySelector('.ant-table-body');
    const header = container.querySelector('.ant-table-header');
    const pagination = container.querySelector('.ant-pagination');
    const bounds = container.getBoundingClientRect();
    for (const [name, element] of [['body', body], ['header', header], ['pagination', pagination]]) {
        if (!element) throw new Error(`Missing ${name}`);
        const rect = element.getBoundingClientRect();
        if (rect.bottom > bounds.bottom - 15 || rect.top < bounds.top + 15) {
            const ancestors = [];
            let parent = element;
            while (parent && parent !== container.parentElement) {
                const css = getComputedStyle(parent);
                ancestors.push({class:parent.className,height:css.height,display:css.display,
                    flex:css.flex,minHeight:css.minHeight,maxHeight:css.maxHeight});
                parent = parent.parentElement;
            }
            const geometry = {rect:rect.toJSON(),bounds:bounds.toJSON(),ancestors};
            throw new Error(`${name} outside container: ${JSON.stringify(geometry)}`);
        }
    }
    if (container.scrollHeight > container.clientHeight + 1) throw new Error('Container content overflows');
    if (body.clientHeight < 40) throw new Error('Scrollable body collapsed');
}
async function checkTableExamples() {
    const checks = [];
    try {
        await until(() => row(1) && document.querySelector('#table-auto-height-container .ant-pagination'),
            'Tables did not render');
        expand(1);
        await until(() => row(11) && row(12) && row(13), 'First tree level did not expand');
        expand(12);
        await until(() => row(121), 'Second tree level did not expand');
        expand(13);
        await until(() => row(131), 'Other tree branch did not expand');
        expand(131);
        await until(() => row(1311) && row(1312), 'Third tree level did not expand');
        const keys = [1,11,12,121,13,131,1311,1312];
        row(1).querySelector('input').click();
        await until(() => keys.every(checked) && !checked(2), 'Linked selection failed');
        row(1).querySelector('input').click();
        await until(() => keys.every(key => !checked(key)), 'Linked deselection failed');
        checks.push('linked-selection', 'nested-expansion');
        document.querySelector('#table-tree-check-strictly').click();
        await until(() => document.querySelector('#table-tree-check-strictly').getAttribute('aria-checked') === 'true',
            'Strict switch did not update');
        await new Promise(resolve => setTimeout(resolve, 300));
        row(1).querySelector('input').click();
        await until(() => checked(1) && keys.slice(1).every(key => !checked(key)), 'Strict selection was not independent');
        checks.push('strict-selection');
        await until(() => document.querySelector('#table-auto-height-container .ant-table-body')?.clientHeight > 40,
            'Auto-height body did not settle');
        checkBounds();
        const body = document.querySelector('#table-auto-height-container .ant-table-body');
        if (body.scrollHeight <= body.clientHeight) throw new Error('More rows are not scrollable');
        body.scrollTop = body.scrollHeight;
        await delay();
        checkBounds();
        checks.push('more-rows-bounds');
        const container = document.querySelector('#table-auto-height-container');
        container.style.height = '320px';
        await new Promise(resolve => setTimeout(resolve, 200));
        checkBounds();
        checks.push('resize-bounds');
        container.querySelector('.ant-pagination-next button').click();
        await until(() => container.querySelector('tr[data-row-key="10"]'), 'Pagination did not move to the second page');
        document.querySelector('#table-auto-height-more').click();
        await until(() => container.querySelectorAll('tr[data-row-key]').length === 2, 'Fewer rows did not update');
        await delay();
        checkBounds();
        if (!container.querySelector('.ant-pagination-item-1.ant-pagination-item-active')) {
            throw new Error('Fewer rows did not reset pagination');
        }
        if (!container.textContent.includes(messages.name)) throw new Error('Callback rows lost their locale');
        checks.push('fewer-rows-bounds');
        document.querySelector('#table-auto-height-more').click();
        await until(() => container.querySelectorAll('tr[data-row-key]').length === 10, 'More rows did not return');
        checkBounds();
        container.style.height = '480px';
        await new Promise(resolve => setTimeout(resolve, 200));
        checkBounds();
        checks.push('restore-and-grow');
    } catch (error) {
        errors.push(String(error));
    }
    const result = document.createElement('pre');
    result.id = 'form-probe-result';
    result.textContent = JSON.stringify({checks,errors});
    document.body.appendChild(result);
}
setTimeout(checkTableExamples, 50);
"""


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_table_tree_selection_and_auto_height_in_chrome(locale, tmp_path):
    report = run_form_probe(
        locale,
        [dcc.Store(id="preferences", data={"locale": locale}), tree_data(), auto_height()],
        TABLE_PROBE,
        {"name": "王明"},
        tmp_path,
        register=register_callbacks,
        javascript="",
        assets_folder=Path(__file__).parents[1] / "src/assets",
    )
    assert report["errors"] == [], json.dumps(report, ensure_ascii=False, indent=2)
    assert len(report["checks"]) == 7
