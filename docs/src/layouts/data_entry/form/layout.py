from __future__ import annotations

from inspect import getsource
from textwrap import dedent, indent

from dash import dcc, html

import dash_antd_components as dac

from ....callbacks.data_entry.form import (
    ADVANCED_SEARCH_JS,
    DEPENDENCIES_SNAPSHOT_JS,
    DYNAMIC_RULE_JS,
    FIELD_WATCH_JS,
    INLINE_LOGIN_JS,
    MANUAL_VALIDATION_CALLBACK,
    PARENT_FIELDS_CALLBACK,
    REGISTER_WEBSITE_JS,
    SCROLL_TO_BIO_JS,
    SILENT_VALIDATION_CALLBACK,
    TIME_CONTROLS_JS,
    parent_fields_form,
    passenger_rows,
    passenger_validation,
    register_passenger_callbacks,
)
from ....callbacks.data_entry.form_lists import (
    SORTABLE_REORDER_JS,
    edit_complex_items,
    register_complex_callbacks,
    register_nested_callbacks,
    register_sortable_callbacks,
)
from ....callbacks.data_entry.form_provider import register_provider_callbacks
from ...spec import DemoSpec
from .additional import (
    complex_control,
    customized_control,
    login,
    nested_messages,
    other_controls,
    path_prefix,
    register,
    scroll_to_error,
    static_validation,
    time_controls,
    validate_trigger,
    value_props_normalize,
    warning_only,
)
from .interactive import (
    advanced_search,
    dynamic_rule,
    field_watch,
    form_in_modal,
    form_methods,
)
from .lists import complex_list, nested_list, sortable_list, user_row


def basic():
    return dac.Flex(
        [
            dac.Form(
                [
                    dac.FormItem(
                        dac.Input(placeholder="请输入用户名"),
                        label="用户名",
                        name="username",
                        rules=[{"required": True, "message": "请输入用户名！"}],
                    ),
                    dac.FormItem(
                        dac.PasswordInput(placeholder="请输入密码"),
                        label="密码",
                        name="password",
                        rules=[{"required": True, "message": "请输入密码！"}],
                    ),
                    dac.FormItem(
                        dac.Checkbox("记住我"),
                        name="remember",
                        valuePropName="checked",
                        label=None,
                    ),
                    dac.FormItem(
                        dac.Button("提交", type="primary", htmlType="submit"),
                        label=None,
                    ),
                ],
                id="form-basic",
                name="basic",
                labelCol={"span": 8},
                wrapperCol={"span": 16},
                initialValues={"remember": True},
                autoComplete="off",
                style={"maxWidth": 600},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "等待提交",
                            id="form-basic-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
    )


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


def mixed_layout():
    return html.Div(
        [
            dac.Form(
                [
                    dac.FormItem(
                        dac.Input(),
                        label="水平",
                        name="horizontal",
                        rules=[{"required": True}],
                        labelCol={"span": 4},
                        wrapperCol={"span": 20},
                    ),
                    dac.FormItem(
                        dac.Input(),
                        label="垂直",
                        name="vertical",
                        layout="vertical",
                        rules=[{"required": True}],
                    ),
                    dac.FormItem(
                        dac.Input(),
                        label="垂直 2",
                        name="vertical2",
                        layout="vertical",
                        rules=[{"required": True}],
                    ),
                ],
                name="layout-multiple-horizontal",
                layout="horizontal",
            ),
            dac.Divider(),
            dac.Form(
                [
                    dac.FormItem(
                        dac.Input(),
                        label="垂直",
                        name="vertical",
                        rules=[{"required": True}],
                    ),
                    dac.FormItem(
                        dac.Input(),
                        label="垂直 2",
                        name="vertical2",
                        rules=[{"required": True}],
                    ),
                    dac.FormItem(
                        dac.Input(),
                        label="水平",
                        name="horizontal",
                        layout="horizontal",
                        rules=[{"required": True}],
                        labelCol={"span": 4},
                        wrapperCol={"span": 20},
                    ),
                ],
                name="layout-multiple-vertical",
                layout="vertical",
            ),
        ],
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


def variants():
    variants_ = ["outlined", "filled", "borderless", "underlined"]
    return dac.Flex(
        [
            dac.Segmented(
                id="form-variant-control",
                options=variants_,
                value="filled",
                style={"width": "fit-content"},
            ),
            dac.Form(
                [
                    dac.FormItem(
                        dac.Input(placeholder="请输入内容"),
                        label="输入框",
                        name="input",
                        rules=[{"required": True, "message": "请输入内容！"}],
                    ),
                    dac.FormItem(
                        dac.InputNumber(style={"width": "100%"}),
                        label="数字输入",
                        name="number",
                    ),
                    dac.FormItem(
                        dac.Select(options=[{"label": "示例", "value": "demo"}]),
                        label="选择器",
                        name="select",
                    ),
                    dac.FormItem(dac.DatePicker(), label="日期选择", name="date"),
                ],
                id="form-variant-demo",
                variant="filled",
                labelCol={"span": 6},
                wrapperCol={"span": 14},
                style={"maxWidth": 600},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def required_marks():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="form-required-control",
                options=[
                    {"label": "默认", "value": "required"},
                    {"label": "可选标记", "value": "optional"},
                    {"label": "隐藏", "value": "hidden"},
                ],
                value="optional",
                optionType="button",
                buttonStyle="solid",
                style={"width": "fit-content"},
            ),
            dac.Form(
                [
                    dac.FormItem(
                        dac.Input(placeholder="请输入内容"),
                        label="字段 A",
                        required=True,
                        tooltip="这是一个必填字段",
                    ),
                    dac.FormItem(
                        dac.Input(placeholder="请输入内容"),
                        label="字段 B",
                        tooltip="字段说明",
                    ),
                    dac.FormItem(dac.Button("提交", type="primary")),
                ],
                id="form-required-demo",
                layout="vertical",
                requiredMark="optional",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def sizes():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="form-size-control",
                options=[
                    {"label": "小", "value": "small"},
                    {"label": "中", "value": "medium"},
                    {"label": "大", "value": "large"},
                ],
                value="medium",
                optionType="button",
                style={"width": "fit-content"},
            ),
            dac.Form(
                [
                    dac.FormItem(dac.Input(), label="输入框"),
                    dac.FormItem(
                        dac.Select(options=[{"label": "示例", "value": "demo"}]),
                        label="选择器",
                    ),
                    dac.FormItem(dac.DatePicker(), label="日期选择"),
                    dac.FormItem(dac.InputNumber(), label="数字输入"),
                    dac.FormItem(dac.Switch(), label="开关", valuePropName="checked"),
                    dac.FormItem(dac.Button("按钮"), label="按钮"),
                ],
                id="form-size-demo",
                size="medium",
                labelCol={"span": 5},
                wrapperCol={"span": 14},
                style={"maxWidth": 600},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def label_wrap():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(),
                label="普通标签",
                name="username",
                rules=[{"required": True}],
            ),
            dac.FormItem(
                dac.Input(),
                label="这是一个非常非常长的标签文本",
                name="password",
                rules=[{"required": True}],
            ),
            dac.FormItem(
                dac.Input(),
                label="这是一个非常非常长的标签文本",
                name="password2",
            ),
            dac.FormItem(dac.Button("提交", type="primary", htmlType="submit"), label=" "),
        ],
        name="wrap",
        labelCol={"flex": "110px"},
        labelAlign="left",
        labelWrap=True,
        wrapperCol={"flex": 1},
        colon=False,
        style={"maxWidth": 600},
    )


def validation():
    return dac.Form(
        [
            dac.Alert(title="继续输入字符以观察不同的校验时机", type="info", showIcon=True),
            dac.FormItem(
                dac.Input(placeholder="失焦后校验"),
                hasFeedback=True,
                label="字段 A",
                name="field_a",
                validateTrigger="onBlur",
                rules=[{"max": 3, "message": "最多输入 3 个字符"}],
            ),
            dac.FormItem(
                dac.Input(placeholder="停止输入 1 秒后校验"),
                hasFeedback=True,
                label="字段 B",
                name="field_b",
                validateDebounce=1000,
                rules=[{"max": 3, "message": "最多输入 3 个字符"}],
            ),
            dac.FormItem(
                dac.Input(placeholder="按顺序停止在首个失败规则"),
                hasFeedback=True,
                label="字段 C",
                name="field_c",
                validateFirst=True,
                rules=[
                    {"max": 6, "message": "最多输入 6 个字符"},
                    {"max": 3, "message": "继续输入以超过 6 个字符"},
                ],
            ),
            dac.FormItem(
                dac.Input(placeholder="警告不会阻止提交"),
                label="URL",
                name="url",
                rules=[
                    {"required": True},
                    {"type": "url", "warningOnly": True},
                    {"type": "string", "min": 6},
                ],
            ),
            dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
        ],
        layout="vertical",
        autoComplete="off",
        style={"maxWidth": 600},
    )


def validate_messages():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(placeholder="请输入用户名"),
                label="用户名",
                name="username",
                rules=[{"required": True}],
            ),
            dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
        ],
        layout="vertical",
        validateMessages={"required": "'${name}' 是必选字段"},
        style={"maxWidth": 600},
    )


def dependencies():
    return dac.Form(
        [
            dac.Alert(
                title="先修改确认密码，再修改密码，观察依赖字段的校验反馈",
                type="info",
                showIcon=True,
            ),
            dac.FormItem(
                dac.Input(id="form-dependencies-password"),
                label="密码",
                name="password",
                rules=[{"required": True}],
            ),
            dac.FormItem(
                dac.Input(id="form-dependencies-password2"),
                label="确认密码",
                name="password2",
                dependencies=["password"],
                rules=[
                    {"required": True},
                    {"function": "form.confirmPasswordRule", "options": {"message": "两次输入的密码不一致！"}},
                ],
            ),
            dac.FormItem(
                dac.Typography(
                    [
                        dac.Paragraph("仅在 password2 更新时显示表单值："),
                        html.Pre("{}", id="form-dependencies-values"),
                    ],
                ),
                noStyle=True,
            ),
        ],
        id="form-dependencies",
        name="dependenciesDemo",
        layout="vertical",
        autoComplete="off",
        style={"maxWidth": 600},
    )


def callback_validation():
    return dac.Flex(
        [
            dac.Alert(
                title="示例用户名：dac，密码：123456。可以故意输入错误的用户名或密码，观察不同的校验反馈。",
                type="info",
                showIcon=True,
            ),
            dac.Form(
                [
                    dac.FormItem(
                        dac.Input(id="form-callback-validation-username"),
                        id="form-callback-validation-username-item",
                        label="用户名",
                        hasFeedback=True,
                    ),
                    dac.FormItem(
                        dac.PasswordInput(id="form-callback-validation-password"),
                        id="form-callback-validation-password-item",
                        label="密码",
                        hasFeedback=True,
                    ),
                    dac.FormItem(dac.Button("登录", id="form-callback-validation-submit", type="primary")),
                ],
                layout="vertical",
                autoComplete="off",
            ),
        ],
        vertical=True,
        gap="middle",
        style={"maxWidth": 400},
    )


def normalize():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(placeholder="输入内容会转换为大写"),
                label="代码",
                name="code",
                normalize={"function": "form.upperCase"},
            ),
            dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
        ],
        layout="vertical",
        style={"maxWidth": 600},
    )


def silent_validation():
    return dac.Flex(
        [
            dac.Form(
                [
                    dac.FormItem(dac.Input(id="form-validate-only-name"), name="name", label="姓名", rules=[{"required": True}]),
                    dac.FormItem(
                        dac.InputNumber(id="form-validate-only-age"),
                        name="age",
                        label="年龄",
                        rules=[{"required": True, "type": "number", "min": 1}],
                    ),
                    dac.FormItem(
                        dac.Space(
                            [
                                dac.Button(
                                    "提交", id="form-validate-only-submit", type="primary", htmlType="submit", disabled=True
                                ),
                                dac.Button("重置", htmlType="reset"),
                            ]
                        )
                    ),
                ],
                id="form-validate-only-form",
                layout="vertical",
                validateOnly=True,
                valid=False,
                validateTrigger=[],
            ),
            dac.Highlight("{}", id="form-validate-only-result", language="json"),
        ],
        vertical=True,
        gap="small",
    )


def parent_fields():
    label = "用户名"
    return dac.Flex(
        [
            parent_fields_form("bob", label),
            dac.Button("从上层填充", id="form-parent-fields-fill", style={"alignSelf": "flex-start"}),
            dac.Highlight('{"username": "bob"}', id="form-parent-fields-result", language="json"),
        ],
        vertical=True,
        gap="small",
    )


def manual_validation():
    tip = "质数是大于 1 且只有 1 和自身两个正因数的自然数。"
    error = "8 到 12 之间的质数是 11。"
    return dac.Form(
        [
            dcc.Store(id="form-prime-tip", data=tip),
            dcc.Store(id="form-prime-error", data=error),
            dac.FormItem(
                dac.InputNumber(id="form-prime-number", min=8, max=12, value=11),
                id="form-prime-field",
                label="8 到 12 之间的质数",
                validateStatus="success",
                help=tip,
                hasFeedback=True,
            ),
        ],
        layout="vertical",
    )


def custom_status():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(placeholder="校验中"),
                label="校验中",
                hasFeedback=True,
                validateStatus="validating",
                help="正在校验用户名...",
            ),
            dac.FormItem(
                dac.Input(value="ant.design"),
                label="成功",
                hasFeedback=True,
                validateStatus="success",
            ),
            dac.FormItem(
                dac.Input(value="warning"),
                label="警告",
                hasFeedback=True,
                validateStatus="warning",
                help="这是一条警告信息",
            ),
            dac.FormItem(
                dac.Input(value="error"),
                label="错误",
                hasFeedback=True,
                validateStatus="error",
                help="这是一条错误信息",
            ),
        ],
        labelCol={"span": 5},
        wrapperCol={"span": 15},
        style={"maxWidth": 600},
    )


def dynamic_list():
    return dac.Flex(
        [
            dcc.Store(id="form-passenger-state", data={"ids": [], "nextId": 0}),
            dcc.Store(
                id="form-passenger-messages",
                data={
                    "label": "乘客",
                    "placeholder": "乘客姓名",
                    "requiredMessage": "请填写乘客姓名或删除此项。",
                    "headValue": "首位乘客",
                    "removeLabel": "删除",
                    "minimum": "至少需要两位乘客",
                },
            ),
            dac.Form(
                [
                    html.Div(id="form-passenger-list", children=[]),
                    dac.FormItem(
                        [
                            dac.Button(
                                "添加乘客",
                                id="form-passenger-add",
                                icon=dac.Icon(icon="plus-outlined"),
                                type="dashed",
                                style={"width": "60%"},
                            ),
                            dac.Button(
                                "在头部添加乘客",
                                id="form-passenger-add-head",
                                icon=dac.Icon(icon="plus-outlined"),
                                type="dashed",
                                style={"width": "60%", "marginTop": 20},
                            ),
                            dac.FormErrorList(id="form-passenger-errors", errors=[]),
                        ]
                    ),
                    dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
                ],
                id="form-passenger-form",
                name="dynamic_form_item",
                wrapperCol={"xs": {"span": 24, "offset": 0}, "sm": {"span": 20, "offset": 4}},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight("等待表单提交", id="form-passenger-output", language="json", copyable=False),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="middle",
        style={"maxWidth": 600},
    )


def provider():
    return dac.Flex(
        [
            dac.FormProvider(
                [
                    dac.Form(
                        [
                            dac.FormItem(
                                dac.Input(),
                                label="分组名称",
                                name="group",
                                rules=[{"required": True}],
                            ),
                            dac.FormItem(name="users", noStyle=True),
                            dac.FormItem(
                                html.Div(
                                    dac.Text(
                                        ["( ", dac.Icon(icon="smile-outlined"), " 暂无用户。 )"],
                                        type="secondary",
                                        className="ant-form-text",
                                    ),
                                    id="form-provider-user-list",
                                ),
                                label="用户列表",
                            ),
                            dac.FormItem(
                                [
                                    dac.Button("提交", type="primary", htmlType="submit"),
                                    dac.Button("添加用户", id="form-provider-add", style={"margin": "0 8px"}),
                                ],
                                wrapperCol={"offset": 8, "span": 16},
                            ),
                        ],
                        id="form-provider-basic",
                        name="basicForm",
                        initialValues={"users": []},
                        labelCol={"span": 8},
                        wrapperCol={"span": 16},
                        style={"maxWidth": 600},
                    ),
                    dac.Modal(
                        dac.Form(
                            [
                                dac.FormItem(dac.Input(), name="name", label="用户名", rules=[{"required": True}]),
                                dac.FormItem(dac.InputNumber(), name="age", label="用户年龄", rules=[{"required": True}]),
                            ],
                            id="form-provider-user",
                            name="userForm",
                            layout="vertical",
                        ),
                        id="form-provider-modal",
                        title="添加用户",
                        open=False,
                        forceRender=True,
                        okButtonProps={"htmlType": "submit", "form": "form-provider-user"},
                    ),
                ],
                id="form-provider-demo",
            ),
            dcc.Store(id="form-provider-users", data=[]),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "等待表单事件",
                            id="form-provider-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def inline_login():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(id="form-inline-login-username", prefix=dac.Icon(icon="user-outlined"), placeholder="用户名"),
                name="username",
                rules=[{"required": True, "message": "请输入用户名！"}],
                style={"flex": "1 1 0", "minWidth": 0, "marginInlineEnd": 0},
            ),
            dac.FormItem(
                dac.Input(
                    id="form-inline-login-password",
                    prefix=dac.Icon(icon="lock-outlined"),
                    placeholder="密码",
                    type="password",
                ),
                name="password",
                rules=[{"required": True, "message": "请输入密码！"}],
                style={"flex": "1 1 0", "minWidth": 0, "marginInlineEnd": 0},
            ),
            dac.FormItem(
                dac.Button("登录", id="form-inline-login-submit", type="primary", htmlType="submit", disabled=True),
                style={"flex": "0 0 auto", "marginInlineEnd": 0},
            ),
        ],
        name="horizontal_login",
        layout="inline",
        autoComplete="off",
        style={"flexWrap": "nowrap", "gap": 8, "width": "100%", "maxWidth": 600},
    )


def semantic_style():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(placeholder="自定义语义样式"),
                label="字段",
                extra="extra 语义区域",
                help="help 语义区域",
                validateStatus="success",
            ),
            dac.FormItem(dac.Button("提交", type="primary")),
        ],
        classNames={"root": "form-semantic-root"},
        styles={
            "root": {
                "border": "2px dashed var(--ant-color-border)",
                "borderRadius": "var(--ant-border-radius)",
                "padding": 16,
            },
            "label": {"fontWeight": 600},
            "extra": {"color": "var(--ant-color-text-secondary)"},
        },
        style={"maxWidth": 600},
    )


OTHER_CONTROLS_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.form = dacfuncs.form || {};
dacfuncs.form.normFile = function (event) {
    return Array.isArray(event) ? event : (event && event.fileList) || [];
};
// Keep this standalone demo local; configure action for a real upload service.
dacfuncs.form.keepFileLocal = function () { return false; };
"""

PRICE_CONTROL_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.form = dacfuncs.form || {};
dacfuncs.form.priceRule = function (_, options) {
    return {
        validator: function (_, value) {
            return typeof value === "number" && Number.isFinite(value) && value > 0
                ? Promise.resolve()
                : Promise.reject(new Error(options.message));
        }
    };
};
"""

FORM_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.form = dacfuncs.form || {};

dacfuncs.form.confirmPasswordRule = function (form, options) {
    return {
        validator: function (_, value) {
            if (!value || form.getFieldValue("password") === value) {
                return Promise.resolve();
            }
            return Promise.reject(new Error(options.message));
        }
    };
};

dacfuncs.form.agreementRule = function (_, options) {
    return {
        validator: function (_, value) {
            return value ? Promise.resolve() : Promise.reject(new Error(options.message));
        }
    };
};

dacfuncs.form.upperCase = function (value) {
    return typeof value === "string" ? value.toUpperCase() : value;
};

dacfuncs.form.timestampValueProps = function (value) {
    if (value == null || value === "") return { value: null };
    const date = new Date(Number(value));
    if (!Number.isFinite(date.getTime())) return { value: null };
    const pad = number => String(number).padStart(2, "0");
    return { value: `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}` };
};

dacfuncs.form.dateTimestamp = function (value) {
    if (value == null || value === "") return null;
    // Dash DatePicker emits a date string; use local midnight, just like dayjs(value).
    const timestamp = new Date(`${value}T00:00:00`).getTime();
    return Number.isFinite(timestamp) ? String(timestamp) : null;
};

"""

DEPENDENCIES_CALLBACK = f'''
app.clientside_callback(
    """
{indent(DEPENDENCIES_SNAPSHOT_JS, "    ")}
    """,
    Output("form-dependencies-values", "children"),
    Input("form-dependencies-password2", "value"),
    State("form-dependencies-password", "value"),
    prevent_initial_call=True,
)
'''

CALLBACK_VALIDATION_CALLBACK = """
@app.callback(
    Output("form-callback-validation-username-item", "validateStatus"),
    Output("form-callback-validation-password-item", "validateStatus"),
    Output("form-callback-validation-username-item", "help"),
    Output("form-callback-validation-password-item", "help"),
    Input("form-callback-validation-submit", "n_clicks"),
    State("form-callback-validation-username", "value"),
    State("form-callback-validation-password", "value"),
    prevent_initial_call=True,
)
def validate_credentials(_clicks, username, password):
    if username and password:
        if username != "fac":
            return "error", None, "用户不存在！", None
        if password != "123456":
            return None, "error", None, "密码错误！"
        return None, "success", None, "密码正确！"
    return (
        None if username else "error",
        None if password else "error",
        None if username else "用户名不能为空！",
        None if password else "密码不能为空！",
    )
"""

DYNAMIC_LIST_CALLBACK = "\n\n".join(
    [
        getsource(passenger_rows),
        getsource(passenger_validation),
        dedent("\n".join(getsource(register_passenger_callbacks).splitlines()[1:])),
    ]
)

FIELD_WATCH_CALLBACK = f'''app.clientside_callback(
    "{FIELD_WATCH_JS}",
    Output("form-watch-output", "children"),
    Input("form-watch-username", "value"),
    State("locale", "data"),
)'''

DYNAMIC_RULE_CALLBACK = (
    'app.clientside_callback(\n    """'
    + DYNAMIC_RULE_JS
    + '''""",
    Output("form-dynamic-rule-item", "rules"),
    Output("form-dynamic-rule-item", "required"),
    Output("form-dynamic-rule-form", "fields"),
    Input("form-dynamic-rule-toggle", "checked"),
    State("form-dynamic-rule-nickname", "value"),
    State("form-dynamic-rule-nickname", "placeholder"),
)'''
)

FORM_MODAL_CALLBACK = """@app.callback(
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
    raise PreventUpdate"""

FORM_METHODS_CALLBACK = """@app.callback(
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
    label = "Customize Gender" if locale == "en-us" else "自定义性别"
    return fields, dac.FormItem(dac.Input(), label=label, name="customizeGender", rules=[{"required": True}])"""

NESTED_LIST_CALLBACK = "\n\n".join(
    [
        getsource(user_row),
        getsource(register_nested_callbacks),
        "register_nested_callbacks(app)",
    ]
)

SORTABLE_LIST_CALLBACK = "\n\n".join(
    [
        f'SORTABLE_REORDER_JS = """{SORTABLE_REORDER_JS}"""',
        getsource(register_sortable_callbacks),
        "register_sortable_callbacks(app)",
    ]
)

COMPLEX_LIST_CALLBACK = "\n\n".join(
    [
        getsource(edit_complex_items),
        getsource(register_complex_callbacks),
        "register_complex_callbacks(app)",
    ]
)

BASIC_CALLBACK = """
@app.callback(
    Output("form-basic-output", "code"),
    Input("form-basic", "n_submit"),
    Input("form-basic", "n_finish_failed"),
    State("form-basic", "values"),
    State("form-basic", "errorFields"),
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
"""

LAYOUT_CALLBACK = """
@app.callback(
    Output("form-layout-demo", "layout"),
    Output("form-layout-demo", "style"),
    Input("form-layout-control", "value"),
)
def change_form_layout(layout):
    return layout, {"maxWidth": "none" if layout == "inline" else 600}
"""

DISABLED_CALLBACK = """
@app.callback(
    Output("form-disabled-demo", "disabled"),
    Input("form-disabled-control", "checked"),
)
def set_form_disabled(disabled):
    return bool(disabled)
"""

VARIANT_CALLBACK = """
@app.callback(
    Output("form-variant-demo", "variant"),
    Input("form-variant-control", "value"),
)
def set_form_variant(variant):
    return variant
"""

REQUIRED_CALLBACK = """
@app.callback(
    Output("form-required-demo", "requiredMark"),
    Input("form-required-control", "value"),
)
def set_required_mark(value):
    return False if value == "hidden" else ("optional" if value == "optional" else True)
"""

SIZE_CALLBACK = """
@app.callback(
    Output("form-size-demo", "size"),
    Input("form-size-control", "value"),
)
def set_form_size(size):
    return size
"""

PROVIDER_CALLBACK = getsource(register_provider_callbacks) + "\nregister_provider_callbacks(app)"

DEMOS = (
    DemoSpec(
        "form-validate-only",
        "form",
        "仅校验",
        "在不显示校验错误的情况下判断表单能否提交。",
        silent_validation,
        python_callback=SILENT_VALIDATION_CALLBACK,
        python_preamble="import json\nfrom dash import Input, Output, State\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "form-parent-fields",
        "form",
        "表单数据存储于上层组件",
        "编辑字段会更新上层状态，上层也可以通过 fields 写回表单。",
        parent_fields,
        python_callback=PARENT_FIELDS_CALLBACK,
        python_preamble=(
            "import json\nfrom dash import Input, Output, ctx, no_update\n"
            "import dash_antd_components as dac\n\n" + getsource(parent_fields_form)
        ),
    ),
    DemoSpec(
        "form-manual-validation",
        "form",
        "自行处理表单数据",
        "直接监听数字输入，实时设置 FormItem 的校验状态和帮助文本。",
        manual_validation,
        python_callback=MANUAL_VALIDATION_CALLBACK,
        python_preamble="from dash import Input, Output, State, dcc\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "form-basic",
        "form",
        "基本使用",
        "提交成功或校验失败时，通过 values、errorFields 和计数属性驱动 Dash 回调。",
        basic,
        python_callback=BASIC_CALLBACK,
    ),
    DemoSpec(
        "form-layout",
        "form",
        "表单布局",
        "在水平、垂直和行内布局之间切换。",
        layout,
        python_callback=LAYOUT_CALLBACK,
    ),
    DemoSpec(
        "form-mixed-layout", "form", "表单混合布局", "通过 FormItem 的 layout 在同一表单中混合水平和垂直布局。", mixed_layout
    ),
    DemoSpec(
        "form-disabled",
        "form",
        "表单禁用",
        "disabled 会统一传递给表单中的 Ant Design 控件。",
        disabled,
        python_callback=DISABLED_CALLBACK,
    ),
    DemoSpec(
        "form-variant",
        "form",
        "表单变体",
        "统一设置表单内控件的 outlined、filled、borderless 或 underlined 变体。",
        variants,
        python_callback=VARIANT_CALLBACK,
    ),
    DemoSpec(
        "form-required-mark",
        "form",
        "必选样式",
        "配置必填、可选标记或隐藏必选标记。",
        required_marks,
        python_callback=REQUIRED_CALLBACK,
    ),
    DemoSpec(
        "form-size",
        "form",
        "表单尺寸",
        "通过 Form.size 统一设置内部 Ant Design 控件尺寸。",
        sizes,
        python_callback=SIZE_CALLBACK,
    ),
    DemoSpec("form-label-wrap", "form", "表单标签可换行", "长标签可以自动换行并保持控件对齐。", label_wrap),
    DemoSpec(
        "form-validation",
        "form",
        "校验时机与非阻塞校验",
        "演示 validateTrigger、validateDebounce、validateFirst 和 warningOnly。",
        validation,
    ),
    DemoSpec(
        "form-validate-messages",
        "form",
        "校验提示模板",
        "通过 validateMessages 统一配置规则消息模板。",
        validate_messages,
    ),
    DemoSpec(
        "form-dependencies",
        "form",
        "校验与更新依赖",
        "修改密码会重新校验确认密码；客户端回调仅在 password2 更新时刷新表单值。",
        dependencies,
        javascript=FORM_JS,
        python_callback=DEPENDENCIES_CALLBACK,
    ),
    DemoSpec(
        "form-normalize",
        "form",
        "数据转换",
        "normalize 使用同步命名浏览器函数转换字段值。",
        normalize,
        javascript=FORM_JS,
    ),
    DemoSpec("form-status", "form", "校验状态", "手动展示 validating、success、warning 和 error 状态。", custom_status),
    DemoSpec(
        "form-callback-validation",
        "form",
        "回调控制表单验证",
        "点击登录后，通过 Dash 回调设置 validateStatus 和 help，展示必填、用户名和密码校验反馈。",
        callback_validation,
        python_callback=CALLBACK_VALIDATION_CALLBACK,
    ),
    DemoSpec(
        "form-list",
        "form",
        "动态增减表单项",
        "使用模式匹配回调增减表单项、保留输入值，并通过 FormErrorList.errors 展示列表校验反馈。",
        dynamic_list,
        python_callback=DYNAMIC_LIST_CALLBACK,
        python_preamble=(
            "import json\n"
            "from dash import ALL, Input, Output, State, ctx, dcc, html, no_update\n"
            "from dash.exceptions import PreventUpdate\n"
            "import dash_antd_components as dac"
        ),
    ),
    DemoSpec(
        "form-provider",
        "form",
        "多表单联动",
        "弹窗表单校验通过后，将用户追加到主表单；关闭弹窗时重置输入。",
        provider,
        python_callback=PROVIDER_CALLBACK,
        python_preamble=(
            "import json\nfrom dash import Input, Output, State, ctx, dcc, html, no_update\n"
            "from dash.exceptions import PreventUpdate\nimport dash_antd_components as dac"
        ),
    ),
    DemoSpec(
        "form-inline-login",
        "form",
        "内联登录栏",
        "使用 inline 布局创建紧凑登录表单。",
        inline_login,
        python_callback=(
            'app.clientside_callback(\n    """' + INLINE_LOGIN_JS + '""",\n'
            '    Output("form-inline-login-submit", "disabled"),\n'
            '    Input("form-inline-login-username", "value"),\n'
            '    Input("form-inline-login-password", "value"),\n)'
        ),
        python_preamble="from dash import Input, Output\nimport dash_antd_components as dac",
        wide=True,
    ),
    DemoSpec(
        "form-style-class",
        "form",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 定制 Form 的语义区域。",
        semantic_style,
    ),
    DemoSpec("form-path-prefix", "form", "字段路径前缀", "使用 name 路径收集嵌套对象。", path_prefix),
    DemoSpec(
        "form-nested-messages",
        "form",
        "嵌套结构与校验信息",
        "使用嵌套字段路径收集用户信息，通过 validateMessages 统一配置校验消息。",
        nested_messages,
    ),
    DemoSpec(
        "form-complex-control",
        "form",
        "复杂一点的控件",
        "使用 noStyle FormItem 绑定组合控件，并为并排字段分别展示校验信息。",
        complex_control,
    ),
    DemoSpec("form-login", "form", "登录框", "带用户名、密码和记住我选项的登录表单。", login),
    DemoSpec(
        "form-register",
        "form",
        "注册新用户",
        "包含密码确认和协议校验的注册表单。",
        register,
        javascript=FORM_JS,
        python_callback=(
            'app.clientside_callback(\n    """' + REGISTER_WEBSITE_JS + '""",\n'
            '    Output("form-register-website", "options"),\n'
            '    Input("form-register-website", "value"),\n)'
        ),
        python_preamble="from dash import Input, Output\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "form-time-controls",
        "form",
        "时间类控件",
        "日期时间在浏览器内转换为格式化字符串，提交时直接获取 JSON-safe 的值。",
        time_controls,
        python_callback=f"""app.clientside_callback(
    {TIME_CONTROLS_JS!r},
    Output("form-time-result", "code"),
    Input("form-time-controls-form", "values"),
)""",
        python_preamble="from dash import Input, Output, html\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "form-scroll-to-error",
        "form",
        "滑动到错误字段",
        "提交失败后滚动并聚焦首个错误字段。",
        scroll_to_error,
        python_callback=(
            'app.clientside_callback(\n    """' + SCROLL_TO_BIO_JS + '""",\n'
            '    Output("form-scroll-result", "data"),\n'
            '    Input("form-scroll-to-bio", "n_clicks"),\n'
            "    prevent_initial_call=True,\n)"
        ),
        python_preamble="from dash import Input, Output, dcc\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "form-other-controls",
        "form",
        "校验其他组件",
        "将开关、滑动条和评分等控件作为表单字段。",
        other_controls,
        javascript=OTHER_CONTROLS_JS,
    ),
    DemoSpec(
        "form-value-props-normalize",
        "form",
        "日期与时间戳转换",
        "将毫秒时间戳映射为日期字符串供 DatePicker 内部转换为 dayjs，选择后同步规范为时间戳字符串。",
        value_props_normalize,
        javascript=FORM_JS,
        python_callback=f"""app.clientside_callback(
    {TIME_CONTROLS_JS!r},
    Output("form-normalize-result", "code"),
    Input("form-value-props-form", "values"),
)""",
    ),
    DemoSpec("form-warning-only", "form", "非阻塞校验", "URL 格式警告不阻止表单提交。", warning_only),
    DemoSpec("form-validate-trigger", "form", "校验时机", "比较失焦、防抖和顺序校验。", validate_trigger),
    DemoSpec(
        "form-customized-control",
        "form",
        "自定义表单控件",
        "通过嵌套字段收集价格对象中的金额和货币。",
        customized_control,
        javascript=PRICE_CONTROL_JS,
    ),
    DemoSpec(
        "form-static-validation",
        "form",
        "自定义校验",
        "展示输入框、日期、选择器等控件的校验反馈状态。",
        static_validation,
    ),
    DemoSpec(
        "form-field-watch",
        "form",
        "字段值监听",
        "通过 Dash 客户端回调监听表单字段值并更新预览。",
        field_watch,
        python_callback=FIELD_WATCH_CALLBACK,
        python_preamble="from dash import Input, Output, State\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "form-dynamic-rule",
        "form",
        "动态校验规则",
        "切换必填开关后更新 FormItem 的 rules。",
        dynamic_rule,
        python_callback=DYNAMIC_RULE_CALLBACK,
        python_preamble="from dash import Input, Output, State\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "form-advanced-search",
        "form",
        "高级搜索",
        "折叠额外搜索条件，并使用表单提交或重置。",
        advanced_search,
        python_callback=(
            'app.clientside_callback(\n    """' + ADVANCED_SEARCH_JS + '""",\n'
            '    Output({"type": "form-search-extra-col", "index": ALL}, "style"),\n'
            '    Output({"type": "form-search-extra-item", "index": ALL}, "rules"),\n'
            '    Output("form-search-expand-icon", "rotate"),\n'
            '    Input("form-search-expand", "n_clicks"),\n'
            '    State("form-search-messages", "data"),\n)'
        ),
        python_preamble="from dash import ALL, Input, Output, State, dcc, html\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "form-in-modal",
        "form",
        "弹出层中的新建表单",
        "打开 Modal 创建项目，提交成功后自动关闭。",
        form_in_modal,
        python_callback=FORM_MODAL_CALLBACK,
        python_preamble=(
            "from dash import Input, Output, ctx\nfrom dash.exceptions import PreventUpdate\nimport dash_antd_components as dac"
        ),
    ),
    DemoSpec(
        "form-methods",
        "form",
        "表单方法调用",
        "通过 Dash 回调更新 Form.fields，实现重置、填充和字段联动。",
        form_methods,
        python_callback=FORM_METHODS_CALLBACK,
        python_preamble="from dash import Input, Output, State, ctx\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "form-nested-list",
        "form",
        "动态增减嵌套字段",
        "使用稳定 ID 添加或删除姓名字段，并在提交时校验嵌套数据。",
        nested_list,
        python_callback=NESTED_LIST_CALLBACK,
        python_preamble=(
            "import json\n"
            "from dash import ALL, Input, Output, State, ctx, dcc, html, no_update\n"
            "from dash.exceptions import PreventUpdate\n"
            "import dash_antd_components as dac"
        ),
    ),
    DemoSpec(
        "form-drag-sorting",
        "form",
        "拖拽排序",
        "使用 Sortable 在浏览器端排序字段，提交时读取最终顺序。",
        sortable_list,
        python_callback=SORTABLE_LIST_CALLBACK,
        python_preamble=(
            "import json\nfrom dash import ALL, Input, Output, State, ctx, dcc, html\n"
            "from dash.exceptions import PreventUpdate\nimport dash_antd_components as dac"
        ),
    ),
    DemoSpec(
        "form-complex-list",
        "form",
        "复杂嵌套列表",
        "在项目中增删子项，并实时查看嵌套表单数据。",
        complex_list,
        python_callback=COMPLEX_LIST_CALLBACK,
        python_preamble=(
            "import json\n"
            "from dash import ALL, Input, Output, State, ctx, dcc, html\n"
            "from dash.exceptions import PreventUpdate\n"
            "import dash_antd_components as dac"
        ),
    ),
)
