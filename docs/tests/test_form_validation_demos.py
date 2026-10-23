import ast
import os
import subprocess
from types import SimpleNamespace
from typing import Any

import pytest
from dash import Dash, no_update
from dash.exceptions import PreventUpdate
from src.callbacks.data_entry import form as form_callbacks
from src.callbacks.data_entry.form import (
    DEPENDENCIES_SNAPSHOT_JS,
    credential_validation_feedback,
    passenger_rows,
    passenger_validation,
)
from src.layouts.data_entry.form.layout import CALLBACK_VALIDATION_CALLBACK, DEMOS, FORM_JS, dynamic_list
from src.utils.i18n import localize_component

from src import create_app

from .component_helpers import component_props


@pytest.mark.parametrize("timezone", ["UTC", "Asia/Shanghai", "America/New_York"])
def test_timestamp_normalization_round_trips_in_the_browser_timezone(timezone):
    script = (
        "global.window = {};\n"
        + FORM_JS
        + r"""
const assert = require('node:assert/strict');
const {timestampValueProps, dateTimestamp} = window.dashAntdFunctions.form;
for (const value of [null, undefined, '']) {
    assert.deepEqual(timestampValueProps(value), {value: null});
    assert.equal(dateTimestamp(value), null);
}
assert.deepEqual(timestampValueProps('invalid'), {value: null});
assert.equal(dateTimestamp('invalid'), null);
for (const value of ['2024-01-01', '2026-10-23', '2024-03-10', '2024-11-03']) {
    const [year, month, day] = value.split('-').map(Number);
    const timestamp = dateTimestamp(value);
    assert.equal(timestamp, String(new Date(year, month - 1, day).getTime()));
    assert.deepEqual(timestampValueProps(timestamp), {value});
    assert.deepEqual(timestampValueProps(Number(timestamp)), {value});
}
assert.notEqual(timestampValueProps(0).value, null);
assert.notEqual(timestampValueProps(-86400000).value, null);
"""
    )
    subprocess.run(  # noqa: S603
        ["node", "-e", script],  # noqa: S607
        check=True,
        capture_output=True,
        text=True,
        env={**os.environ, "TZ": timezone},
    )


def test_value_props_normalize_demo_uses_date_picker_and_exposes_submission():
    demo = next(demo for demo in DEMOS if demo.id == "form-value-props-normalize")
    props = component_props(demo.layout())
    assert props["initialValues"] == {"date": 1704067200000}
    field = component_props(props["children"][0])
    assert field["children"].__class__.__name__ == "DatePicker"
    assert field["name"] == "date"
    assert field["getValueProps"] == {"function": "form.timestampValueProps"}
    assert field["normalize"] == {"function": "form.dateTimestamp"}
    for locale in ("zh-cn", "en-us"):
        ast.parse(demo.python_source_for(locale))
        assert "form.timestampValueProps" in demo.javascript_source_for(locale)
        assert "form.dateTimestamp" in demo.javascript_source_for(locale)
    app = create_app({"TESTING": True}).state.dash
    assert app.callback_map["form-normalize-result.code"]["inputs"] == [{"id": "form-value-props-form", "property": "values"}]


@pytest.mark.parametrize(
    ("username", "password", "expected"),
    [
        (None, None, ("error", "error", "用户名不能为空！", "密码不能为空！")),
        ("", "123456", ("error", None, "用户名不能为空！", None)),
        ("fac", "", (None, "error", None, "密码不能为空！")),
        ("missing", "123456", ("error", None, "用户不存在！", None)),
        ("fac", "wrong", (None, "error", None, "密码错误！")),
        ("fac", "123456", (None, "success", None, "密码正确！")),
    ],
)
def test_callback_validation_feedback_and_displayed_source_match(username, password, expected):
    assert credential_validation_feedback(username, password) == expected
    callback = next(node for node in ast.parse(CALLBACK_VALIDATION_CALLBACK).body if isinstance(node, ast.FunctionDef))
    callback.decorator_list = []
    namespace = {}
    exec(compile(ast.Module(body=[callback], type_ignores=[]), "<form-demo>", "exec"), namespace)  # noqa: S102
    assert namespace["validate_credentials"](1, username, password) == expected


def test_form_dependency_callback_only_listens_to_confirmation():
    app = create_app({"TESTING": True}).state.dash
    callback = app.callback_map["form-dependencies-values.children"]
    assert callback["inputs"] == [{"id": "form-dependencies-password2", "property": "value"}]
    assert callback["state"] == [{"id": "form-dependencies-password", "property": "value"}]
    callbacks = app._callback_list
    assert next(item for item in callbacks if item["output"] == "form-dependencies-values.children")["prevent_initial_call"]
    validation = next(item for key, item in app.callback_map.items() if "form-callback-validation-username-item" in key)
    assert validation["inputs"] == [{"id": "form-callback-validation-submit", "property": "n_clicks"}]
    assert {"id": "locale", "property": "data"} in validation["state"]


def test_form_validation_demos_and_named_rules_have_matching_contracts():
    demos = {demo.id: demo for demo in DEMOS}
    dependencies = demos["form-dependencies"].layout()
    assert component_props(dependencies)["autoComplete"] == "off"
    assert component_props(dependencies)["children"][2].name == "password2"
    assert component_props(dependencies)["children"][2].dependencies == ["password"]
    assert component_props(dependencies)["children"][2].rules[1]["options"]["message"] == "两次输入的密码不一致！"
    assert component_props(dependencies)["children"][3].noStyle
    assert component_props(dependencies)["children"][1].rules == [{"required": True}]
    assert component_props(dependencies)["children"][2].rules[0] == {"required": True}
    assert (
        "placeholder" not in component_props(component_props(dependencies)["children"][1])["children"].to_plotly_json()["props"]
    )
    assert component_props(component_props(dependencies)["children"][3])["children"].__class__.__name__ == "Typography"
    assert (
        component_props(component_props(component_props(dependencies)["children"][3])["children"])["children"][
            1
        ].__class__.__name__
        == "Pre"
    )
    assert "app.clientside_callback" in demos["form-dependencies"].python_callback
    assert demos["form-callback-validation"].python_callback


def test_form_named_validator_and_snapshot_preserve_current_values():
    script = (
        "global.window = {dash_clientside: {no_update: {}}};\n"
        + FORM_JS
        + "\nconst snapshot = "
        + DEPENDENCIES_SNAPSHOT_JS
        + r""";
const assert = require('node:assert/strict');
async function check() {
    let password = 'first';
    const rule = window.dashAntdFunctions.form.confirmPasswordRule(
        {getFieldValue: name => name === 'password' ? password : undefined},
        {message: 'Passwords must match'}
    );
    await rule.validator({}, 'first');
    password = 'second';
    await assert.rejects(rule.validator({}, 'first'), /Passwords must match/);
    await rule.validator({}, 'second');
    await rule.validator({}, '');
    assert.equal(snapshot(null, password), window.dash_clientside.no_update);
    assert.deepEqual(JSON.parse(snapshot('second', password)), {password: 'second', password2: 'second'});
    assert.deepEqual(JSON.parse(snapshot('first', undefined)), {password2: 'first'});
    assert.deepEqual(JSON.parse(snapshot('', '')), {password: '', password2: ''});
}
check().catch(error => {console.error(error); process.exitCode = 1;});
"""
    )
    subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)  # noqa: S603, S607


def test_callback_validation_messages_are_localized():
    for message in ("用户不存在！", "密码错误！", "密码正确！", "用户名不能为空！", "密码不能为空！"):
        assert localize_component(message, "zh-cn") == message
        assert localize_component(message, "en-us") != message


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_form_validation_code_previews_are_standalone_and_localized(locale):
    demos = {demo.id: demo for demo in DEMOS}
    for demo_id in ("form-dependencies", "form-callback-validation"):
        demo = demos[demo_id]
        ast.parse(demo.python_source_for(locale))
        assert ".callbacks.data_entry.form" not in demo.python_source_for(locale)
    callback = demos["form-callback-validation"].python_source_for(locale)
    assert localize_component("用户不存在！", locale) in callback
    assert localize_component("密码正确！", locale) in callback
    dependencies_source = demos["form-dependencies"].python_source_for(locale)
    assert localize_component("两次输入的密码不一致！", locale) in dependencies_source


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_python_dynamic_list_replaces_react_render_functions(locale):
    demos = {demo.id: demo for demo in DEMOS}
    assert "form-error-list" not in demos
    layout = localize_component(dynamic_list(), locale)
    assert component_props(layout)["children"][0].data == {"ids": [], "nextId": 0}
    messages = component_props(layout)["children"][1].data
    assert messages["headValue"] == localize_component("首位乘客", locale)
    form = component_props(layout)["children"][2]
    assert component_props(component_props(form)["children"][0])["children"] == []
    assert component_props(component_props(form)["children"][1])["children"][2].__class__.__name__ == "FormErrorList"
    assert component_props(component_props(form)["children"][1])["children"][2].errors == []
    assert form.wrapperCol == {"xs": {"span": 24, "offset": 0}, "sm": {"span": 20, "offset": 4}}
    assert component_props(component_props(form)["children"][2])["children"].htmlType == "submit"
    demo = demos["form-list"]
    ast.parse(demo.python_source_for(locale))
    assert demo.javascript_source_for(locale) == ""
    source = demo.python_source_for(locale)
    assert "React.createElement" not in source
    assert "dac.FormList(" not in source
    assert 'Output("form-passenger-errors", "errors")' in source
    assert "State(" in source and "ALL" in source
    assert ".callbacks.data_entry.form" not in source
    app = create_app({"TESTING": True}).state.dash
    assert any("form-passenger-output.code" in key for key in app.callback_map)
    assert any("form-passenger-list.children" in key for key in app.callback_map)
    validate = next(item for key, item in app.callback_map.items() if "form-passenger-output.code" in key)
    assert {"id": "form-passenger-form", "property": "n_submit"} in validate["inputs"]


@pytest.mark.parametrize(
    ("values", "expected_errors", "expected_statuses", "valid"),
    [
        ([], ["至少需要两位乘客"], [], False),
        (["Alice"], ["至少需要两位乘客"], [None], False),
        (["Alice", "Bob"], [], [None, None], True),
        (["Alice", "   "], [], [None, "error"], False),
        ([None, ""], [], ["error", "error"], False),
    ],
)
def test_python_passenger_validation(values, expected_errors, expected_statuses, valid):
    messages = component_props(dynamic_list())["children"][1].data
    statuses, helps, errors, result = passenger_validation(values, messages, True)
    assert statuses == expected_statuses
    assert errors == expected_errors
    assert result is valid
    assert helps == [messages["requiredMessage"] if status else None for status in statuses]


def test_python_passenger_rows_preserve_values_and_use_stable_ids():
    messages = component_props(dynamic_list())["children"][1].data
    rows = passenger_rows([3, 0, 2], {3: "Head", 0: "Alice", 2: "Tail"}, messages)
    assert [row.id["index"] for row in rows] == [3, 0, 2]
    assert [component_props(row)["children"][0].value for row in rows] == ["Head", "Alice", "Tail"]
    assert [row.label for row in rows] == [messages["label"], None, None]
    assert all(len(component_props(row)["children"]) == 2 for row in rows)
    assert all(component_props(row)["children"][1].__class__.__name__ == "Icon" for row in rows)
    assert all(component_props(row)["children"][1].style["cursor"] == "pointer" for row in rows)
    assert len(component_props(passenger_rows([2], {2: "Tail"}, messages)[0])["children"]) == 1


def test_python_passenger_callbacks_keep_values_and_never_reuse_ids(monkeypatch):
    app = Dash(__name__, suppress_callback_exceptions=True)
    form_callbacks.register_passenger_callbacks(app)
    update = next(value["callback"].__wrapped__ for key, value in app.callback_map.items() if "form-passenger-state.data" in key)
    messages = component_props(dynamic_list())["children"][1].data
    monkeypatch.setattr(form_callbacks, "ctx", SimpleNamespace(triggered_id="form-passenger-add-head"))
    state, rows = update(
        1,
        1,
        [0, 0],
        {"ids": [0, 2], "nextId": 3},
        [{"index": 0}, {"index": 2}],
        ["Alice", "Tail"],
        messages,
    )
    assert state == {"ids": [3, 0, 2], "nextId": 4}
    assert [component_props(row)["children"][0].value for row in rows] == [messages["headValue"], "Alice", "Tail"]
    monkeypatch.setattr(form_callbacks, "ctx", SimpleNamespace(triggered_id={"type": "form-passenger-remove", "index": 3}))
    state, rows = update(
        1,
        1,
        [1, 0, 0],
        state,
        [{"index": 3}, {"index": 0}, {"index": 2}],
        [messages["headValue"], "Alice", "Tail"],
        messages,
    )
    assert state == {"ids": [0, 2], "nextId": 4}
    assert [component_props(row)["children"][0].value for row in rows] == ["Alice", "Tail"]
    monkeypatch.setattr(form_callbacks, "ctx", SimpleNamespace(triggered_id="form-passenger-add"))
    state, rows = update(2, 1, [0, 0], state, [{"index": 0}, {"index": 2}], ["Alice", "Tail"], messages)
    assert state["ids"] == [0, 2, 4]
    assert state["nextId"] == 5
    assert component_props(rows[-1])["children"][0].value == ""
    monkeypatch.setattr(form_callbacks, "ctx", SimpleNamespace(triggered_id={"type": "form-passenger-remove", "index": 4}))
    with pytest.raises(PreventUpdate):
        update(2, 1, [0, 0, 0], state, [{"index": 0}, {"index": 2}, {"index": 4}], ["Alice", "Tail", ""], messages)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_python_source_callbacks_run_without_docs_private_imports(locale):
    app = Dash(__name__, suppress_callback_exceptions=True)
    source = next(demo for demo in DEMOS if demo.id == "form-list").python_source_for(locale)
    namespace: dict[str, Any] = {"app": app}
    exec(compile(source, "<python-passenger-demo>", "exec"), namespace)  # noqa: S102 - execute the displayed example.
    validate = next(
        value["callback"].__wrapped__ for key, value in app.callback_map.items() if "form-passenger-output.code" in key
    )
    messages = component_props(localize_component(dynamic_list(), locale))["children"][1].data
    namespace["ctx"] = SimpleNamespace(triggered_id="form-passenger-form")
    assert validate(1, {"ids": [], "nextId": 0}, [], messages) == ([messages["minimum"]], [], [], no_update)
    assert validate(1, {"ids": [0, 1]}, ["Alice", "Bob"], messages)[-1] == '{\n  "names": [\n    "Alice",\n    "Bob"\n  ]\n}'
    namespace["ctx"] = SimpleNamespace(triggered_id={"type": "form-passenger-name", "index": 1})
    assert validate(1, {"ids": [0, 1]}, ["Alice", "Bob"], messages)[-1] is no_update
