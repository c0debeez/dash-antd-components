from __future__ import annotations

from inspect import getsource
from textwrap import dedent, indent

from dash import dcc, html

import dash_antd_components as dac

from ....callbacks.data_entry.form import (
    DEPENDENCIES_SNAPSHOT_JS,
    passenger_rows,
    passenger_validation,
    register_passenger_callbacks,
)
from ...spec import DemoSpec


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
    return dac.Row(
        [
            dac.Col(
                dac.Form(
                    [
                        dac.FormItem(
                            dac.Input(),
                            label="水平",
                            name="horizontal",
                            rules=[{"required": True}],
                            labelCol={"span": 7},
                            wrapperCol={"span": 17},
                        ),
                        dac.FormItem(
                            dac.Input(),
                            label="水平 2",
                            name="horizontal2",
                            rules=[{"required": True}],
                            labelCol={"span": 7},
                            wrapperCol={"span": 17},
                        ),
                    ],
                    name="layout-multiple-horizontal",
                    layout="horizontal",
                ),
                xs=24,
                lg=12,
            ),
            dac.Col(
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
                    ],
                    name="layout-multiple-vertical",
                    layout="vertical",
                ),
                xs=24,
                lg=12,
            ),
        ],
        gutter=[24, 16],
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
                dac.Input(id="form-dependencies-password", placeholder="请输入密码"),
                label="密码",
                name="password",
                rules=[{"required": True, "message": "请输入密码！"}],
            ),
            dac.FormItem(
                dac.Input(id="form-dependencies-password2", placeholder="请再次输入密码"),
                label="确认密码",
                name="password2",
                dependencies=["password"],
                rules=[
                    {"required": True, "message": "请确认密码！"},
                    {"function": "form.confirmPasswordRule", "options": {"message": "两次输入的密码不一致！"}},
                ],
            ),
            dac.FormItem(
                dac.Flex(
                    [
                        dac.Paragraph("仅在 password2 更新时显示表单值："),
                        dac.Highlight("{}", id="form-dependencies-values", language="json", copyable=False),
                    ],
                    vertical=True,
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
                    dac.FormItem(dac.Button("登录", id="form-callback-validation-submit", type="primary", htmlType="button")),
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
                                htmlType="button",
                                style={"width": "60%"},
                            ),
                            dac.Button(
                                "在头部添加乘客",
                                id="form-passenger-add-head",
                                icon=dac.Icon(icon="plus-outlined"),
                                type="dashed",
                                htmlType="button",
                                style={"width": "60%", "marginTop": 20},
                            ),
                            dac.FormErrorList(id="form-passenger-errors", errors=[]),
                        ]
                    ),
                    dac.FormItem(dac.Button("提交", id="form-passenger-submit", type="primary", htmlType="button")),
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
                                label="用户名",
                                name="username",
                                rules=[{"required": True}],
                            ),
                            dac.FormItem(dac.Button("提交表单 A", type="primary", htmlType="submit")),
                        ],
                        name="form-a",
                        labelCol={"span": 6},
                        wrapperCol={"span": 16},
                    ),
                    dac.Form(
                        [
                            dac.FormItem(
                                dac.Input(),
                                label="备注",
                                name="note",
                                rules=[{"required": True}],
                            ),
                            dac.FormItem(dac.Button("提交表单 B", type="primary", htmlType="submit")),
                        ],
                        name="form-b",
                        labelCol={"span": 6},
                        wrapperCol={"span": 16},
                    ),
                ],
                id="form-provider-demo",
            ),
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
                dac.Input(prefix=dac.Icon(icon="user-outlined"), placeholder="用户名"),
                name="username",
                rules=[{"required": True, "message": "请输入用户名！"}],
            ),
            dac.FormItem(
                dac.Input(prefix=dac.Icon(icon="lock-outlined"), placeholder="密码", type="password"),
                name="password",
                rules=[{"required": True, "message": "请输入密码！"}],
            ),
            dac.FormItem(dac.Button("登录", type="primary", htmlType="submit")),
        ],
        name="horizontal-login",
        layout="inline",
        autoComplete="off",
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

dacfuncs.form.upperCase = function (value) {
    return typeof value === "string" ? value.toUpperCase() : value;
};

"""

DEPENDENCIES_CALLBACK = f'''
app.clientside_callback(
    """
{indent(DEPENDENCIES_SNAPSHOT_JS, "    ")}
    """,
    Output("form-dependencies-values", "code"),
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

PROVIDER_CALLBACK = """
@app.callback(
    Output("form-provider-output", "code"),
    Input("form-provider-demo", "changedFields"),
    Input("form-provider-demo", "finishedForm"),
    State("form-provider-demo", "changedForm"),
    State("form-provider-demo", "changedFields"),
    State("form-provider-demo", "finishedForm"),
    State("form-provider-demo", "finishedValues"),
)
def show_provider_event(changes, finishes, changed_form, changed_fields, finished_form, finished_values):
    return json.dumps(
        {
            "changedFields": changes,
            "changedForm": changed_form,
            "changedFields": changed_fields,
            "finishedForm": finishes,
            "finishedForm": finished_form,
            "finishedValues": finished_values,
        },
        ensure_ascii=False,
        indent=2,
    )
"""

DEMOS = (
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
    DemoSpec("form-mixed-layout", "form", "表单布局组合", "并列展示水平和垂直 Form 布局。", mixed_layout),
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
        wide=True,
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
        "FormProvider 汇总具名子表单的字段变化与提交事件。",
        provider,
        python_callback=PROVIDER_CALLBACK,
        wide=True,
    ),
    DemoSpec("form-inline-login", "form", "内联登录栏", "使用 inline 布局创建紧凑登录表单。", inline_login, wide=True),
    DemoSpec(
        "form-style-class",
        "form",
        "自定义语义结构的样式和类",
        "通过 classNames 和 styles 定制 Form 的语义区域。",
        semantic_style,
    ),
)
