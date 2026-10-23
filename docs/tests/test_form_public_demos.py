"""Contracts for the public Ant Design Form demo conversions."""

import ast
import json
import subprocess
from types import SimpleNamespace

import pytest
from dash import Dash
from dash.exceptions import PreventUpdate
from src.callbacks.data_entry import form_lists
from src.callbacks.data_entry.form import ADVANCED_SEARCH_JS, DYNAMIC_RULE_JS, SCROLL_TO_BIO_JS
from src.callbacks.data_entry.form_lists import SORTABLE_REORDER_JS
from src.layouts.data_entry.form.layout import DEMOS, INLINE_LOGIN_JS, OTHER_CONTROLS_JS, PRICE_CONTROL_JS, REGISTER_WEBSITE_JS
from src.layouts.data_entry.form.lists import sortable_list, sortable_row


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_form_demos_render_and_show_parseable_code(locale):
    assert len(DEMOS) >= 37
    for demo in DEMOS:
        assert demo.layout_for(locale) is not None
        ast.parse(demo.python_source_for(locale))
        assert demo.title_for(locale)
        assert demo.description_for(locale)


def test_form_page_keeps_dash_field_watching_without_generic_state_examples():
    demos = {demo.id: demo for demo in DEMOS}
    assert "form-field-watch" in demos
    assert demos["form-field-watch"].title_for("zh-cn") == "字段值监听"
    assert demos["form-field-watch"].title_for("en-us") == "Watch field values"
    assert not {"form-global-state", "form-manual-data", "form-validate-only"} & demos.keys()


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_other_controls_fields_and_upload_contract(locale):
    demo = next(demo for demo in DEMOS if demo.id == "form-other-controls")
    props = demo.layout_for(locale).to_plotly_json()["props"]
    assert props["name"] == "validate_other"
    assert props["wrapperCol"] == {"span": 14}
    assert props["initialValues"] == {"input-number": 3, "checkbox-group": ["A", "B"], "rate": 3.5, "color-picker": None}
    fields = [item.to_plotly_json()["props"] for item in props["children"]]
    assert len(fields) == 14
    named = {field["name"]: field for field in fields if "name" in field}
    assert named["select"]["hasFeedback"] is True
    assert named["select-multiple"]["rules"][0]["type"] == "array"
    assert named["switch"]["valuePropName"] == "checked"
    assert named["radio-button"]["rules"][0]["required"] is True
    assert named["color-picker"]["rules"][0]["required"] is True
    upload = named["upload"]
    dragger = fields[11]["children"].to_plotly_json()["props"]
    for field in (upload, dragger):
        assert field["valuePropName"] == "fileList"
        assert field["getValueFromEvent"] == {"function": "form.normFile"}
        control = field["children"].to_plotly_json()["props"]
        assert control["beforeUpload"] == {"function": "form.keepFileLocal"}
        assert "action" not in control
    assert dragger["noStyle"] is True
    buttons = fields[-1]["children"].to_plotly_json()["props"]["children"]
    assert [button.to_plotly_json()["props"]["htmlType"] for button in buttons] == ["submit", "reset"]


def test_other_controls_upload_normalizer():
    script = (
        "global.window = {};\n"
        + OTHER_CONTROLS_JS
        + """
const assert = require('node:assert/strict');
const {normFile, keepFileLocal} = window.dashAntdFunctions.form;
const files = [{uid: 'one', name: 'example.png'}];
assert.equal(normFile(files), files);
assert.equal(normFile({fileList: files}), files);
assert.deepEqual(normFile(null), []);
assert.deepEqual(normFile({}), []);
assert.equal(keepFileLocal(), false);
"""
    )
    subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)  # noqa: S603, S607


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_scroll_to_error_demo_matches_public_example(locale):
    demo = next(demo for demo in DEMOS if demo.id == "form-scroll-to-error")
    props = demo.layout_for(locale).to_plotly_json()["props"]
    assert props["scrollToFirstError"] == {"behavior": "instant", "block": "end", "focus": True}
    assert props["style"] == {"paddingBlock": 32}
    assert props["wrapperCol"] == {"span": 14}
    assert props["name"] == "scroll_to_error"
    children = props["children"]
    assert children[1].to_plotly_json()["props"]["label"] is None
    actions = children[-1].to_plotly_json()["props"]
    assert actions["label"] is None
    buttons = actions["children"].to_plotly_json()["props"]["children"]
    assert [button.to_plotly_json()["props"]["htmlType"] for button in buttons] == ["submit", "reset"]
    fields = [item.to_plotly_json()["props"] for item in props["children"]][2:6]
    assert [item["name"] for item in fields] == ["username", "occupation", "motto", "bio"]
    assert fields[0]["rules"] == fields[3]["rules"] == [{"required": True}]
    assert fields[2]["children"].to_plotly_json()["props"]["rows"] == 4
    assert fields[3]["children"].to_plotly_json()["props"]["rows"] == 6
    app = Dash(__name__)
    exec(compile(demo.python_source_for(locale), "<scroll-to-error>", "exec"), {"app": app})  # noqa: S102
    assert "form-scroll-result.data" in app.callback_map


def test_scroll_to_bio_is_safe_before_mount_and_on_initial_call():
    script = (
        "global.window = {dash_clientside: {no_update: Symbol()}}; const scroll = "
        + SCROLL_TO_BIO_JS
        + """;
const assert = require('node:assert/strict');
let calls = [];
global.document = {getElementById: id => {
    assert.equal(id, 'scroll_to_error_bio');
    return {scrollIntoView: options => calls.push(options)};
}};
assert.equal(scroll(null), window.dash_clientside.no_update);
assert.equal(calls.length, 0);
scroll(1);
assert.deepEqual(calls, [{behavior: 'auto', block: 'nearest'}]);
document.getElementById = () => null;
assert.equal(scroll(2), window.dash_clientside.no_update);
"""
    )
    subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)  # noqa: S603, S607


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_dynamic_rule_layout_and_code(locale):
    demo = next(demo for demo in DEMOS if demo.id == "form-dynamic-rule")
    props = demo.layout_for(locale).to_plotly_json()["props"]
    assert props["name"] == "dynamic_rule"
    fields = [item.to_plotly_json()["props"] for item in props["children"]]
    assert [item["name"] for item in fields[:2]] == ["username", "nickname"]
    assert fields[0]["rules"][0]["required"] is True
    assert fields[1]["rules"][0]["required"] is False
    assert all(item["labelCol"] == {"span": 4} for item in fields)
    assert all(item["wrapperCol"] == {"span": 8, "offset": 4} for item in fields[2:])
    assert fields[2]["children"].__class__.__name__ == "Checkbox"
    assert fields[3]["children"].to_plotly_json()["props"]["htmlType"] == "submit"
    app = Dash(__name__)
    exec(compile(demo.python_source_for(locale), "<dynamic-rule>", "exec"), {"app": app})  # noqa: S102
    assert len(app.callback_map) == 1


def test_dynamic_rule_immediately_updates_errors_without_overwriting_value():
    script = (
        "const update = "
        + DYNAMIC_RULE_JS
        + """;
const assert = require('node:assert/strict');
for (const message of ['Please enter a nickname', '请输入昵称']) {
    for (const nickname of [null, undefined, '']) {
        const [rules, required, fields] = update(true, nickname, message);
        assert.deepEqual(rules, [{required: true, message}]);
        assert.equal(required, true);
        assert.deepEqual(fields, [{name: ['nickname'], errors: [message]}]);
    }
    assert.deepEqual(update(true, 'Nick', message)[2], [{name: ['nickname'], errors: []}]);
    assert.deepEqual(update(false, '', message), [
        [{required: false, message}], false, [{name: ['nickname'], errors: []}]
    ]);
}
"""
    )
    subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)  # noqa: S603, S607


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_advanced_search_layout_and_code(locale):
    demo = next(demo for demo in DEMOS if demo.id == "form-advanced-search")
    children = demo.layout_for(locale).to_plotly_json()["props"]["children"]
    form = children[1].to_plotly_json()["props"]
    assert form["name"] == "advanced_search"
    assert form["style"]["maxWidth"] == "none"
    cols = form["children"][0].to_plotly_json()["props"]["children"]
    assert len(cols) == 10
    for index, col in enumerate(cols):
        props = col.to_plotly_json()["props"]
        assert props["lg"] == 8
        field = props["children"].to_plotly_json()["props"]
        assert field["name"] == f"field-{index}"
        assert bool(field["rules"]) is (index < 6)
        if index >= 6:
            assert props["style"]["display"] == "none"
        if index % 3 == 1:
            assert field["initialValue"] == "1"
            assert field["children"].__class__.__name__ == "Select"
    controls = form["children"][1].to_plotly_json()["props"]["children"].to_plotly_json()["props"]["children"]
    assert controls[1].to_plotly_json()["props"]["htmlType"] == "reset"
    app = Dash(__name__)
    exec(compile(demo.python_source_for(locale), "<advanced-search>", "exec"), {"app": app})  # noqa: S102
    assert len(app.callback_map) == 1


def test_advanced_search_expansion_rules():
    script = (
        "const toggle = "
        + ADVANCED_SEARCH_JS
        + """;
const assert = require('node:assert/strict');
const messages = {input: 'Input something!', select: 'Select something!'};
for (const clicks of [null, 0, 2]) {
    const [styles, rules, rotate] = toggle(clicks, messages);
    assert.ok(styles.every(style => style.display === 'none'));
    assert.deepEqual(rules, [[], [], [], []]);
    assert.equal(rotate, 0);
}
const [styles, rules, rotate] = toggle(1, messages);
assert.ok(styles.every(style => style.display === 'block'));
assert.ok(rules.every(rule => rule[0].required));
assert.equal(rules[1][0].message, messages.select);
assert.equal(rules[0][0].message, messages.input);
assert.equal(rotate, 180);
"""
    )
    subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)  # noqa: S603, S607


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_registration_form_fields_and_nested_controls(locale):
    demo = next(demo for demo in DEMOS if demo.id == "form-register")
    props = demo.layout_for(locale).to_plotly_json()["props"]
    assert props["name"] == "register"
    assert props["scrollToFirstError"] is True
    assert props["initialValues"] == {
        "residence": ["zhejiang", "hangzhou", "xihu"],
        "phone": {"prefix": "86"},
        "donation": {"currency": "USD"},
    }
    fields = [item.to_plotly_json()["props"] for item in props["children"]]
    assert len(fields) == 13
    assert fields[1]["rules"][0]["required"] is True
    assert "min" not in fields[1]["rules"][0]
    assert fields[2]["dependencies"] == ["password"]
    assert fields[3]["rules"][0]["whitespace"] is True
    for index, parent, names in [(5, "phone", ["prefix", "phone"]), (6, "donation", ["amount", "currency"])]:
        compact = fields[index]["children"].to_plotly_json()["props"]
        assert compact["block"] is True
        children = [item.to_plotly_json()["props"] for item in compact["children"]]
        assert [item["name"] for item in children] == [[parent, name] for name in names]
        assert children[1 if parent == "phone" else 0]["rules"][0]["required"] is True
    assert fields[7]["children"].__class__.__name__ == "AutoComplete"
    intro = fields[8]["children"].to_plotly_json()["props"]
    assert intro["showCount"] and intro["maxLength"] == 100
    assert fields[11]["valuePropName"] == "checked"
    assert fields[-1]["wrapperCol"]["sm"] == {"span": 16, "offset": 8}
    app = Dash(__name__)
    exec(compile(demo.python_source_for(locale), "<registration>", "exec"), {"app": app})  # noqa: S102
    assert "form-register-website.options" in app.callback_map


def test_registration_website_suggestions():
    script = (
        "const suggest = "
        + REGISTER_WEBSITE_JS
        + """;
const assert = require('node:assert/strict');
const expected = ['.com', '.org', '.net'].map(domain => ({label: 'example' + domain, value: 'example' + domain}));
assert.deepEqual(suggest('example'), expected);
assert.deepEqual(suggest(''), []);
assert.deepEqual(suggest(null), []);
"""
    )
    subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)  # noqa: S603, S607


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_inline_login_keeps_button_beside_inputs(locale):
    demo = next(demo for demo in DEMOS if demo.id == "form-inline-login")
    props = demo.layout_for(locale).to_plotly_json()["props"]
    assert props["layout"] == "inline"
    assert props["style"]["flexWrap"] == "nowrap"
    fields = [field.to_plotly_json()["props"] for field in props["children"]]
    assert all(field["style"]["minWidth"] == 0 for field in fields[:2])
    assert fields[2]["style"]["flex"] == "0 0 auto"
    button = fields[2]["children"].to_plotly_json()["props"]
    assert button["disabled"] is True
    assert button["htmlType"] == "submit"
    app = Dash(__name__)
    exec(compile(demo.python_source_for(locale), "<inline-login>", "exec"), {"app": app})  # noqa: S102
    assert "form-inline-login-submit.disabled" in app.callback_map


def test_inline_login_button_requires_both_values():
    script = (
        "const disabled = "
        + INLINE_LOGIN_JS
        + """;
const assert = require('node:assert/strict');
for (const [user, password] of [[null, null], ['user', ''], ['', 'password'], [undefined, 'password']]) {
    assert.equal(disabled(user, password), true);
}
assert.equal(disabled('user', 'password'), false);
assert.equal(disabled('user', ''), true);
"""
    )
    subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)  # noqa: S603, S607


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_customized_price_control_is_inline_and_preserves_nested_values(locale):
    demo = next(demo for demo in DEMOS if demo.id == "form-customized-control")
    props = demo.layout_for(locale).to_plotly_json()["props"]
    assert props["layout"] == "inline"
    assert props["name"] == "customized_form_controls"
    assert props["initialValues"] == {"price": {"number": 0, "currency": "rmb"}}
    price = props["children"][0].to_plotly_json()["props"]
    amount, currency = [field.to_plotly_json()["props"] for field in price["children"]]
    assert amount["name"] == ["price", "number"]
    assert currency["name"] == ["price", "currency"]
    assert amount["noStyle"] and currency["noStyle"]
    assert "min" not in amount["children"].to_plotly_json()["props"]
    assert amount["rules"][0]["function"] == "form.priceRule"
    if locale == "en-us":
        assert amount["rules"][0]["options"]["message"] == "Price must be greater than zero!"


def test_customized_price_validator_accepts_only_positive_numbers():
    script = (
        "global.window = {};\n"
        + PRICE_CONTROL_JS
        + """
const assert = require('node:assert/strict');
const validate = window.dashAntdFunctions.form.priceRule(null, {message: 'Invalid price'}).validator;
(async () => {
    for (const value of [null, undefined, 0, -1, NaN, Infinity, '1']) {
        await assert.rejects(validate(null, value), /Invalid price/);
    }
    for (const value of [1, 100]) await validate(null, value);
})().catch(error => { console.error(error); process.exitCode = 1; });
"""
    )
    subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)  # noqa: S603, S607


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_mixed_form_layout_matches_public_demo(locale):
    demo = next(demo for demo in DEMOS if demo.id == "form-mixed-layout")
    children = demo.layout_for(locale).to_plotly_json()["props"]["children"]
    assert [child.__class__.__name__ for child in children] == ["Form", "Divider", "Form"]
    for form, expected in zip(children[::2], ["horizontal", "vertical"], strict=True):
        props = form.to_plotly_json()["props"]
        assert props["layout"] == expected
        fields = [item.to_plotly_json()["props"] for item in props["children"]]
        assert len(fields) == 3
        for field in fields:
            assert field["rules"] == [{"required": True}]
            assert field.get("layout", expected) == ("horizontal" if field["name"] == "horizontal" else "vertical")
            if field["name"] == "horizontal":
                assert field["labelCol"] == {"span": 4}
                assert field["wrapperCol"] == {"span": 20}


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_nested_messages_matches_public_demo(locale):
    demo = next(demo for demo in DEMOS if demo.id == "form-nested-messages")
    props = demo.layout_for(locale).to_plotly_json()["props"]
    assert props["name"] == "nest-messages"
    assert props["labelCol"] == {"span": 8}
    assert props["wrapperCol"] == {"span": 16}
    fields = [item.to_plotly_json()["props"] for item in props["children"]]
    assert [field["name"] for field in fields[:-1]] == [
        ["user", name] for name in ("name", "email", "age", "website", "introduction")
    ]
    assert fields[0]["rules"] == [{"required": True}]
    assert fields[1]["rules"] == [{"type": "email"}]
    assert fields[2]["rules"] == [{"type": "number", "min": 0, "max": 99}]
    assert fields[2]["children"].__class__.__name__ == "InputNumber"
    assert fields[4]["children"].__class__.__name__ == "TextAreaInput"
    assert all("messageVariables" not in field for field in fields)
    assert fields[-1]["children"].to_plotly_json()["props"]["htmlType"] == "submit"
    messages = props["validateMessages"]
    assert "${label}" in messages["required"]
    assert "${min}" in messages["number"]["range"]
    if locale == "en-us":
        assert messages["required"] == "${label} is required!"
        assert messages["types"]["number"] == "${label} is not a valid number!"
        assert messages["number"]["range"] == "${label} must be between ${min} and ${max}"


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_complex_control_matches_public_demo(locale):
    demo = next(demo for demo in DEMOS if demo.id == "form-complex-control")
    props = demo.layout_for(locale).to_plotly_json()["props"]
    assert props["name"] == "complex-form"
    assert props["labelCol"] == {"span": 8}
    assert props["wrapperCol"] == {"span": 16}
    fields = [item.to_plotly_json()["props"] for item in props["children"]]
    assert len(fields) == 4
    space = fields[0]["children"]
    assert space.__class__.__name__ == "Space"
    username, tooltip = space.to_plotly_json()["props"]["children"]
    username_props = username.to_plotly_json()["props"]
    assert username_props["noStyle"] is True
    assert username_props["name"] == "username"
    assert fields[0]["htmlFor"] == username_props["children"].to_plotly_json()["props"]["id"]
    assert tooltip.__class__.__name__ == "Tooltip"
    compact = fields[1]["children"]
    assert compact.__class__.__name__ == "CompactSpace"
    address = [item.to_plotly_json()["props"] for item in compact.to_plotly_json()["props"]["children"]]
    assert [item["name"] for item in address] == [["address", "province"], ["address", "street"]]
    assert all(item["noStyle"] and item["rules"][0]["required"] for item in address)
    options = address[0]["children"].to_plotly_json()["props"]["options"]
    assert [option["value"] for option in options] == ["Zhejiang", "Jiangsu"]
    birthday = [item.to_plotly_json()["props"] for item in fields[2]["children"]]
    assert [item["name"] for item in birthday] == ["year", "month"]
    assert all(item["rules"] == [{"required": True}] and not item.get("noStyle") for item in birthday)
    assert fields[2]["style"] == {"marginBottom": 0}
    assert fields[-1]["children"].to_plotly_json()["props"]["htmlType"] == "submit"
    if locale == "en-us":
        assert tooltip.to_plotly_json()["props"]["title"] == "Useful information"
        assert address[0]["rules"][0]["message"] == "Province is required"


def test_dynamic_list_callbacks_are_registered():
    app = Dash(__name__, suppress_callback_exceptions=True)
    form_lists.register_nested_callbacks(app)
    form_lists.register_sortable_callbacks(app)
    form_lists.register_complex_callbacks(app)
    outputs = app.callback_map
    assert any("form-users-list.children" in output for output in outputs)
    assert any("form-sortable-list.children" in output for output in outputs)
    assert any("form-complex-items.children" in output for output in outputs)


def test_complex_list_ids_are_stable_and_deleted_ids_are_not_reused():
    state = {"items": [{"id": 0, "subIds": [], "nextSubId": 0}], "nextId": 1}
    items, next_id = form_lists.edit_complex_items([dict(item) for item in state["items"]], 1, "form-complex-add")
    assert [item["id"] for item in items] == [0, 1]
    items, next_id = form_lists.edit_complex_items(items, next_id, {"type": "form-complex-add-sub", "index": 0})
    assert items[0]["subIds"] == [0]
    items, next_id = form_lists.edit_complex_items(items, next_id, {"type": "form-complex-remove", "index": 0})
    assert [item["id"] for item in items] == [1]
    items, next_id = form_lists.edit_complex_items(items, next_id, "form-complex-add")
    assert [item["id"] for item in items] == [1, 2]
    assert next_id == 3


def test_complex_list_preserves_values_when_adding_subitem(monkeypatch):
    app = Dash(__name__, suppress_callback_exceptions=True)
    form_lists.register_complex_callbacks(app)
    callback = next(
        value["callback"].__wrapped__ for key, value in app.callback_map.items() if "form-complex-items.children" in key
    )
    monkeypatch.setattr(form_lists, "ctx", SimpleNamespace(triggered_id={"type": "form-complex-add-sub", "index": 0}))
    state, rows = callback(
        0,
        [0],
        [1],
        [],
        {"items": [{"id": 0, "subIds": [0], "nextSubId": 1}], "nextId": 1},
        [{"index": 0}],
        ["Project"],
        [{"index": "0:0"}],
        ["Alpha"],
        ["Beta"],
    )
    assert state["items"][0]["subIds"] == [0, 1]
    card = rows[0]
    fields = card.children.children
    assert fields[0].children.value == "Project"
    sub_rows = fields[1].children.children
    assert sub_rows[0].children[0].value == "Alpha"
    assert sub_rows[0].children[1].value == "Beta"
    assert sub_rows[1].children[0].value == ""


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_dynamic_list_code_previews_register_without_docs_imports(locale):
    for demo_id in ("form-nested-list", "form-drag-sorting", "form-complex-list"):
        app = Dash(__name__, suppress_callback_exceptions=True)
        demo = next(item for item in DEMOS if item.id == demo_id)
        source = demo.python_source_for(locale)
        assert "from src." not in source
        namespace = {"app": app}
        exec(compile(source, f"<{demo_id}>", "exec"), namespace)  # noqa: S102 - verify displayed example.
        assert app.callback_map


def test_complex_list_output_matches_nested_values():
    app = Dash(__name__, suppress_callback_exceptions=True)
    form_lists.register_complex_callbacks(app)
    callback = next(value["callback"].__wrapped__ for key, value in app.callback_map.items() if "form-complex-output.code" in key)
    result = callback(
        {"items": [{"id": 2, "subIds": [4]}]},
        ["Project"],
        ["Alpha"],
        ["Beta"],
        [{"index": 2}],
        [{"index": "2:4"}],
    )
    assert json.loads(result) == {"items": [{"name": "Project", "list": [{"first": "Alpha", "second": "Beta"}]}]}


def test_sortable_form_reorders_immediately_without_docs_js_registry():
    script = (
        "global.window = {dash_clientside: {no_update: Symbol('no_update')}};\n"
        "const reorder = "
        + SORTABLE_REORDER_JS
        + ";\n"
        + "const assert = require('node:assert/strict');\n"
        + "const rows = [0, 1, 2].map(index => ({props: {id: `form-sortable-${index}`, "
        + "sortableId: `form-sortable-${index}`, index}}));\n"
        + "const updates = []; window.dash_clientside.set_props = (id, patch) => { updates.push([id, patch]); "
        + "const row = rows.find(row => row.props.id === id); row.props = {...row.props, ...patch}; };\n"
        + "const [items, , order] = reorder({type: 'dragEnd', source: {id: 'form-sortable-0', index: 2}, "
        + "target: {id: 'form-sortable-2'}}, rows, null);\n"
        + "assert.deepEqual(order.ids, ['form-sortable-1', 'form-sortable-2', 'form-sortable-0']);\n"
        + "assert.equal(items, window.dash_clientside.no_update);\n"
        + "assert.deepEqual(rows.map(row => row.props.index), [2, 0, 1]);\n"
        + "assert.equal(updates.length, 3);\n"
        + "const [up, , upOrder] = reorder({type: 'dragEnd', source: {id: 'form-sortable-0', index: 0}, "
        + "target: {id: 'form-sortable-0'}}, rows, order);\n"
        + "assert.deepEqual(upOrder.ids, rows.map(item => item.props.sortableId));\n"
        + "assert.equal(up, window.dash_clientside.no_update);\n"
        + "assert.deepEqual(rows.map(row => row.props.index), [0, 1, 2]);\n"
    )
    subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)  # noqa: S603, S607


def test_sortable_form_matches_handle_first_unframed_layout():
    layout = sortable_list()
    children = layout.to_plotly_json()["props"]["children"]
    provider = children[0]
    assert provider.to_plotly_json()["props"]["children"].to_plotly_json()["props"]["children"] == []
    assert children[3].to_plotly_json()["props"]["data"] == 0
    assert children[-1].__class__.__name__ == "Store"
    row = sortable_row(0, 0)
    row_props = row.to_plotly_json()["props"]
    assert row_props["id"] == row_props["sortableId"] == "form-sortable-0"
    assert "feedback" not in row_props
    assert row_props["publishState"] is False
    assert row_props["dropAnimation"] is None
    assert row_props["style"]["display"] == "flex"
    assert row_props["handleStyle"]["order"] == -1
    assert row_props["handleStyle"]["cursor"] == "move"
    content_props = row_props["children"].to_plotly_json()["props"]
    assert "border" not in content_props["style"]
    assert len(content_props["children"]) == 3


def test_sortable_form_add_remove_preserves_values_and_stable_ids(monkeypatch):
    app = Dash(__name__, suppress_callback_exceptions=True)
    form_lists.register_sortable_callbacks(app)
    callback = next(value["callback"].__wrapped__ for key, value in app.callback_map.items() if "form-sortable-next.data" in key)
    order = {"revision": 0, "ids": ["form-sortable-0", "form-sortable-1"]}
    field_ids = [{"index": 0}, {"index": 1}]
    monkeypatch.setattr(form_lists, "ctx", SimpleNamespace(triggered_id="form-sortable-add"))
    rows, order, next_id = callback(1, [0, 0], order, 2, field_ids, ["Alice", "Bob"], ["A", "B"])
    assert order == {"revision": 1, "ids": ["form-sortable-0", "form-sortable-1", "form-sortable-2"]}
    assert next_id == 3
    assert rows[0].children.children[0].value == "Alice"
    assert rows[1].children.children[1].value == "B"
    monkeypatch.setattr(form_lists, "ctx", SimpleNamespace(triggered_id={"type": "form-sortable-remove", "index": 1}))
    rows, order, next_id = callback(1, [0, 1, 0], order, 3, [*field_ids, {"index": 2}], ["Alice", "Bob", ""], ["A", "B", ""])
    assert order["ids"] == ["form-sortable-0", "form-sortable-2"]
    assert [row.sortableId for row in rows] == order["ids"]
    assert next_id == 3


@pytest.mark.parametrize("user_ids", [[0, 1, 2], [2, 0, 1], [1, 2, 0]])
def test_sortable_form_mount_and_reorder_do_not_delete_rows(monkeypatch, user_ids):
    app = Dash(__name__, suppress_callback_exceptions=True)
    form_lists.register_sortable_callbacks(app)
    callback = next(value["callback"].__wrapped__ for key, value in app.callback_map.items() if "form-sortable-next.data" in key)
    order = {"revision": 3, "ids": [f"form-sortable-{user_id}" for user_id in user_ids]}
    monkeypatch.setattr(form_lists, "ctx", SimpleNamespace(triggered_id={"type": "form-sortable-remove", "index": 2}))
    with pytest.raises(PreventUpdate):
        callback(3, [0, 0, 0], order, 3, [{"index": index} for index in user_ids], ["A"] * 3, ["B"] * 3)
    assert order["ids"] == [f"form-sortable-{user_id}" for user_id in user_ids]
