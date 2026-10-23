"""Dash equivalents of the Form demos that need no imperative Form instance."""

from __future__ import annotations

from dash import dcc, html

import dash_antd_components as dac


def path_prefix():
    return dac.Form(
        [
            dac.FormItem(dac.Input(), label="姓名", name=["user", "name"], rules=[{"required": True}]),
            dac.FormItem(dac.Input(), label="邮箱", name=["user", "email"], rules=[{"required": True, "type": "email"}]),
            dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
        ],
        initialValues={"user": {"name": "", "email": ""}},
        labelCol={"span": 6},
        wrapperCol={"span": 16},
        style={"maxWidth": 600},
    )


def warning_only():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(placeholder="请输入 URL"),
                label="URL",
                name="url",
                rules=[
                    {"required": True, "message": "请输入 URL"},
                    {"type": "url", "warningOnly": True, "message": "请输入有效的 URL"},
                ],
            ),
            dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
        ],
        layout="vertical",
        style={"maxWidth": 600},
    )


def validate_trigger():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(placeholder="失焦后校验"),
                label="失焦校验",
                name="onBlur",
                validateTrigger="onBlur",
                rules=[{"max": 3, "message": "最多输入 3 个字符"}],
                hasFeedback=True,
            ),
            dac.FormItem(
                dac.Input(placeholder="停止输入 1 秒后校验"),
                label="防抖校验",
                name="debounced",
                validateDebounce=1000,
                rules=[{"max": 3, "message": "最多输入 3 个字符"}],
                hasFeedback=True,
            ),
            dac.FormItem(
                dac.Input(placeholder="校验失败后停止"),
                label="顺序校验",
                name="first",
                validateFirst=True,
                rules=[{"required": True}, {"max": 3, "message": "最多输入 3 个字符"}],
                hasFeedback=True,
            ),
        ],
        layout="vertical",
        style={"maxWidth": 600},
    )


def nested_messages():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(),
                label="姓名",
                name=["user", "name"],
                rules=[{"required": True}],
            ),
            dac.FormItem(
                dac.Input(),
                label="邮箱",
                name=["user", "email"],
                rules=[{"type": "email"}],
            ),
            dac.FormItem(
                dac.InputNumber(),
                label="年龄",
                name=["user", "age"],
                rules=[{"type": "number", "min": 0, "max": 99}],
            ),
            dac.FormItem(dac.Input(), label="网站", name=["user", "website"]),
            dac.FormItem(dac.TextAreaInput(), label="个人简介", name=["user", "introduction"]),
            dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
        ],
        name="nest-messages",
        validateMessages={
            "required": "${label}为必填项！",
            "types": {"email": "${label}不是有效的邮箱！", "number": "${label}不是有效的数字！"},
            "number": {"range": "${label}必须在${min}和${max}之间"},
        },
        labelCol={"span": 8},
        wrapperCol={"span": 16},
        style={"maxWidth": 600},
    )


def complex_control():
    return dac.Form(
        [
            dac.FormItem(
                dac.Space(
                    [
                        dac.FormItem(
                            dac.Input(id="form-complex-username", style={"width": 160}, placeholder="请输入"),
                            name="username",
                            noStyle=True,
                            rules=[{"required": True, "message": "请输入用户名"}],
                        ),
                        dac.Tooltip(dac.Link("需要帮助？", href="#API"), title="实用信息"),
                    ]
                ),
                label="用户名",
                htmlFor="form-complex-username",
            ),
            dac.FormItem(
                dac.CompactSpace(
                    [
                        dac.FormItem(
                            dac.Select(
                                placeholder="选择省份",
                                options=[
                                    {"label": "浙江", "value": "Zhejiang"},
                                    {"label": "江苏", "value": "Jiangsu"},
                                ],
                            ),
                            name=["address", "province"],
                            noStyle=True,
                            rules=[{"required": True, "message": "请选择省份"}],
                        ),
                        dac.FormItem(
                            dac.Input(style={"width": "50%"}, placeholder="输入街道"),
                            name=["address", "street"],
                            noStyle=True,
                            rules=[{"required": True, "message": "请输入街道"}],
                        ),
                    ]
                ),
                label="地址",
            ),
            dac.FormItem(
                [
                    dac.FormItem(
                        dac.Input(placeholder="输入出生年份"),
                        name="year",
                        rules=[{"required": True}],
                        style={"display": "inline-block", "width": "calc(50% - 8px)"},
                    ),
                    dac.FormItem(
                        dac.Input(placeholder="输入出生月份"),
                        name="month",
                        rules=[{"required": True}],
                        style={"display": "inline-block", "width": "calc(50% - 8px)", "margin": "0 8px"},
                    ),
                ],
                label="出生日期",
                style={"marginBottom": 0},
            ),
            dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
        ],
        name="complex-form",
        labelCol={"span": 8},
        wrapperCol={"span": 16},
        style={"maxWidth": 600},
    )


def customized_control():
    return dac.Form(
        [
            dac.FormItem(
                [
                    dac.FormItem(
                        dac.InputNumber(precision=0, style={"width": 100}),
                        name=["price", "number"],
                        rules=[{"function": "form.priceRule", "options": {"message": "价格必须大于零！"}}],
                        noStyle=True,
                    ),
                    dac.FormItem(
                        dac.Select(
                            options=[{"label": "人民币", "value": "rmb"}, {"label": "美元", "value": "dollar"}],
                            style={"width": 80, "margin": "0 8px"},
                        ),
                        name=["price", "currency"],
                        noStyle=True,
                    ),
                ],
                label="价格",
            ),
            dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
        ],
        initialValues={"price": {"number": 0, "currency": "rmb"}},
        name="customized_form_controls",
        layout="inline",
    )


def static_validation():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(placeholder="不可用的选项"),
                label="错误",
                validateStatus="error",
                help="请输入字母和数字的组合",
                hasFeedback=True,
            ),
            dac.FormItem(
                dac.Input(prefix=dac.Icon(icon="smile-outlined"), placeholder="警告"),
                label="警告",
                validateStatus="warning",
                hasFeedback=True,
            ),
            dac.FormItem(
                dac.Input(placeholder="正在校验"),
                label="校验中",
                validateStatus="validating",
                help="正在校验输入内容",
                hasFeedback=True,
            ),
            dac.FormItem(dac.Input(placeholder="校验成功"), label="成功", validateStatus="success", hasFeedback=True),
            dac.FormItem(dac.DatePicker(style={"width": "100%"}), label="日期", validateStatus="success", hasFeedback=True),
            dac.FormItem(dac.TimePicker(style={"width": "100%"}), label="时间", validateStatus="warning", hasFeedback=True),
            dac.FormItem(
                dac.DateRangePicker(style={"width": "100%"}), label="日期范围", validateStatus="error", hasFeedback=True
            ),
            dac.FormItem(
                dac.Select(options=[{"label": "选项 A", "value": "a"}]), label="选择器", validateStatus="error", hasFeedback=True
            ),
            dac.FormItem(dac.InputNumber(style={"width": "100%"}), label="数字", validateStatus="success", hasFeedback=True),
            dac.FormItem(dac.PasswordInput(), label="密码", validateStatus="warning", hasFeedback=True),
            dac.FormItem(dac.OTPInput(), label="验证码", validateStatus="error", hasFeedback=True),
            dac.FormItem(dac.TextAreaInput(), label="多行文本", validateStatus="error", hasFeedback=True),
        ],
        labelCol={"xs": {"span": 24}, "sm": {"span": 6}},
        wrapperCol={"xs": {"span": 24}, "sm": {"span": 14}},
        style={"maxWidth": 600},
    )


def value_props_normalize():
    return dac.Form(
        [
            dac.FormItem(
                dac.DatePicker(id="form-normalize-date", format="YYYY-MM-DD"),
                label="日期",
                name="date",
                rules=[{"required": True}],
                getValueProps={"function": "form.timestampValueProps"},
                normalize={"function": "form.dateTimestamp"},
            ),
            dac.FormItem(dac.Button("提交", id="form-normalize-submit", type="primary", htmlType="submit"), label=None),
            dac.Highlight(id="form-normalize-result", code="{}", language="json"),
        ],
        id="form-value-props-form",
        name="getValueProps",
        initialValues={"date": 1704067200000},
        labelCol={"span": 8},
        wrapperCol={"span": 16},
        style={"maxWidth": 600},
        autoComplete="off",
    )


def login():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(prefix=dac.Icon(icon="user-outlined"), placeholder="用户名"),
                name="username",
                rules=[{"required": True, "message": "请输入用户名！"}],
            ),
            dac.FormItem(
                dac.PasswordInput(prefix=dac.Icon(icon="lock-outlined"), placeholder="密码"),
                name="password",
                rules=[{"required": True, "message": "请输入密码！"}],
            ),
            dac.FormItem(dac.Checkbox("记住我"), name="remember", valuePropName="checked"),
            dac.FormItem(dac.Button("登录", type="primary", htmlType="submit", block=True)),
        ],
        initialValues={"remember": True},
        style={"maxWidth": 360},
    )


def register():
    return dac.Form(
        [
            dac.FormItem(
                dac.Input(),
                label="邮箱",
                name="email",
                rules=[
                    {"type": "email", "message": "请输入有效的邮箱地址"},
                    {"required": True, "message": "请输入邮箱！"},
                ],
            ),
            dac.FormItem(
                dac.PasswordInput(),
                label="密码",
                name="password",
                rules=[{"required": True, "message": "请输入密码！"}],
                hasFeedback=True,
            ),
            dac.FormItem(
                dac.PasswordInput(),
                label="确认密码",
                name="confirm",
                dependencies=["password"],
                rules=[
                    {"required": True, "message": "请确认密码！"},
                    {"function": "form.confirmPasswordRule", "options": {"message": "两次输入的密码不一致！"}},
                ],
                hasFeedback=True,
            ),
            dac.FormItem(
                dac.Input(),
                name="nickname",
                label="昵称",
                tooltip="您希望别人怎么称呼您？",
                rules=[{"required": True, "whitespace": True, "message": "请输入昵称！"}],
            ),
            dac.FormItem(
                dac.Cascader(
                    options=[
                        {
                            "value": "zhejiang",
                            "label": "浙江",
                            "children": [
                                {"value": "hangzhou", "label": "杭州", "children": [{"value": "xihu", "label": "西湖"}]}
                            ],
                        },
                        {
                            "value": "jiangsu",
                            "label": "江苏",
                            "children": [
                                {"value": "nanjing", "label": "南京", "children": [{"value": "zhonghuamen", "label": "中华门"}]}
                            ],
                        },
                    ]
                ),
                name="residence",
                label="常住地址",
                rules=[{"type": "array", "required": True, "message": "请选择常住地址！"}],
            ),
            dac.FormItem(
                dac.CompactSpace(
                    [
                        dac.FormItem(
                            dac.Select(
                                options=[{"label": "+86", "value": "86"}, {"label": "+87", "value": "87"}], style={"width": 70}
                            ),
                            name=["phone", "prefix"],
                            noStyle=True,
                        ),
                        dac.FormItem(
                            dac.Input(style={"width": "100%"}),
                            name=["phone", "phone"],
                            noStyle=True,
                            rules=[{"required": True, "message": "请输入电话号码！"}],
                        ),
                    ],
                    block=True,
                ),
                label="电话号码",
            ),
            dac.FormItem(
                dac.CompactSpace(
                    [
                        dac.FormItem(
                            dac.InputNumber(style={"width": "100%"}),
                            name=["donation", "amount"],
                            noStyle=True,
                            rules=[{"required": True, "message": "请输入捐赠金额！"}],
                        ),
                        dac.FormItem(
                            dac.Select(
                                options=[{"label": "$", "value": "USD"}, {"label": "¥", "value": "CNY"}], style={"width": 70}
                            ),
                            name=["donation", "currency"],
                            noStyle=True,
                        ),
                    ],
                    block=True,
                ),
                label="捐赠",
            ),
            dac.FormItem(
                dac.AutoComplete(id="form-register-website", placeholder="网站"),
                name="website",
                label="网站",
                rules=[{"required": True, "message": "请输入网站！"}],
            ),
            dac.FormItem(
                dac.TextAreaInput(showCount=True, maxLength=100),
                name="intro",
                label="简介",
                rules=[{"required": True, "message": "请输入简介！"}],
            ),
            dac.FormItem(
                dac.Select(
                    placeholder="请选择性别",
                    options=[
                        {"label": "男", "value": "male"},
                        {"label": "女", "value": "female"},
                        {"label": "其他", "value": "other"},
                    ],
                ),
                name="gender",
                label="性别",
                rules=[{"required": True, "message": "请选择性别！"}],
            ),
            dac.FormItem(
                dac.Row(
                    [
                        dac.Col(
                            dac.FormItem(
                                dac.Input(),
                                name="captcha",
                                noStyle=True,
                                rules=[{"required": True, "message": "请输入收到的验证码！"}],
                            ),
                            span=12,
                        ),
                        dac.Col(dac.Button("获取验证码"), span=12),
                    ],
                    gutter=8,
                ),
                label="验证码",
                extra="我们需要确认您是真人。",
            ),
            dac.FormItem(
                dac.Checkbox(["我已阅读", dac.Link("协议", href="")]),
                name="agreement",
                valuePropName="checked",
                rules=[{"function": "form.agreementRule", "options": {"message": "请先同意协议"}}],
                wrapperCol={"xs": {"span": 24, "offset": 0}, "sm": {"span": 16, "offset": 8}},
            ),
            dac.FormItem(
                dac.Button("注册", type="primary", htmlType="submit"),
                wrapperCol={"xs": {"span": 24, "offset": 0}, "sm": {"span": 16, "offset": 8}},
            ),
        ],
        name="register",
        initialValues={"residence": ["zhejiang", "hangzhou", "xihu"], "phone": {"prefix": "86"}, "donation": {"currency": "USD"}},
        labelCol={"xs": {"span": 24}, "sm": {"span": 8}},
        wrapperCol={"xs": {"span": 24}, "sm": {"span": 16}},
        style={"maxWidth": 600},
        scrollToFirstError=True,
    )


def time_controls():
    return html.Div(
        [
            dac.Form(
                [
                    dac.FormItem(
                        dac.DatePicker(id="form-time-date"),
                        label="DatePicker",
                        name="date-picker",
                        rules=[{"type": "string", "required": True, "message": "请选择时间！"}],
                    ),
                    dac.FormItem(
                        dac.DatePicker(id="form-time-datetime", showTime=True, format="YYYY-MM-DD HH:mm:ss"),
                        label="DatePicker[showTime]",
                        name="date-time-picker",
                        rules=[{"type": "string", "required": True, "message": "请选择时间！"}],
                    ),
                    dac.FormItem(
                        dac.DatePicker(id="form-time-month", picker="month"),
                        label="MonthPicker",
                        name="month-picker",
                        rules=[{"type": "string", "required": True, "message": "请选择时间！"}],
                    ),
                    dac.FormItem(
                        dac.DateRangePicker(id="form-time-range"),
                        label="RangePicker",
                        name="range-picker",
                        rules=[{"type": "array", "required": True, "message": "请选择时间！"}],
                    ),
                    dac.FormItem(
                        dac.DateRangePicker(id="form-time-range-datetime", showTime=True, format="YYYY-MM-DD HH:mm:ss"),
                        label="RangePicker[showTime]",
                        name="range-time-picker",
                        rules=[{"type": "array", "required": True, "message": "请选择时间！"}],
                    ),
                    dac.FormItem(
                        dac.TimePicker(id="form-time-time"),
                        label="TimePicker",
                        name="time-picker",
                        rules=[{"type": "string", "required": True, "message": "请选择时间！"}],
                    ),
                    dac.FormItem(dac.Button("提交", id="form-time-submit", type="primary", htmlType="submit")),
                ],
                id="form-time-controls-form",
                name="time_related_controls",
                labelCol={"xs": {"span": 24}, "sm": {"span": 8}},
                wrapperCol={"xs": {"span": 24}, "sm": {"span": 16}},
                style={"maxWidth": 600},
            ),
            dac.Highlight(id="form-time-result", code="{}", language="json"),
        ]
    )


def scroll_to_error():
    return dac.Form(
        [
            dcc.Store(id="form-scroll-result"),
            dac.FormItem(dac.Button("滚动到简介", id="form-scroll-to-bio"), label=None),
            dac.FormItem(dac.Input(), name="username", label="用户名", rules=[{"required": True}]),
            dac.FormItem(
                dac.Select(
                    options=[
                        {"label": "设计师", "value": "designer"},
                        {"label": "开发者", "value": "developer"},
                        {"label": "产品经理", "value": "product-manager"},
                    ]
                ),
                name="occupation",
                label="职业",
            ),
            dac.FormItem(dac.TextAreaInput(rows=4), name="motto", label="座右铭"),
            dac.FormItem(dac.TextAreaInput(rows=6), name="bio", label="简介", rules=[{"required": True}]),
            dac.FormItem(
                dac.Flex(
                    [
                        dac.Button("提交", id="form-scroll-submit", type="primary", htmlType="submit"),
                        dac.Button("重置", id="form-scroll-reset", danger=True, htmlType="reset"),
                    ],
                    gap="small",
                ),
                label=None,
            ),
        ],
        id="form-scroll-form",
        name="scroll_to_error",
        scrollToFirstError={"behavior": "instant", "block": "end", "focus": True},
        labelCol={"span": 6},
        wrapperCol={"span": 14},
        style={"paddingBlock": 32},
    )


def other_controls():
    return dac.Form(
        [
            dac.FormItem(html.Span("中国", className="ant-form-text"), label="纯文本"),
            dac.FormItem(
                dac.Select(
                    placeholder="请选择国家", options=[{"label": "中国", "value": "china"}, {"label": "美国", "value": "usa"}]
                ),
                name="select",
                label="选择器",
                hasFeedback=True,
                rules=[{"required": True, "message": "请选择国家！"}],
            ),
            dac.FormItem(
                dac.Select(
                    mode="multiple",
                    placeholder="请选择喜欢的颜色",
                    options=[
                        {"label": "红色", "value": "red"},
                        {"label": "绿色", "value": "green"},
                        {"label": "蓝色", "value": "blue"},
                    ],
                ),
                name="select-multiple",
                label="多选",
                rules=[{"required": True, "type": "array", "message": "请选择喜欢的颜色！"}],
            ),
            dac.FormItem(
                [
                    dac.FormItem(dac.InputNumber(min=1, max=10), name="input-number", noStyle=True),
                    html.Span("台", className="ant-form-text", style={"marginInlineStart": 8}),
                ],
                label="数字输入框",
            ),
            dac.FormItem(dac.Switch(), label="开关", name="switch", valuePropName="checked"),
            dac.FormItem(
                dac.Slider(marks={str(index * 20): label for index, label in enumerate("ABCDEF")}), label="滑动条", name="slider"
            ),
            dac.FormItem(
                dac.RadioGroup([dac.Radio(f"选项 {index}", value=value) for index, value in enumerate("abc", 1)]),
                name="radio-group",
                label="单选框组",
            ),
            dac.FormItem(
                dac.RadioGroup([dac.RadioButton(f"选项 {index}", value=value) for index, value in enumerate("abc", 1)]),
                name="radio-button",
                label="单选按钮组",
                rules=[{"required": True, "message": "请选择一项！"}],
            ),
            dac.FormItem(
                dac.CheckboxGroup(
                    dac.Row(
                        [
                            dac.Col(dac.Checkbox(label, value=label, disabled=label == "B", style={"lineHeight": "32px"}), span=8)
                            for label in "ABCDEF"
                        ]
                    )
                ),
                name="checkbox-group",
                label="复选框组",
            ),
            dac.FormItem(dac.Rate(), label="评分", name="rate"),
            dac.FormItem(
                dac.Upload(
                    dac.Button("点击上传", icon=dac.Icon(icon="upload-outlined")),
                    name="logo",
                    listType="picture",
                    beforeUpload={"function": "form.keepFileLocal"},
                ),
                name="upload",
                label="上传",
                valuePropName="fileList",
                getValueFromEvent={"function": "form.normFile"},
                extra="long" + "g" * 36,
            ),
            dac.FormItem(
                dac.FormItem(
                    dac.UploadDragger(
                        [
                            html.P(dac.Icon(icon="inbox-outlined"), className="ant-upload-drag-icon"),
                            html.P("单击或拖动文件到此区域上传", className="ant-upload-text"),
                            html.P("支持单个或批量上传。", className="ant-upload-hint"),
                        ],
                        name="files",
                        beforeUpload={"function": "form.keepFileLocal"},
                    ),
                    name="dragger",
                    valuePropName="fileList",
                    getValueFromEvent={"function": "form.normFile"},
                    noStyle=True,
                ),
                label="拖拽上传",
            ),
            dac.FormItem(
                dac.ColorPicker(), label="颜色", name="color-picker", rules=[{"required": True, "message": "请选择颜色！"}]
            ),
            dac.FormItem(
                dac.Space(
                    [
                        dac.Button("提交", type="primary", htmlType="submit"),
                        dac.Button("重置", htmlType="reset"),
                    ]
                )
            ),
        ],
        name="validate_other",
        initialValues={"input-number": 3, "checkbox-group": ["A", "B"], "rate": 3.5, "color-picker": None},
        labelCol={"span": 6},
        wrapperCol={"span": 14},
        style={"maxWidth": 600},
    )
