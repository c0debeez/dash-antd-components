from __future__ import annotations

import json

from dash import ALL, Input, Output, State, ctx, dcc, html

import dash_antd_components as dac

from ..spec import DemoSpec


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
                        "children": dac.Prism(
                            "等待提交",
                            id="form-basic-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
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
            dac.FormItem(
                dac.PasswordInput(placeholder="请输入密码"),
                label="密码",
                name="password",
                rules=[{"required": True, "message": "请输入密码！"}],
            ),
            dac.FormItem(
                dac.PasswordInput(placeholder="请再次输入密码"),
                label="确认密码",
                name="confirm",
                dependencies=["password"],
                rules=[
                    {"required": True, "message": "请确认密码！"},
                    {"function": "form.confirmPasswordRule"},
                ],
            ),
            dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
        ],
        layout="vertical",
        style={"maxWidth": 600},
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
    return dac.Form(
        [
            dcc.Store(id="form-passenger-ids", data=[0]),
            html.Div(
                [
                    html.Div(
                        [
                            dac.FormItem(
                                dac.Input(placeholder="乘客 1"),
                                name=["passengers", "passenger-0"],
                                rules=[{"required": True, "whitespace": True, "message": "请输入乘客姓名"}],
                                style={"flex": 1, "marginBottom": 0},
                            ),
                            dac.Button(
                                "删除",
                                id={"type": "form-passenger-remove", "index": 0},
                                htmlType="button",
                            ),
                        ],
                        style={"display": "flex", "gap": 8, "marginBottom": 8, "alignItems": "flex-start"},
                    )
                ],
                id="form-passenger-list",
            ),
            dac.Button(
                "添加乘客",
                id="form-passenger-add",
                htmlType="button",
                type="dashed",
                block=True,
            ),
            html.Div(
                "至少需要两位乘客",
                id="form-passenger-errors",
                style={"color": "var(--ant-color-error)", "marginTop": 8},
            ),
            dac.FormItem(
                dac.Button(
                    "提交",
                    id="form-passenger-submit",
                    type="primary",
                    htmlType="submit",
                    disabled=True,
                )
            ),
        ],
        name="dynamic-form-item",
        style={"maxWidth": 600},
    )


def error_list():
    return dac.Flex(
        [
            dac.FormErrorList(
                errors=["第一条错误信息", "第二条错误信息"],
                warnings=["这是一条警告信息"],
            ),
            dac.FormErrorList(
                help="可使用 help 和 helpStatus 展示单条状态信息",
                helpStatus="warning",
            ),
        ],
        vertical=True,
        gap="medium",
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
                        "children": dac.Prism(
                            "等待表单事件",
                            id="form-provider-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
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

dacfuncs.form.confirmPasswordRule = function (form) {
    return {
        validator: function (_, value) {
            if (!value || form.getFieldValue("password") === value) {
                return Promise.resolve();
            }
            return Promise.reject(new Error("The passwords do not match"));
        }
    };
};

dacfuncs.form.upperCase = function (value) {
    return typeof value === "string" ? value.toUpperCase() : value;
};

"""

DYNAMIC_LIST_CALLBACK = """
@app.callback(
    Output("form-passenger-ids", "data"),
    Output("form-passenger-list", "children"),
    Output("form-passenger-errors", "children"),
    Output("form-passenger-submit", "disabled"),
    Input("form-passenger-add", "n_clicks"),
    Input({"type": "form-passenger-remove", "index": ALL}, "n_clicks"),
    State("form-passenger-ids", "data"),
    prevent_initial_call=True,
)
def update_passengers(_, __, passenger_ids):
    passenger_ids = list(passenger_ids or [])
    triggered = ctx.triggered_id
    if triggered == "form-passenger-add":
        passenger_ids.append(max(passenger_ids, default=-1) + 1)
    elif isinstance(triggered, dict):
        passenger_ids = [item_id for item_id in passenger_ids if item_id != triggered["index"]]

    rows = [
        html.Div(
            [
                dac.FormItem(
                    dac.Input(placeholder=f"乘客 {position + 1}"),
                    name=["passengers", f"passenger-{item_id}"],
                    rules=[{"required": True, "whitespace": True, "message": "请输入乘客姓名"}],
                    style={"flex": 1, "marginBottom": 0},
                ),
                dac.Button(
                    "删除",
                    id={"type": "form-passenger-remove", "index": item_id},
                    htmlType="button",
                ),
            ],
            style={"display": "flex", "gap": 8, "marginBottom": 8, "alignItems": "flex-start"},
        )
        for position, item_id in enumerate(passenger_ids)
    ]
    has_enough_passengers = len(passenger_ids) >= 2
    error = "" if has_enough_passengers else "至少需要两位乘客"
    return passenger_ids, rows, error, not has_enough_passengers
"""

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
        "dependencies 会在依赖字段变化时重新运行命名规则函数。",
        dependencies,
        javascript=FORM_JS,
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
        "form-list",
        "form",
        "动态增减表单项",
        "使用 n_clicks 和模式匹配 ID 的 Dash 回调动态增减表单项。",
        dynamic_list,
        python_callback=DYNAMIC_LIST_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "form-error-list",
        "form",
        "错误列表",
        "FormErrorList 展示 FormList 规则产生的错误，也可独立展示错误和警告。",
        error_list,
    ),
    DemoSpec(
        "form-provider",
        "form",
        "多表单联动",
        "FormProvider 汇总具名子表单的字段变化与提交事件。",
        provider,
        python_callback=PROVIDER_CALLBACK,
        source="dash",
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


def register_callbacks(app):  # noqa: C901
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

    @app.callback(
        Output("form-passenger-ids", "data"),
        Output("form-passenger-list", "children"),
        Output("form-passenger-errors", "children"),
        Output("form-passenger-submit", "disabled"),
        prevent_initial_call=True,
        inputs={
            "_": Input("form-passenger-add", "n_clicks"),
            "__": Input({"type": "form-passenger-remove", "index": ALL}, "n_clicks"),
            "passenger_ids": State("form-passenger-ids", "data"),
        },
    )
    def update_passengers(_, __, passenger_ids):
        passenger_ids = list(passenger_ids or [])
        triggered = ctx.triggered_id
        if triggered == "form-passenger-add":
            passenger_ids.append(max(passenger_ids, default=-1) + 1)
        elif isinstance(triggered, dict):
            passenger_ids = [item_id for item_id in passenger_ids if item_id != triggered["index"]]

        rows = [
            html.Div(
                [
                    dac.FormItem(
                        dac.Input(placeholder=f"乘客 {position + 1}"),
                        name=["passengers", f"passenger-{item_id}"],
                        rules=[{"required": True, "whitespace": True, "message": "请输入乘客姓名"}],
                        style={"flex": 1, "marginBottom": 0},
                    ),
                    dac.Button(
                        "删除",
                        id={"type": "form-passenger-remove", "index": item_id},
                        htmlType="button",
                    ),
                ],
                style={"display": "flex", "gap": 8, "marginBottom": 8, "alignItems": "flex-start"},
            )
            for position, item_id in enumerate(passenger_ids)
        ]
        has_enough_passengers = len(passenger_ids) >= 2
        error = "" if has_enough_passengers else "至少需要两位乘客"
        return passenger_ids, rows, error, not has_enough_passengers

    @app.callback(
        Output("form-provider-output", "code"),
        inputs={
            "changes": Input("form-provider-demo", "changedFields"),
            "finishes": Input("form-provider-demo", "finishedForm"),
            "changed_form": State("form-provider-demo", "changedForm"),
            "finished_values": State("form-provider-demo", "finishedValues"),
        },
    )
    def show_provider_event(changes, finishes, changed_form, finished_values):
        return json.dumps(
            {
                "changedFields": changes,
                "changedForm": changed_form,
                "finishedForm": finishes,
                "finishedValues": finished_values,
            },
            ensure_ascii=False,
            indent=2,
        )
