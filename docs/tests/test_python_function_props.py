import ast
import json
from pathlib import Path

import pytest
from dash import Dash, Input, Output, State, ctx, dcc, html
from dash.development.base_component import Component
from plotly.utils import PlotlyJSONEncoder
from src.callbacks.data_entry.checkbox import register_callbacks as register_checkbox_callbacks
from src.callbacks.data_entry.radio import register_callbacks as register_radio_callbacks
from src.layouts.data_display.table.layout import basic as table_basic
from src.layouts.data_entry.checkbox.layout import checkbox_class_names
from src.layouts.data_entry.radio.layout import radio_class_names
from src.layouts.data_entry.select.layout import custom_search, option_render, search_sort
from src.layouts.feedback.message.layout import message_styles
from src.layouts.registry import DEMOS
from src.layouts.spec import JAVASCRIPT_ASSIGNMENT
from src.utils.docgen import collect_docs_function_references
from src.utils.i18n import localize_component

import dash_antd_components as dac

from .test_form_validation_browser import run_form_probe


def components(value):
    if isinstance(value, Component):
        yield value
        for item in value.to_plotly_json()["props"].values():
            yield from components(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from components(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from components(item)


@pytest.mark.parametrize(
    "demo",
    [demo for demo in DEMOS.values() if demo.layout.__name__ == "semantic_style" and demo.id != "tree-select-style-class"],
    ids=lambda demo: demo.id,
)
def test_semantic_examples_use_python_dictionaries_and_callbacks(demo):
    assert demo.javascript_source == ""
    for component in components(demo.layout()):
        for prop in ("styles", "classNames"):
            value = component.to_plotly_json()["props"].get(prop)
            if value is not None:
                assert isinstance(value, dict)
                assert "function" not in value
    assert "函数样式" not in demo.python_source
    assert "函数类名" not in demo.python_source


@pytest.mark.parametrize(
    "demo_id",
    [
        "masonry-basic",
        "masonry-responsive",
        "masonry-image",
        "masonry-style-class",
        "table-basic",
        "table-bordered",
        "select-option-render",
        "transfer-advanced",
        "transfer-custom-item",
        "checkbox-style-class",
        "radio-style-class",
        "message-semantic-style",
    ],
)
def test_python_component_previews_execute_without_docs_imports(demo_id):
    demo = DEMOS[demo_id]
    source = demo.python_source
    assert "from src." not in source
    assert "from ..." not in source
    tree = ast.parse(source)
    namespace = {
        "app": Dash(__name__, suppress_callback_exceptions=True),
        "dac": dac,
        "dcc": dcc,
        "html": html,
        "Input": Input,
        "Output": Output,
        "State": State,
        "ctx": ctx,
    }
    exec(compile(tree, "<demo>", "exec"), namespace)  # noqa: S102 - execute repository-owned previews


def test_prepared_python_content_retains_search_sorting_and_original_data():
    table = table_basic()
    table_props = table.to_plotly_json()["props"]
    rows = table_props["dataSource"]
    assert rows[0]["name"].href == "#table-basic"
    assert rows[0]["tags"].children[0].children == "热心"
    assert rows[1]["tags"].children[0].color == "volcano"
    assert rows[0]["action"].children[0].children == ["邀请 ", "胡彦斌"]
    assert all("render" not in column for column in table_props["columns"])
    assert custom_search().to_plotly_json()["props"]["showSearch"] == {"optionFilterProp": "label"}
    select = option_render()
    select_props = select.to_plotly_json()["props"]
    assert select_props["optionLabelProp"] == "title"
    assert select_props["showSearch"] == {"optionFilterProp": "title"}
    assert select_props["options"][0]["title"] == "Happy"
    assert isinstance(select_props["options"][0]["label"], dac.Flex)
    assert [option["label"] for option in search_sort().to_plotly_json()["props"]["options"]] == [
        "Cancelled",
        "Closed",
        "Communicated",
        "Identified",
        "Not Identified",
        "Resolved",
    ]
    json.dumps([table, select], cls=PlotlyJSONEncoder)


@pytest.mark.parametrize("checked", [False, True])
def test_python_checked_styles_remain_dynamic(checked):
    for make_classes in (checkbox_class_names, radio_class_names):
        classes = make_classes(checked)
        assert ("bg-[var(--ant-color-warning)]" in classes["icon"]) is checked
        assert ("text-[var(--ant-color-text-disabled)]" in classes["label"]) is not checked
    assert message_styles("error")["root"]["backgroundColor"] == "#fff2f0"
    assert message_styles("success")["root"]["backgroundColor"] == "#f6ffed"


def test_removed_renderers_are_not_registered_or_referenced():
    removed = {
        "masonry.renderCard",
        "masonry.renderImage",
        "table.renderName",
        "table.renderTags",
        "table.renderActions",
        "table.renderAction",
        "table.renderTooltip",
        "table.footer",
        "table.filterSearch",
        "select.filterOption",
        "select.filterSort",
        "select.optionRender",
        "transfer.renderDescription",
        "transfer.renderItem",
        "autoComplete.caseInsensitive",
        "cascader.filter",
        "checkbox.semanticClassNames",
        "radio.semanticClassNames",
        "message.semanticStyles",
    }
    references = collect_docs_function_references()
    assert references.isdisjoint(removed)
    bundle = (Path(__file__).parents[1] / "src/assets/js/bundle.js").read_text()
    registrations = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(bundle)}
    assert registrations.isdisjoint(removed)
    assert {reference for reference in references if reference.endswith(("semanticStyles", "semanticClassNames"))} == {
        "treeSelect.semanticStyles"
    }


PYTHON_PROBE = r"""
const errors = [];
const originalError = console.error;
console.error = (...args) => { errors.push(args.map(String).join(' ')); originalError(...args); };
window.addEventListener('error', event => errors.push(event.message));
window.addEventListener('unhandledrejection', event => errors.push(String(event.reason)));
const delay = () => new Promise(resolve => setTimeout(resolve, 50));
async function until(predicate, description) {
    for (let attempt = 0; attempt < 200; attempt++) {
        if (predicate()) return;
        await delay();
    }
    throw new Error(description);
}
function input(id) {
    return document.querySelector(`input#${id}`) || document.querySelector(`#${id} input`);
}
function warning(id) {
    return input(id).closest('label').outerHTML.includes('bg-[var(--ant-color-warning)]');
}
async function checkPythonExamples() {
    const checks = [];
    window.pythonProbeState = {checks, errors};
    try {
        await until(() => input('checkbox-python-class') && input('radio-python-class'), 'Controls did not render');
        await until(() => warning('checkbox-python-class'), 'Initial checked classes were missing');
        input('checkbox-python-class').click();
        await until(() => !input('checkbox-python-class').checked && !warning('checkbox-python-class'),
            'Checkbox callback did not remove checked classes');
        input('checkbox-python-class').click();
        await until(() => input('checkbox-python-class').checked && warning('checkbox-python-class'),
            'Checkbox callback did not restore checked classes');
        checks.push('checkbox');
        input('radio-python-class').click();
        await until(() => input('radio-python-class').checked && !input('radio-object-style').checked &&
            warning('radio-python-class'), 'Radio callback did not select and style its option');
        input('radio-object-style').click();
        await until(() => input('radio-object-style').checked && !input('radio-python-class').checked &&
            !warning('radio-python-class'), 'Radio callback did not clear the other option');
        checks.push('radio');
        await until(() => document.querySelector('#python-table .ant-table-tbody')?.textContent.includes(messages.tableTag),
            'Python table cells did not render');
        if (document.querySelectorAll('#python-table .ant-table-tbody a').length !== 9) {
            throw new Error('Python table links did not render');
        }
        checks.push('table');
        await until(() => document.querySelectorAll('#python-masonry .ant-card').length === 15,
            'Python masonry cards did not render');
        checks.push('masonry');
        const search = document.querySelector('input#python-select') || document.querySelector('#python-select input');
        await until(() => document.querySelector('.ant-select-dropdown')?.textContent.includes('Happy (Feeling Good)'),
            'Python option labels did not render');
        Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(search, 'sad');
        search.dispatchEvent(new Event('input', {bubbles: true}));
        await until(() => {
            const popup = document.querySelector('.ant-select-dropdown');
            return popup?.textContent.includes('Sad (Feeling Blue)') && !popup.textContent.includes('Happy (Feeling Good)');
        }, 'Python option labels broke searching');
        checks.push('select');
        await until(() => document.querySelector('#python-transfer')?.textContent.includes('content1 - description of content1'),
            'Python transfer labels did not render');
        checks.push('transfer');
    } catch (error) {
        errors.push(String(error));
    }
    const result = document.createElement('pre');
    result.id = 'form-probe-result';
    result.textContent = JSON.stringify({checks, errors});
    document.body.appendChild(result);
}
setTimeout(checkPythonExamples, 50);
"""


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_python_styles_and_prepared_slots_in_chrome(locale, tmp_path):
    from src.layouts.data_entry.checkbox.layout import semantic_style as checkbox_style
    from src.layouts.data_entry.radio.layout import semantic_style as radio_style
    from src.layouts.data_entry.transfer.layout import custom_item
    from src.layouts.layout.masonry.layout import basic as masonry_basic

    def register(app):
        register_checkbox_callbacks(app)
        register_radio_callbacks(app)

    table = dac.Table(**{**table_basic().to_plotly_json()["props"], "id": "python-table"})
    masonry = masonry_basic()
    select = dac.Select(**{**option_render().to_plotly_json()["props"], "id": "python-select", "defaultOpen": True})
    transfer = custom_item()
    report = run_form_probe(
        locale,
        [
            checkbox_style(),
            radio_style(),
            table,
            html.Div(masonry, id="python-masonry"),
            select,
            html.Div(transfer, id="python-transfer"),
        ],
        PYTHON_PROBE,
        {"tableTag": localize_component("热心", locale)},
        tmp_path,
        register=register,
        javascript="",
    )
    assert report["errors"] == [], report
    assert report["checks"] == ["checkbox", "radio", "table", "masonry", "select", "transfer"]
