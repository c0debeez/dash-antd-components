from dash import Input, Output, ctx, html, no_update

import dash_antd_components as dac

from ...spec import DemoSpec

LOCALE_CALLBACK = """
@app.callback(
    Output("config-provider-locale", "locale"),
    Input("config-provider-locale-control", "value"),
)
def change_locale(locale):
    return locale


@app.callback(
    Output("config-provider-locale-confirm", "open"),
    Input("config-provider-locale-open", "n_clicks"),
    prevent_initial_call=True,
)
def open_locale_confirm(_):
    return True
"""

DIRECTION_CALLBACK = """
@app.callback(
    Output("config-provider-direction", "direction"),
    Output("config-provider-direction-cascader", "placement"),
    Input("config-provider-direction-control", "value"),
)
def change_direction(direction):
    return direction, "bottomRight" if direction == "rtl" else "bottomLeft"
"""

SIZE_CALLBACK = """
@app.callback(
    Output("config-provider-size", "componentSize"),
    Output("config-provider-size", "componentDisabled"),
    Input("config-provider-size-control", "value"),
    Input("config-provider-disabled-control", "value"),
)
def change_component_config(size, disabled):
    return size, disabled
"""

THEME_CALLBACK = """
@app.callback(
    Output("config-provider-theme", "theme"),
    Input("config-provider-primary-color", "value"),
    Input("config-provider-border-radius", "value"),
    Input("config-provider-button-color", "value"),
    Input("config-provider-button-algorithm", "value"),
)
def change_theme(color_primary, border_radius, button_color, button_algorithm):
    return {
        "token": {
            "colorPrimary": color_primary or "#1677ff",
            "borderRadius": border_radius if border_radius is not None else 6,
        },
        "components": {
            "Button": {
                "colorPrimary": button_color or "#00b96b",
                "algorithm": bool(button_algorithm),
            }
        },
    }
"""

CONFIG_WAVE_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.wave = dacfuncs.wave || {};

dacfuncs.wave.showInsetEffect = function (node, info) {
  if (!info || info.component !== "Button" || !info.event) return;

  var holder = document.createElement("div");
  var borderWidth = Number.parseInt(getComputedStyle(node).borderWidth, 10) || 0;
  Object.assign(holder.style, {
    position: "absolute",
    inset: "-" + borderWidth + "px",
    borderRadius: "inherit",
    pointerEvents: "none",
    overflow: "hidden"
  });
  node.appendChild(holder);

  var rect = holder.getBoundingClientRect();
  var dot = document.createElement("div");
  Object.assign(dot.style, {
    position: "absolute",
    left: info.event.clientX - rect.left + "px",
    top: info.event.clientY - rect.top + "px",
    width: "0",
    height: "0",
    borderRadius: "50%",
    background: "rgba(255, 255, 255, 0.65)",
    transform: "translate3d(-50%, -50%, 0)",
    transition: "all 1s ease-out"
  });
  holder.appendChild(dot);

  requestAnimationFrame(function () {
    dot.ontransitionend = function () { holder.remove(); };
    Object.assign(dot.style, { width: "200px", height: "200px", opacity: "0" });
  });
};

dacfuncs.wave.showShakeEffect = function (node, info) {
  if (!info || info.component !== "Button") return;

  var sequence = [0, -15, 15, -5, 5, 0];
  node.animate(
    sequence.map(function (angle) { return { transform: "rotate(" + angle + "deg)" }; }),
    { duration: 500 }
  );
};"""

TOKEN_OPTIONS = [
    "colorPrimary",
    "colorBgContainer",
    "colorText",
    "colorBorder",
    "borderRadius",
]

LOCALE_OPTIONS = [
    {"label": "阿拉伯语（埃及） · ar_EG", "value": "ar_EG"},
    {"label": "阿塞拜疆语 · az_AZ", "value": "az_AZ"},
    {"label": "保加利亚语 · bg_BG", "value": "bg_BG"},
    {"label": "孟加拉语（孟加拉国） · bn_BD", "value": "bn_BD"},
    {"label": "白俄罗斯语 · by_BY", "value": "by_BY"},
    {"label": "加泰罗尼亚语 · ca_ES", "value": "ca_ES"},
    {"label": "捷克语 · cs_CZ", "value": "cs_CZ"},
    {"label": "丹麦语 · da_DK", "value": "da_DK"},
    {"label": "德语 · de_DE", "value": "de_DE"},
    {"label": "希腊语 · el_GR", "value": "el_GR"},
    {"label": "英语（英国） · en_GB", "value": "en_GB"},
    {"label": "英语（美国） · en_US", "value": "en_US"},
    {"label": "西班牙语 · es_ES", "value": "es_ES"},
    {"label": "爱沙尼亚语 · et_EE", "value": "et_EE"},
    {"label": "巴斯克语 · eu_ES", "value": "eu_ES"},
    {"label": "波斯语 · fa_IR", "value": "fa_IR"},
    {"label": "芬兰语 · fi_FI", "value": "fi_FI"},
    {"label": "法语（比利时） · fr_BE", "value": "fr_BE"},
    {"label": "法语（加拿大） · fr_CA", "value": "fr_CA"},
    {"label": "法语（法国） · fr_FR", "value": "fr_FR"},
    {"label": "爱尔兰语 · ga_IE", "value": "ga_IE"},
    {"label": "加利西亚语 · gl_ES", "value": "gl_ES"},
    {"label": "希伯来语 · he_IL", "value": "he_IL"},
    {"label": "印地语 · hi_IN", "value": "hi_IN"},
    {"label": "克罗地亚语 · hr_HR", "value": "hr_HR"},
    {"label": "匈牙利语 · hu_HU", "value": "hu_HU"},
    {"label": "亚美尼亚语 · hy_AM", "value": "hy_AM"},
    {"label": "印度尼西亚语 · id_ID", "value": "id_ID"},
    {"label": "冰岛语 · is_IS", "value": "is_IS"},
    {"label": "意大利语 · it_IT", "value": "it_IT"},
    {"label": "日语 · ja_JP", "value": "ja_JP"},
    {"label": "格鲁吉亚语 · ka_GE", "value": "ka_GE"},
    {"label": "哈萨克语 · kk_KZ", "value": "kk_KZ"},
    {"label": "高棉语 · km_KH", "value": "km_KH"},
    {"label": "库尔德语（库尔曼吉） · kmr_IQ", "value": "kmr_IQ"},
    {"label": "卡纳达语 · kn_IN", "value": "kn_IN"},
    {"label": "韩语 · ko_KR", "value": "ko_KR"},
    {"label": "立陶宛语 · lt_LT", "value": "lt_LT"},
    {"label": "拉脱维亚语 · lv_LV", "value": "lv_LV"},
    {"label": "马其顿语 · mk_MK", "value": "mk_MK"},
    {"label": "马拉雅拉姆语 · ml_IN", "value": "ml_IN"},
    {"label": "蒙古语 · mn_MN", "value": "mn_MN"},
    {"label": "马拉地语 · mr_IN", "value": "mr_IN"},
    {"label": "马来语 · ms_MY", "value": "ms_MY"},
    {"label": "缅甸语 · my_MM", "value": "my_MM"},
    {"label": "挪威博克马尔语 · nb_NO", "value": "nb_NO"},
    {"label": "尼泊尔语 · ne_NP", "value": "ne_NP"},
    {"label": "荷兰语（比利时） · nl_BE", "value": "nl_BE"},
    {"label": "荷兰语（荷兰） · nl_NL", "value": "nl_NL"},
    {"label": "波兰语 · pl_PL", "value": "pl_PL"},
    {"label": "葡萄牙语（巴西） · pt_BR", "value": "pt_BR"},
    {"label": "葡萄牙语（葡萄牙） · pt_PT", "value": "pt_PT"},
    {"label": "罗马尼亚语 · ro_RO", "value": "ro_RO"},
    {"label": "俄语 · ru_RU", "value": "ru_RU"},
    {"label": "僧伽罗语 · si_LK", "value": "si_LK"},
    {"label": "斯洛伐克语 · sk_SK", "value": "sk_SK"},
    {"label": "斯洛文尼亚语 · sl_SI", "value": "sl_SI"},
    {"label": "塞尔维亚语 · sr_RS", "value": "sr_RS"},
    {"label": "瑞典语 · sv_SE", "value": "sv_SE"},
    {"label": "泰米尔语 · ta_IN", "value": "ta_IN"},
    {"label": "泰语 · th_TH", "value": "th_TH"},
    {"label": "土库曼语 · tk_TK", "value": "tk_TK"},
    {"label": "土耳其语 · tr_TR", "value": "tr_TR"},
    {"label": "乌克兰语 · uk_UA", "value": "uk_UA"},
    {"label": "乌尔都语 · ur_PK", "value": "ur_PK"},
    {"label": "乌兹别克语（拉丁字母） · uz_UZ", "value": "uz_UZ"},
    {"label": "越南语 · vi_VN", "value": "vi_VN"},
    {"label": "简体中文 · zh_CN", "value": "zh_CN"},
    {"label": "繁体中文（中国香港） · zh_HK", "value": "zh_HK"},
    {"label": "繁体中文（中国台湾） · zh_TW", "value": "zh_TW"},
]

CUSTOM_LOCALE = {
    "locale": "cy",
    "Empty": {
        "description": "Dim data",
    },
}


def locale():
    return html.Div(
        [
            dac.Select(
                id="config-provider-locale-control",
                options=LOCALE_OPTIONS,
                value="zh_CN",
                showSearch={"optionFilterProp": "label"},
                className="w-full max-w-96",
            ),
            dac.ConfigProvider(
                dac.Flex(
                    [
                        dac.Pagination(total=50, showSizeChanger=True),
                        dac.DatePicker(),
                        dac.DateRangePicker(),
                        dac.TimePicker(),
                        dac.Popconfirm(dac.Button("Popconfirm"), title="Locale"),
                        dac.Button("打开确认框", id="config-provider-locale-open"),
                        dac.ModalConfirm(id="config-provider-locale-confirm", title="Locale", open=False),
                        dac.Transfer(dataSource=[], showSearch=True),
                    ],
                    gap="middle",
                    wrap=True,
                    align="center",
                ),
                id="config-provider-locale",
                locale="zh_CN",
            ),
        ],
        className="flex flex-col gap-4",
    )


def custom_locale():
    return dac.ConfigProvider(
        dac.Empty(),
        locale=CUSTOM_LOCALE,
    )


def direction():
    return html.Div(
        [
            dac.RadioGroup(
                id="config-provider-direction-control",
                options=[
                    {"label": "从左到右", "value": "ltr"},
                    {"label": "从右到左", "value": "rtl"},
                ],
                value="ltr",
                optionType="button",
                buttonStyle="solid",
            ),
            dac.ConfigProvider(
                dac.Flex(
                    [
                        dac.Button("后退", icon=dac.Icon(icon="left-outlined")),
                        dac.Button("前进", icon=dac.Icon(icon="right-outlined"), iconPlacement="end"),
                        dac.Input(placeholder="请输入内容", className="max-w-56"),
                        dac.Pagination(current=2, total=50),
                        dac.Cascader(
                            id="config-provider-direction-cascader",
                            placement="bottomLeft",
                            options=[
                                {
                                    "label": "تهران",
                                    "value": "tehran",
                                    "children": [{"label": "سعادت آباد", "value": "saadat-abad"}],
                                }
                            ],
                            placeholder="请选择",
                            showSearch=True,
                        ),
                        dac.Switch(defaultChecked=True),
                    ],
                    gap="middle",
                    wrap=True,
                    align="center",
                ),
                id="config-provider-direction",
                direction="ltr",
            ),
        ],
        className="flex flex-col gap-4",
    )


def component_size():
    return html.Div(
        [
            dac.Flex(
                [
                    dac.RadioGroup(
                        id="config-provider-size-control",
                        options=[
                            {"label": "小", "value": "small"},
                            {"label": "中", "value": "medium"},
                            {"label": "大", "value": "large"},
                        ],
                        value="medium",
                        optionType="button",
                    ),
                    dac.Switch(
                        id="config-provider-disabled-control",
                        value=False,
                        checkedChildren="禁用",
                        unCheckedChildren="启用",
                    ),
                ],
                gap="middle",
                wrap=True,
            ),
            dac.ConfigProvider(
                dac.Flex(
                    [
                        dac.Input(placeholder="请输入内容", className="max-w-56"),
                        dac.Select(
                            placeholder="请选择",
                            options=[{"label": "选项", "value": "option"}],
                            className="min-w-40",
                        ),
                        dac.DatePicker(),
                        dac.Button("提交", type="primary"),
                    ],
                    gap="middle",
                    wrap=True,
                ),
                id="config-provider-size",
                componentSize="medium",
                componentDisabled=False,
            ),
        ],
        className="flex flex-col gap-4",
    )


def theme():
    return html.Div(
        [
            dac.ConfigProvider(
                dac.Flex(
                    [
                        dac.Input(placeholder="请输入内容", className="max-w-56"),
                        dac.Button("按钮", type="primary"),
                    ],
                    gap="middle",
                    wrap=True,
                ),
                id="config-provider-theme",
                theme={
                    "token": {"colorPrimary": "#1677ff", "borderRadius": 6},
                    "components": {
                        "Button": {
                            "colorPrimary": "#00b96b",
                            "algorithm": False,
                        }
                    },
                },
            ),
            dac.Divider(),
            dac.Flex(
                [
                    dac.Text("主题色"),
                    dac.ColorPicker(
                        id="config-provider-primary-color", value="#1677ff", showText=True, valueUpdateMode="changeComplete"
                    ),
                    dac.Text("圆角"),
                    dac.InputNumber(id="config-provider-border-radius", value=6, min=0, max=20),
                    dac.Text("Button 独立主题色"),
                    dac.ColorPicker(
                        id="config-provider-button-color", value="#00b96b", showText=True, valueUpdateMode="changeComplete"
                    ),
                    dac.Text("Button 独立算法"),
                    dac.Switch(id="config-provider-button-algorithm", value=False),
                ],
                gap="middle",
                wrap=True,
                align="center",
            ),
        ],
        className="flex flex-col",
    )


def component_config():
    return dac.ConfigProvider(
        dac.Flex(
            [
                dac.SearchInput(placeholder="全局 filled Search", className="max-w-64"),
                dac.PasswordInput(placeholder="全局 filled Password", className="max-w-64"),
                dac.OTPInput(length=4),
                dac.Tooltip(dac.Button("Tooltip"), title="统一延迟"),
                dac.Popover(dac.Button("Popover"), title="标题", content="统一延迟"),
                dac.Popconfirm(dac.Button("Popconfirm"), title="确认操作？"),
            ],
            gap="middle",
            wrap=True,
            align="center",
        ),
        inputSearch={"variant": "filled"},
        inputPassword={"variant": "filled"},
        otp={"variant": "filled"},
        tooltip={"mouseEnterDelay": 0.4, "mouseLeaveDelay": 0.2},
        popover={"mouseEnterDelay": 0.4, "mouseLeaveDelay": 0.2},
        popconfirm={"mouseEnterDelay": 0.4, "mouseLeaveDelay": 0.2},
        theme={"token": {"focusOutline": True}},
    )


def wave():
    return dac.Flex(
        [
            dac.ConfigProvider(dac.Button("禁用", type="primary"), wave={"disabled": True}),
            dac.ConfigProvider(dac.Button("默认", type="primary")),
            dac.ConfigProvider(
                dac.Button("内嵌", type="primary"),
                wave={"showEffect": {"function": "wave.showInsetEffect"}},
            ),
            dac.ConfigProvider(
                dac.Button("抖动", type="primary"),
                wave={"showEffect": {"function": "wave.showShakeEffect"}},
            ),
            dac.HappyProvider(dac.Button("快乐工作", type="primary")),
        ],
        gap="large",
        wrap=True,
    )


def feedback_context():
    return dac.ConfigProvider(
        dac.App(
            [
                dac.Space(
                    [
                        dac.Button("打开消息", id="config-provider-feedback-message", type="primary"),
                        dac.Button("打开通知", id="config-provider-feedback-notification", type="primary"),
                        dac.Button("打开确认框", id="config-provider-feedback-confirm", type="primary"),
                    ],
                    wrap=True,
                ),
                dac.Fragment(id="config-provider-feedback-message-output"),
                dac.Fragment(id="config-provider-feedback-notification-output"),
                dac.ModalConfirm(
                    id="config-provider-feedback-confirm-output",
                    title="删除所选项目？",
                    type="confirm",
                    open=False,
                ),
            ],
            message={"maxCount": 1},
            notification={"maxCount": 1},
        ),
        componentSize="small",
        locale="zh_CN",
        theme={"token": {"colorPrimary": "#7628b6", "colorInfo": "#7628b6"}},
    )


def register_feedback_context(app):
    @app.callback(
        Output("config-provider-feedback-message-output", "children"),
        Output("config-provider-feedback-notification-output", "children"),
        Output("config-provider-feedback-confirm-output", "open"),
        Input("config-provider-feedback-message", "n_clicks"),
        Input("config-provider-feedback-notification", "n_clicks"),
        Input("config-provider-feedback-confirm", "n_clicks"),
        prevent_initial_call=True,
    )
    def show_feedback(message_clicks, notification_clicks, _):
        if ctx.triggered_id == "config-provider-feedback-message":
            return dac.Message(f"#{message_clicks}", type="info"), no_update, no_update
        if ctx.triggered_id == "config-provider-feedback-notification":
            return no_update, dac.Notification(title=f"#{notification_clicks}", type="info"), no_update
        return no_update, no_update, True


def theme_token():
    default_token_keys = ["colorPrimary", "colorBgContainer", "colorText", "borderRadius"]
    return html.Div(
        [
            dac.Select(
                id="config-provider-theme-token-keys",
                options=[{"label": key, "value": key} for key in TOKEN_OPTIONS],
                value=default_token_keys,
                mode="multiple",
                allowClear=True,
                style={"width": "100%"},
            ),
            dac.Fragment(
                id="config-provider-theme-token-state",
                tokenKeys=default_token_keys,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "{}",
                            id="config-provider-theme-token-output",
                            className=(
                                "m-0 min-h-36 overflow-auto whitespace-pre-wrap rounded-md "
                                "bg-slate-50 p-4 text-sm dark:bg-[#1f1f1f]"
                            ),
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        className="flex flex-col gap-4",
    )


DEMOS = (
    DemoSpec(
        "config-provider-locale",
        "config-provider",
        "国际化",
        "通过 locale 为子组件统一设置语言包",
        locale,
        python_callback=LOCALE_CALLBACK,
    ),
    DemoSpec(
        "config-provider-custom-locale",
        "config-provider",
        "自定义 locale",
        "可以传入自定义 Ant Design locale 配置字典",
        custom_locale,
    ),
    DemoSpec(
        "config-provider-direction",
        "config-provider",
        "方向",
        "统一设置子组件的布局方向",
        direction,
        python_callback=DIRECTION_CALLBACK,
    ),
    DemoSpec(
        "config-provider-size",
        "config-provider",
        "组件尺寸",
        "统一设置子组件尺寸和禁用状态",
        component_size,
        python_callback=SIZE_CALLBACK,
    ),
    DemoSpec(
        "config-provider-theme",
        "config-provider",
        "主题",
        "使用 Design Token、组件 Token 和组件算法定制主题",
        theme,
        python_callback=THEME_CALLBACK,
    ),
    DemoSpec(
        "config-provider-component-config",
        "config-provider",
        "组件级全局配置",
        "统一配置输入组件 variant、浮层延迟和 focusOutline Token",
        component_config,
    ),
    DemoSpec(
        "config-provider-wave",
        "config-provider",
        "自定义波纹",
        "配置默认波纹、自定义浏览器端效果和 HappyProvider",
        wave,
        javascript=CONFIG_WAVE_JS,
    ),
    DemoSpec(
        "config-provider-feedback-context",
        "config-provider",
        "反馈实例的上下文",
        "React 静态方法使用 holderRender；Dash 在局部 App 内打开反馈，让弹层继承主题、语言和尺寸，不改全局静态配置",
        feedback_context,
        python_callback="register_feedback_context(app)",
        python_callback_dependencies=("register_feedback_context",),
        source="dash",
    ),
    DemoSpec(
        "config-provider-theme-token",
        "config-provider",
        "读取主题 Token",
        "通过 Fragment 的 tokenKeys 仅向 Dash 回传需要的 Design Token，并监听当前主题变化",
        theme_token,
        python_callback="""
@app.callback(
    Output("config-provider-theme-token-state", "tokenKeys"),
    Input("config-provider-theme-token-keys", "value"),
)
def select_theme_tokens(token_keys):
    return token_keys or []


@app.callback(
    Output("config-provider-theme-token-output", "code"),
    Input("config-provider-theme-token-state", "token"),
)
def show_theme_tokens(token):
    token = token or {}
    return "\\n".join(f"{key}: {token[key]}" for key in sorted(token)) or "{}"
""",
        source="dash",
    ),
)
