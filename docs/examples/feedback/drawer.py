from __future__ import annotations

from dash import Input, Output, ctx, html

import dash_antd_components as dac

from ..spec import DemoSpec

PLACEMENTS = ["top", "right", "bottom", "left"]


def _content():
    return dac.Flex(
        [
            dac.Paragraph("这是抽屉中的内容。"),
            dac.Paragraph("用户无需离开当前页面即可完成临时任务。"),
            dac.Paragraph("关闭抽屉后可以平滑地回到原任务。"),
        ],
        vertical=True,
        gap="small",
    )


def _open_button(button_id, text="打开抽屉"):
    return dac.Button(text, id=button_id, type="primary")


def basic():
    return dac.Flex(
        [
            _open_button("drawer-basic-open"),
            dac.Drawer(
                _content(),
                id="drawer-basic",
                title="基础抽屉",
                open=False,
                closable={"aria-label": "关闭抽屉"},
            ),
        ],
        align="start",
    )


def placement():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="drawer-placement-control",
                value="left",
                options=[{"label": value, "value": value} for value in PLACEMENTS],
                optionType="button",
                buttonStyle="solid",
                style={"width": "fit-content"},
            ),
            _open_button("drawer-placement-open"),
            dac.Drawer(
                _content(),
                id="drawer-placement",
                title="自定义位置",
                placement="left",
                open=False,
                closable=False,
            ),
        ],
        gap="small",
        wrap=True,
        align="center",
    )


def resizable():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="drawer-resizable-placement",
                value="right",
                options=[{"label": value, "value": value} for value in PLACEMENTS],
                optionType="button",
                style={"width": "fit-content"},
            ),
            _open_button("drawer-resizable-open", "打开可调整大小的抽屉"),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "drawerSize=None\nn_resize_start=0\nn_resize_end=0",
                            id="drawer-resizable-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
            dac.Drawer(
                [
                    dac.Paragraph("拖动抽屉边缘调整大小。"),
                    dac.Collapse(
                        items=[
                            {
                                "key": "callback-output",
                                "label": "回调输出",
                                "forceRender": True,
                                "children": dac.Prism(id="drawer-resizable-inner", language="json", theme="system"),
                            }
                        ],
                        bordered=False,
                        expandIconPlacement="end",
                    ),
                ],
                id="drawer-resizable",
                title="可调整大小",
                placement="right",
                defaultSize=256,
                maxSize=720,
                resizable=True,
                open=False,
                drawerSize=None,
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def loading():
    return dac.Flex(
        [
            dac.Switch(
                id="drawer-loading-control",
                checked=True,
                checkedChildren="加载中",
                unCheckedChildren="显示内容",
            ),
            _open_button("drawer-loading-open"),
            dac.Drawer(
                _content(),
                id="drawer-loading",
                title="加载中的抽屉",
                open=False,
                loading=True,
                destroyOnHidden=True,
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def extra():
    return dac.Flex(
        [
            _open_button("drawer-extra-open"),
            dac.Drawer(
                _content(),
                id="drawer-extra",
                title="带额外操作的抽屉",
                size=500,
                open=False,
                extra=dac.Space(
                    [
                        dac.Button("取消", id="drawer-extra-cancel"),
                        dac.Button("确定", id="drawer-extra-ok", type="primary"),
                    ]
                ),
            ),
        ],
        align="start",
    )


def render_in_current():
    return html.Div(
        [
            dac.Text("渲染在当前容器内", strong=True),
            html.Div(_open_button("drawer-current-open"), style={"marginTop": 16}),
            dac.Drawer(
                dac.Paragraph("抽屉挂载在当前相对定位容器中。"),
                id="drawer-current",
                title="当前容器",
                placement="right",
                open=False,
                getContainer=False,
                rootStyle={"position": "absolute"},
            ),
        ],
        style={
            "position": "relative",
            "height": 240,
            "padding": 32,
            "overflow": "hidden",
            "background": "var(--ant-color-fill-alter)",
            "border": "1px solid var(--ant-color-border-secondary)",
            "borderRadius": "var(--ant-border-radius-lg)",
        },
    )


def form_in_drawer():
    return dac.Flex(
        [
            dac.Button(
                "新建账户",
                id="drawer-form-open",
                type="primary",
                icon=dac.Icon(icon="plus-outlined"),
            ),
            dac.Drawer(
                dac.Form(
                    [
                        dac.FormItem(
                            dac.Input(placeholder="请输入用户名"),
                            name="name",
                            label="名称",
                            rules=[{"required": True, "message": "请输入用户名"}],
                        ),
                        dac.FormItem(
                            dac.Select(
                                placeholder="请选择所有者",
                                options=[
                                    {"label": "付小小", "value": "xiao"},
                                    {"label": "周毛毛", "value": "mao"},
                                ],
                            ),
                            name="owner",
                            label="所有者",
                            rules=[{"required": True, "message": "请选择所有者"}],
                        ),
                        dac.FormItem(
                            dac.TextAreaInput(rows=4, placeholder="请输入描述"),
                            name="description",
                            label="描述",
                        ),
                    ],
                    layout="vertical",
                    requiredMark=False,
                ),
                id="drawer-form",
                title="创建新账户",
                size=720,
                open=False,
                styles={"body": {"paddingBottom": 80}},
                extra=dac.Space(
                    [
                        dac.Button("取消", id="drawer-form-cancel"),
                        dac.Button("提交", id="drawer-form-submit", type="primary"),
                    ]
                ),
            ),
        ],
        align="start",
    )


def profile():
    return dac.Flex(
        [
            dac.Button("查看资料", id="drawer-profile-open", type="link"),
            dac.Drawer(
                [
                    dac.Title("用户资料", level=4),
                    dac.Descriptions(
                        items=[
                            {"key": "name", "label": "姓名", "children": "Lily"},
                            {"key": "account", "label": "账户", "children": "AntDesign@example.com"},
                            {"key": "city", "label": "城市", "children": "杭州"},
                            {"key": "country", "label": "国家", "children": "中国"},
                            {"key": "position", "label": "职位", "children": "程序员"},
                            {"key": "department", "label": "部门", "children": "XTech"},
                        ],
                        column=2,
                    ),
                    dac.Divider(),
                    dac.Paragraph("把事情做得尽可能简单，但不要过度简化。"),
                ],
                id="drawer-profile",
                size=640,
                placement="right",
                closable=False,
                open=False,
            ),
        ],
        align="start",
    )


def nested():
    return dac.Flex(
        [
            _open_button("drawer-parent-open"),
            dac.Drawer(
                [
                    dac.Button("打开二级抽屉", id="drawer-child-open", type="primary"),
                    dac.Drawer(
                        "这是二级抽屉",
                        id="drawer-child",
                        title="二级抽屉",
                        size=320,
                        closable=False,
                        open=False,
                    ),
                ],
                id="drawer-parent",
                title="多层抽屉",
                size=520,
                closable=False,
                open=False,
                push={"distance": 180},
            ),
        ],
        align="start",
    )


def sizes():
    size_options = [
        {"label": "大号 736px", "value": "large"},
        {"label": "默认 378px", "value": "default"},
        {"label": "256", "value": 256},
        {"label": "500px", "value": "500px"},
        {"label": "50%", "value": "50%"},
        {"label": "20vw", "value": "20vw"},
    ]
    return dac.Flex(
        [
            dac.RadioGroup(
                id="drawer-size-control",
                value="default",
                options=size_options,
                optionType="button",
                style={"width": "fit-content"},
            ),
            _open_button("drawer-size-open"),
            dac.Drawer(
                _content(),
                id="drawer-size",
                title="预设宽度",
                placement="right",
                size="default",
                open=False,
                extra=dac.Space([dac.Button("取消"), dac.Button("确定", type="primary")]),
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def masks():
    return dac.Space(
        [
            dac.Button("模糊遮罩", id="drawer-mask-blur-open"),
            dac.Drawer(
                _content(),
                id="drawer-mask-blur",
                title="模糊遮罩",
                mask={"enabled": True, "blur": True},
                open=False,
            ),
            dac.Button("普通遮罩", id="drawer-mask-dimmed-open"),
            dac.Drawer(
                _content(),
                id="drawer-mask-dimmed",
                title="普通遮罩",
                mask=True,
                open=False,
            ),
            dac.Button("无遮罩", id="drawer-mask-none-open"),
            dac.Drawer(
                _content(),
                id="drawer-mask-none",
                title="无遮罩",
                mask=False,
                open=False,
            ),
        ],
        wrap=True,
    )


def closable_placement():
    return dac.Flex(
        [
            _open_button("drawer-closable-open"),
            dac.Drawer(
                _content(),
                id="drawer-closable",
                title="关闭按钮位置",
                closable={
                    "placement": "end",
                    "closeIcon": dac.Icon(icon="close-outlined"),
                },
                open=False,
            ),
        ],
        align="start",
    )


def semantic_style():
    shared_content = dac.Flex(
        [
            dac.Text("Ant Design 提供高质量组件与完整设计规范。"),
            dac.Text("所有颜色均使用主题变量，自动适配亮暗主题。"),
        ],
        vertical=True,
        gap="small",
    )
    return dac.Space(
        [
            dac.Button("对象样式", id="drawer-style-open"),
            dac.Button("函数样式", id="drawer-style-fn-open", type="primary"),
            dac.Drawer(
                shared_content,
                id="drawer-style",
                title="自定义对象样式",
                size=500,
                open=False,
                classNames={"root": "rounded-lg p-2"},
                styles={
                    "mask": {"background": "var(--ant-color-bg-mask)"},
                    "body": {"borderTop": "1px dashed var(--ant-color-border)"},
                },
            ),
            dac.Drawer(
                shared_content,
                id="drawer-style-fn",
                title="自定义函数样式",
                size=500,
                open=False,
                footer=dac.Flex(
                    [dac.Button("取消"), dac.Button("提交", type="primary")],
                    justify="flex-end",
                    gap="small",
                ),
                styles={"function": "drawer.semanticStyles"},
            ),
        ],
        wrap=True,
    )


def dash_state():
    return dac.Flex(
        [
            _open_button("drawer-state-open", "打开并调整大小"),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "open=False\nn_close=0\ndrawerSize=None\nn_resize_end=0",
                            id="drawer-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
            dac.Drawer(
                _content(),
                id="drawer-state",
                title="Dash 状态",
                open=False,
                defaultSize=320,
                maxSize=720,
                resizable=True,
                drawerSize=None,
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


OPEN_JS = """
function (nClicks) {
    return nClicks ? true : dash_clientside.no_update;
}
"""

DRAWER_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.drawer = dacfuncs.drawer || {};

dacfuncs.drawer.semanticStyles = function (info) {
    const hasFooter = Boolean(info && info.props && info.props.footer);
    if (!hasFooter) {
        return {};
    }
    return {
        header: {
            padding: 16,
            borderBottomColor: "var(--ant-color-border-secondary)"
        },
        body: {
            padding: 16,
            backgroundColor: "var(--ant-color-fill-quaternary)"
        },
        footer: {
            padding: 16,
            backgroundColor: "var(--ant-color-bg-container)"
        }
    };
};
"""


def _open_callback_source(button_id, drawer_id):
    return f"""
app.clientside_callback(
    \"\"\"function (nClicks) {{
        return nClicks ? true : dash_clientside.no_update;
    }}\"\"\",
    Output("{drawer_id}", "open"),
    Input("{button_id}", "n_clicks"),
    prevent_initial_call=True,
)
"""


PLACEMENT_CALLBACK = """
@app.callback(
    Output("drawer-placement", "placement"),
    Input("drawer-placement-control", "value"),
)
def update_drawer_placement(value):
    return value
"""

RESIZABLE_CALLBACK = """
@app.callback(
    Output("drawer-resizable", "placement"),
    Input("drawer-resizable-placement", "value"),
)
def update_resizable_drawer_placement(value):
    return value


@app.callback(
    Output("drawer-resizable-output", "code"),
    Output("drawer-resizable-inner", "code"),
    Input("drawer-resizable", "drawerSize"),
    Input("drawer-resizable", "n_resize_start"),
    Input("drawer-resizable", "n_resize_end"),
)
def show_resize_state(size, starts, ends):
    text = (
        f"drawerSize={size!r}\\n"
        f"n_resize_start={starts}\\n"
        f"n_resize_end={ends}"
    )
    return text, f"当前尺寸：{size!r}"
"""

LOADING_CALLBACK = """
@app.callback(
    Output("drawer-loading", "loading"),
    Input("drawer-loading-control", "checked"),
)
def update_drawer_loading(loading):
    return loading
"""

EXTRA_CALLBACK = """
@app.callback(
    Output("drawer-extra", "open"),
    Input("drawer-extra-open", "n_clicks"),
    Input("drawer-extra-cancel", "n_clicks"),
    Input("drawer-extra-ok", "n_clicks"),
    prevent_initial_call=True,
)
def control_extra_drawer(_open, _cancel, _ok):
    return ctx.triggered_id == "drawer-extra-open"
"""

FORM_CALLBACK = """
@app.callback(
    Output("drawer-form", "open"),
    Input("drawer-form-open", "n_clicks"),
    Input("drawer-form-cancel", "n_clicks"),
    Input("drawer-form-submit", "n_clicks"),
    prevent_initial_call=True,
)
def control_form_drawer(_open, _cancel, _submit):
    return ctx.triggered_id == "drawer-form-open"
"""

SIZE_CALLBACK = """
@app.callback(
    Output("drawer-size", "size"),
    Input("drawer-size-control", "value"),
)
def update_drawer_size(value):
    return value
"""

STATE_CALLBACK = """
@app.callback(
    Output("drawer-state-output", "code"),
    Input("drawer-state", "open"),
    Input("drawer-state", "n_close"),
    Input("drawer-state", "drawerSize"),
    Input("drawer-state", "n_resize_end"),
)
def show_drawer_state(opened, closes, size, ends):
    return (
        f"open={opened!r}\\n"
        f"n_close={closes}\\n"
        f"drawerSize={size!r}\\n"
        f"n_resize_end={ends}"
    )
"""

DEMOS = (
    DemoSpec(
        "drawer-basic",
        "drawer",
        "基础抽屉",
        "从屏幕右侧滑出的基础面板",
        basic,
        python_callback=_open_callback_source("drawer-basic-open", "drawer-basic"),
    ),
    DemoSpec(
        "drawer-placement",
        "drawer",
        "自定义位置",
        "抽屉支持从四个方向滑出",
        placement,
        python_callback=(_open_callback_source("drawer-placement-open", "drawer-placement") + PLACEMENT_CALLBACK),
    ),
    DemoSpec(
        "drawer-resizable",
        "drawer",
        "可调整大小",
        "拖动边缘改变抽屉尺寸，并监听调整过程",
        resizable,
        python_callback=(_open_callback_source("drawer-resizable-open", "drawer-resizable") + RESIZABLE_CALLBACK),
        source="dash",
    ),
    DemoSpec(
        "drawer-loading",
        "drawer",
        "加载中",
        "loading 使用内置 Skeleton 展示内容加载状态",
        loading,
        python_callback=(_open_callback_source("drawer-loading-open", "drawer-loading") + LOADING_CALLBACK),
    ),
    DemoSpec(
        "drawer-extra",
        "drawer",
        "额外操作",
        "在标题栏右侧放置取消和确定操作",
        extra,
        python_callback=EXTRA_CALLBACK,
    ),
    DemoSpec(
        "drawer-current",
        "drawer",
        "渲染在当前 DOM",
        "getContainer=False 时抽屉挂载在当前位置",
        render_in_current,
        python_callback=_open_callback_source("drawer-current-open", "drawer-current"),
        wide=True,
    ),
    DemoSpec(
        "drawer-form",
        "drawer",
        "抽屉表单",
        "在抽屉中完成临时的数据录入任务",
        form_in_drawer,
        python_callback=FORM_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "drawer-profile",
        "drawer",
        "信息预览抽屉",
        "使用 Descriptions 在抽屉中展示用户资料",
        profile,
        python_callback=_open_callback_source("drawer-profile-open", "drawer-profile"),
        wide=True,
    ),
    DemoSpec(
        "drawer-nested",
        "drawer",
        "多层抽屉",
        "在父抽屉中打开被 push 推动的二级抽屉",
        nested,
        python_callback=(
            _open_callback_source("drawer-parent-open", "drawer-parent")
            + _open_callback_source("drawer-child-open", "drawer-child")
        ),
    ),
    DemoSpec(
        "drawer-size",
        "drawer",
        "预设宽度",
        "size 支持预设值、数字、像素、百分比和视口单位",
        sizes,
        python_callback=_open_callback_source("drawer-size-open", "drawer-size") + SIZE_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "drawer-mask",
        "drawer",
        "遮罩",
        "比较模糊遮罩、普通遮罩和无遮罩效果",
        masks,
        python_callback="".join(
            [
                _open_callback_source("drawer-mask-blur-open", "drawer-mask-blur"),
                _open_callback_source("drawer-mask-dimmed-open", "drawer-mask-dimmed"),
                _open_callback_source("drawer-mask-none-open", "drawer-mask-none"),
            ]
        ),
    ),
    DemoSpec(
        "drawer-closable-placement",
        "drawer",
        "关闭按钮位置",
        "通过 closable.placement 将关闭按钮放在标题末端",
        closable_placement,
        python_callback=_open_callback_source("drawer-closable-open", "drawer-closable"),
    ),
    DemoSpec(
        "drawer-style-class",
        "drawer",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象及命名浏览器函数",
        semantic_style,
        javascript=DRAWER_JS,
        python_callback=(
            _open_callback_source("drawer-style-open", "drawer-style")
            + _open_callback_source("drawer-style-fn-open", "drawer-style-fn")
        ),
    ),
    DemoSpec(
        "drawer-dash-state",
        "drawer",
        "Dash 状态回调",
        "监听开关、关闭和调整完成后的尺寸状态",
        dash_state,
        python_callback=(_open_callback_source("drawer-state-open", "drawer-state") + STATE_CALLBACK),
        source="dash",
    ),
)


def register_callbacks(app):
    open_pairs = [
        ("drawer-basic-open", "drawer-basic"),
        ("drawer-placement-open", "drawer-placement"),
        ("drawer-resizable-open", "drawer-resizable"),
        ("drawer-loading-open", "drawer-loading"),
        ("drawer-current-open", "drawer-current"),
        ("drawer-profile-open", "drawer-profile"),
        ("drawer-parent-open", "drawer-parent"),
        ("drawer-child-open", "drawer-child"),
        ("drawer-size-open", "drawer-size"),
        ("drawer-mask-blur-open", "drawer-mask-blur"),
        ("drawer-mask-dimmed-open", "drawer-mask-dimmed"),
        ("drawer-mask-none-open", "drawer-mask-none"),
        ("drawer-closable-open", "drawer-closable"),
        ("drawer-style-open", "drawer-style"),
        ("drawer-style-fn-open", "drawer-style-fn"),
        ("drawer-state-open", "drawer-state"),
    ]
    for button_id, drawer_id in open_pairs:
        app.clientside_callback(
            OPEN_JS,
            Output(drawer_id, "open"),
            Input(button_id, "n_clicks"),
            prevent_initial_call=True,
        )

    @app.callback(Output("drawer-placement", "placement"), Input("drawer-placement-control", "value"))
    def update_drawer_placement(value):
        return value

    @app.callback(Output("drawer-resizable", "placement"), Input("drawer-resizable-placement", "value"))
    def update_resizable_drawer_placement(value):
        return value

    @app.callback(
        Output("drawer-resizable-output", "code"),
        Output("drawer-resizable-inner", "code"),
        inputs={
            "size": Input("drawer-resizable", "drawerSize"),
            "starts": Input("drawer-resizable", "n_resize_start"),
            "ends": Input("drawer-resizable", "n_resize_end"),
        },
    )
    def show_resize_state(size, starts, ends):
        text = f"drawerSize={size!r}\nn_resize_start={starts}\nn_resize_end={ends}"
        return text, f"当前尺寸：{size!r}"

    @app.callback(Output("drawer-loading", "loading"), Input("drawer-loading-control", "checked"))
    def update_drawer_loading(loading):
        return loading

    @app.callback(
        Output("drawer-extra", "open"),
        prevent_initial_call=True,
        inputs={
            "_open": Input("drawer-extra-open", "n_clicks"),
            "_cancel": Input("drawer-extra-cancel", "n_clicks"),
            "_ok": Input("drawer-extra-ok", "n_clicks"),
        },
    )
    def control_extra_drawer(_open, _cancel, _ok):
        return ctx.triggered_id == "drawer-extra-open"

    @app.callback(
        Output("drawer-form", "open"),
        prevent_initial_call=True,
        inputs={
            "_open": Input("drawer-form-open", "n_clicks"),
            "_cancel": Input("drawer-form-cancel", "n_clicks"),
            "_submit": Input("drawer-form-submit", "n_clicks"),
        },
    )
    def control_form_drawer(_open, _cancel, _submit):
        return ctx.triggered_id == "drawer-form-open"

    @app.callback(Output("drawer-size", "size"), Input("drawer-size-control", "value"))
    def update_drawer_size(value):
        return value

    @app.callback(
        Output("drawer-state-output", "code"),
        inputs={
            "opened": Input("drawer-state", "open"),
            "closes": Input("drawer-state", "n_close"),
            "size": Input("drawer-state", "drawerSize"),
            "ends": Input("drawer-state", "n_resize_end"),
        },
    )
    def show_drawer_state(opened, closes, size, ends):
        return f"open={opened!r}\nn_close={closes}\ndrawerSize={size!r}\nn_resize_end={ends}"
