"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json
from inspect import getsource

from dash import ALL, Input, Output, State, ctx, no_update
from dash.exceptions import PreventUpdate

import dash_antd_components as dac

from ...utils.i18n import localize_component, normalize_locale
from .form_lists import register_complex_callbacks, register_nested_callbacks, register_sortable_callbacks
from .form_provider import register_provider_callbacks

DEPENDENCIES_SNAPSHOT_JS = """function (password2, password) {
    if (password2 === null || password2 === undefined) {
        return window.dash_clientside.no_update;
    }
    var values = {};
    if (password !== null && password !== undefined) {
        values.password = password;
    }
    values.password2 = password2;
    return JSON.stringify(values, null, 2);
}"""

FIELD_WATCH_JS = "function (value, locale) { return value || (locale === 'en-us' ? 'No username yet' : '尚未输入用户名'); }"

INLINE_LOGIN_JS = """function (username, password) {
    return !(typeof username === 'string' && username.length > 0 &&
             typeof password === 'string' && password.length > 0);
}"""

REGISTER_WEBSITE_JS = """function (value) {
    return value ? ['.com', '.org', '.net'].map(domain => ({label: value + domain, value: value + domain})) : [];
}"""

TIME_CONTROLS_JS = "function (values) { return JSON.stringify(values || {}, null, 2); }"

ADVANCED_SEARCH_JS = """function (clicks, messages) {
    const expanded = (clicks || 0) % 2 === 1;
    return [
        [6, 7, 8, 9].map(() => ({display: expanded ? 'block' : 'none'})),
        [6, 7, 8, 9].map(index => expanded
            ? [{required: true, message: index % 3 === 1 ? messages.select : messages.input}]
            : []),
        expanded ? 180 : 0
    ];
}"""

DYNAMIC_RULE_JS = """function (required, nickname, message) {
    const missing = nickname == null || nickname === '';
    return [
        [{required: Boolean(required), message: message}],
        Boolean(required),
        [{name: ['nickname'], errors: required && missing ? [message] : []}]
    ];
}"""

SCROLL_TO_BIO_JS = """function (clicks) {
    if (clicks) {
        const field = document.getElementById('scroll_to_error_bio');
        if (field) field.scrollIntoView({behavior: 'auto', block: 'nearest'});
    }
    return window.dash_clientside.no_update;
}"""

PRIME_VALIDATION_JS = """function (value, tip, error) {
    return value === 11 ? ["success", tip] : ["error", error];
}"""


def register_silent_validation(app):
    app.clientside_callback(
        "function (valid) { return !valid; }",
        Output("form-validate-only-submit", "disabled"),
        Input("form-validate-only-form", "valid"),
    )

    @app.callback(
        Output("form-validate-only-result", "code"),
        Input("form-validate-only-form", "n_submit"),
        State("form-validate-only-form", "values"),
        prevent_initial_call=True,
    )
    def show_silent_submission(_, values):
        return json.dumps(values, ensure_ascii=False)


def parent_fields_form(value, label):
    return dac.Form(
        dac.FormItem(dac.Input(id="form-parent-fields-input", value=value), name="username", label=label),
        id="form-parent-fields-form",
        initialValues={"username": value},
        fields=[{"name": ["username"], "value": value}],
    )


def register_parent_fields(app):
    @app.callback(
        Output("form-parent-fields-form", "fields"),
        Output("form-parent-fields-result", "code"),
        Input("form-parent-fields-form", "fields"),
        Input("form-parent-fields-fill", "n_clicks"),
    )
    def sync_parent_fields(fields, _):
        if ctx.triggered_id == "form-parent-fields-fill":
            fields = [{"name": ["username"], "value": "alice"}]
            update = fields
        else:
            update = no_update
        values = {".".join(map(str, field["name"])): field.get("value") for field in fields or []}
        return update, json.dumps(values, ensure_ascii=False, indent=2)


def register_prime_validation(app):
    app.clientside_callback(
        PRIME_VALIDATION_JS,
        Output("form-prime-field", "validateStatus"),
        Output("form-prime-field", "help"),
        Input("form-prime-number", "value"),
        State("form-prime-tip", "data"),
        State("form-prime-error", "data"),
    )


SILENT_VALIDATION_CALLBACK = getsource(register_silent_validation) + "\nregister_silent_validation(app)"
PARENT_FIELDS_CALLBACK = getsource(register_parent_fields) + "\nregister_parent_fields(app)"
MANUAL_VALIDATION_CALLBACK = (
    f"PRIME_VALIDATION_JS = {PRIME_VALIDATION_JS!r}\n\n"
    + getsource(register_prime_validation)
    + "\nregister_prime_validation(app)"
)


def credential_validation_feedback(username, password):
    if username and password:
        if username != "fac":
            return "error", None, "用户不存在！", None
        if password != "123456":  # noqa: S105 - public demonstration credentials, not authentication.
            return None, "error", None, "密码错误！"
        return None, "success", None, "密码正确！"
    return (
        None if username else "error",
        None if password else "error",
        None if username else "用户名不能为空！",
        None if password else "密码不能为空！",
    )


def passenger_rows(ids, values_by_id, messages):
    rows = []
    for position, passenger_id in enumerate(ids):
        children: list[dac.Input | dac.Icon] = [
            dac.Input(
                id={"type": "form-passenger-name", "index": passenger_id},
                value=values_by_id.get(passenger_id, ""),
                placeholder=messages["placeholder"],
                style={"width": "60%"},
            )
        ]
        if len(ids) > 1:
            children.append(
                dac.Icon(
                    id={"type": "form-passenger-remove", "index": passenger_id},
                    icon="minus-circle-outlined",
                    n_clicks=0,
                    className="form-passenger-remove text-[#999] hover:text-[#777]",
                    style={
                        "position": "relative",
                        "top": "var(--ant-margin-xxs, 4px)",
                        "marginInline": "var(--ant-margin-xs, 8px)",
                        "fontSize": 24,
                        "cursor": "pointer",
                    },
                    ariaLabel=messages["removeLabel"],
                )
            )
        rows.append(
            dac.FormItem(
                children,
                id={"type": "form-passenger-item", "index": passenger_id},
                label=messages["label"] if position == 0 else None,
                labelCol={"xs": {"span": 24}, "sm": {"span": 4}},
                wrapperCol={"xs": {"span": 24, "offset": 0}, "sm": {"span": 20, "offset": 0 if position == 0 else 4}},
                required=False,
            )
        )
    return rows


def passenger_validation(values, messages, show_required):
    invalid = [not isinstance(value, str) or not value.strip() for value in values]
    statuses = ["error" if show_required and missing else None for missing in invalid]
    help_messages = [messages["requiredMessage"] if status else None for status in statuses]
    list_errors = [messages["minimum"]] if len(values) < 2 else []
    return statuses, help_messages, list_errors, not any(invalid) and not list_errors


def register_passenger_callbacks(app):
    @app.callback(
        Output("form-passenger-state", "data"),
        Output("form-passenger-list", "children"),
        Input("form-passenger-add", "n_clicks"),
        Input("form-passenger-add-head", "n_clicks"),
        Input({"type": "form-passenger-remove", "index": ALL}, "n_clicks"),
        State("form-passenger-state", "data"),
        State({"type": "form-passenger-name", "index": ALL}, "id"),
        State({"type": "form-passenger-name", "index": ALL}, "value"),
        State("form-passenger-messages", "data"),
        prevent_initial_call=True,
    )
    def update_passengers(_add, _head, remove_clicks, state, input_ids, values, messages):
        ids = list(state["ids"])
        next_id = state["nextId"]
        values_by_id = {input_id["index"]: value for input_id, value in zip(input_ids, values, strict=True)}
        triggered = ctx.triggered_id
        if triggered in ("form-passenger-add", "form-passenger-add-head"):
            if triggered == "form-passenger-add-head":
                ids.insert(0, next_id)
                values_by_id[next_id] = messages["headValue"]
            else:
                ids.append(next_id)
            next_id += 1
        elif isinstance(triggered, dict) and any(remove_clicks) and len(ids) > 1:
            ids.remove(triggered["index"])
        else:
            raise PreventUpdate
        return {"ids": ids, "nextId": next_id}, passenger_rows(ids, values_by_id, messages)

    @app.callback(
        Output("form-passenger-errors", "errors"),
        Output({"type": "form-passenger-item", "index": ALL}, "validateStatus"),
        Output({"type": "form-passenger-item", "index": ALL}, "help"),
        Output("form-passenger-output", "code"),
        Input("form-passenger-form", "n_submit"),
        Input("form-passenger-state", "data"),
        Input({"type": "form-passenger-name", "index": ALL}, "value"),
        State("form-passenger-messages", "data"),
        prevent_initial_call=True,
    )
    def validate_passengers(clicks, _state, values, messages):
        statuses, help_messages, errors, valid = passenger_validation(values, messages, bool(clicks))
        output = (
            json.dumps({"names": values}, ensure_ascii=False, indent=2)
            if ctx.triggered_id == "form-passenger-form" and valid
            else no_update
        )
        return errors, statuses, help_messages, output


def layout():
    return dac.Form(
        [
            dac.FormItem(
                dac.RadioGroup(
                    [
                        dac.RadioButton("水平", value="horizontal"),
                        dac.RadioButton("垂直", value="vertical"),
                        dac.RadioButton("行内", value="inline"),
                    ],
                    id="form-layout-control",
                    value="horizontal",
                ),
                label="表单布局",
                name="layout",
            ),
            dac.FormItem(dac.Input(placeholder="请输入内容"), label="字段 A"),
            dac.FormItem(dac.Input(placeholder="请输入内容"), label="字段 B"),
            dac.FormItem(dac.Button("提交", type="primary")),
        ],
        id="form-layout-demo",
        layout="horizontal",
        initialValues={"layout": "horizontal"},
        style={"maxWidth": 600},
    )


def disabled():
    return dac.Flex(
        [
            dac.Checkbox("禁用表单", id="form-disabled-control", checked=True),
            dac.Form(
                [
                    dac.FormItem(dac.Input(), label="输入框"),
                    dac.FormItem(
                        dac.Select(options=[{"label": "示例", "value": "demo"}]),
                        label="选择器",
                    ),
                    dac.FormItem(dac.DatePicker(), label="日期选择"),
                    dac.FormItem(dac.Switch(), label="开关", valuePropName="checked"),
                    dac.FormItem(dac.Slider(), label="滑动输入"),
                    dac.FormItem(dac.Rate(), label="评分"),
                    dac.FormItem(dac.Button("按钮"), label="按钮"),
                ],
                id="form-disabled-demo",
                disabled=True,
                labelCol={"span": 5},
                wrapperCol={"span": 15},
                style={"maxWidth": 600},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def register_callbacks(app):  # noqa: C901
    register_silent_validation(app)
    register_parent_fields(app)
    register_prime_validation(app)
    register_passenger_callbacks(app)
    register_nested_callbacks(app)
    register_sortable_callbacks(app)
    register_complex_callbacks(app)
    app.clientside_callback(
        TIME_CONTROLS_JS,
        Output("form-normalize-result", "code"),
        Input("form-value-props-form", "values"),
    )
    app.clientside_callback(
        TIME_CONTROLS_JS,
        Output("form-time-result", "code"),
        Input("form-time-controls-form", "values"),
    )

    app.clientside_callback(
        SCROLL_TO_BIO_JS,
        Output("form-scroll-result", "data"),
        Input("form-scroll-to-bio", "n_clicks"),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        ADVANCED_SEARCH_JS,
        Output({"type": "form-search-extra-col", "index": ALL}, "style"),
        Output({"type": "form-search-extra-item", "index": ALL}, "rules"),
        Output("form-search-expand-icon", "rotate"),
        Input("form-search-expand", "n_clicks"),
        State("form-search-messages", "data"),
    )

    app.clientside_callback(
        REGISTER_WEBSITE_JS,
        Output("form-register-website", "options"),
        Input("form-register-website", "value"),
    )

    app.clientside_callback(
        INLINE_LOGIN_JS,
        Output("form-inline-login-submit", "disabled"),
        Input("form-inline-login-username", "value"),
        Input("form-inline-login-password", "value"),
    )

    app.clientside_callback(
        FIELD_WATCH_JS,
        Output("form-watch-output", "children"),
        Input("form-watch-username", "value"),
        State("locale", "data"),
    )

    @app.callback(
        Output("form-methods-form", "fields"),
        Output("form-methods-custom", "children"),
        Input("form-methods-gender", "value"),
        Input("form-methods-reset", "n_clicks"),
        Input("form-methods-fill", "n_clicks"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def update_form_methods(gender, _reset, _fill, locale):
        if ctx.triggered_id == "form-methods-reset":
            return [{"name": ["note"], "value": None}, {"name": ["gender"], "value": None}], []
        if ctx.triggered_id == "form-methods-fill":
            return [{"name": ["note"], "value": "Hello world!"}, {"name": ["gender"], "value": "male"}], []
        note = {"male": "Hi, man!", "female": "Hi, lady!", "other": "Hi there!"}.get(gender)
        fields = [{"name": ["note"], "value": note}]
        if gender != "other":
            return fields, []
        return fields, dac.FormItem(
            dac.Input(),
            label=localize_component("自定义性别", normalize_locale(locale)),
            name="customizeGender",
            rules=[{"required": True}],
        )

    app.clientside_callback(
        DYNAMIC_RULE_JS,
        Output("form-dynamic-rule-item", "rules"),
        Output("form-dynamic-rule-item", "required"),
        Output("form-dynamic-rule-form", "fields"),
        Input("form-dynamic-rule-toggle", "checked"),
        State("form-dynamic-rule-nickname", "value"),
        State("form-dynamic-rule-nickname", "placeholder"),
    )

    @app.callback(
        Output("form-modal-dialog", "open"),
        Input("form-modal-open", "n_clicks"),
        Input("form-modal-form", "n_submit"),
        prevent_initial_call=True,
    )
    def set_form_modal_open(_open, _submit):
        if ctx.triggered_id == "form-modal-open":
            return True
        if ctx.triggered_id == "form-modal-form":
            return False
        raise PreventUpdate

    app.clientside_callback(
        DEPENDENCIES_SNAPSHOT_JS,
        Output("form-dependencies-values", "children"),
        Input("form-dependencies-password2", "value"),
        State("form-dependencies-password", "value"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("form-callback-validation-username-item", "validateStatus"),
        Output("form-callback-validation-password-item", "validateStatus"),
        Output("form-callback-validation-username-item", "help"),
        Output("form-callback-validation-password-item", "help"),
        Input("form-callback-validation-submit", "n_clicks"),
        State("form-callback-validation-username", "value"),
        State("form-callback-validation-password", "value"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def validate_credentials(_clicks, username, password, locale):
        username_status, password_status, username_help, password_help = credential_validation_feedback(username, password)
        locale = normalize_locale(locale)
        return (
            username_status,
            password_status,
            localize_component(username_help, locale),
            localize_component(password_help, locale),
        )

    @app.callback(
        Output("form-basic-output", "code"),
        inputs={
            "n_submit": Input("form-basic", "n_submit"),
            "n_finish_failed": Input("form-basic", "n_finish_failed"),
            "values": State("form-basic", "values"),
            "error_fields": State("form-basic", "errorFields"),
        },
    )
    def show_form_result(n_submit, n_finish_failed, values, error_fields):
        return json.dumps(
            {
                "n_submit": n_submit,
                "n_finish_failed": n_finish_failed,
                "values": values,
                "errorFields": error_fields,
            },
            ensure_ascii=False,
            indent=2,
        )

    @app.callback(
        Output("form-layout-demo", "layout"),
        Output("form-layout-demo", "style"),
        Input("form-layout-control", "value"),
    )
    def change_form_layout(layout):
        return layout, {"maxWidth": "none" if layout == "inline" else 600}

    @app.callback(Output("form-disabled-demo", "disabled"), Input("form-disabled-control", "checked"))
    def set_form_disabled(disabled):
        return bool(disabled)

    @app.callback(Output("form-variant-demo", "variant"), Input("form-variant-control", "value"))
    def set_form_variant(variant):
        return variant

    @app.callback(Output("form-required-demo", "requiredMark"), Input("form-required-control", "value"))
    def set_required_mark(value):
        return False if value == "hidden" else ("optional" if value == "optional" else True)

    @app.callback(Output("form-size-demo", "size"), Input("form-size-control", "value"))
    def set_form_size(size):
        return size

    register_provider_callbacks(app)
