from __future__ import annotations

import time

from dash import ALL, Input, Output, ctx, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return html.Div(
        [
            dac.Button("打开模态框", id="modal-basic-open", type="primary"),
            dac.Modal(
                [
                    dac.Paragraph("这是一个基础模态框。"),
                    dac.Paragraph("点击确定、取消、遮罩或右上角关闭按钮均会更新受控状态。"),
                ],
                id="modal-basic",
                title="基础模态框",
                open=False,
                okText="确定",
                cancelText="取消",
            ),
        ]
    )


def custom_footer():
    return html.Div(
        [
            dac.Button("打开自定义页脚", id="modal-footer-open"),
            dac.Modal(
                dac.Paragraph("默认页脚已替换为 Dash 组件。"),
                id="modal-footer",
                title="自定义页脚",
                open=False,
                footer=dac.Space(
                    [
                        dac.Button("返回", id="modal-footer-back"),
                        dac.Button("提交", id="modal-footer-submit", type="primary"),
                    ]
                ),
            ),
        ]
    )


def loading():
    return html.Div(
        [
            dac.Button("打开加载状态", id="modal-loading-open"),
            dac.Modal(
                id="modal-loading",
                title="加载中",
                open=False,
                loading=True,
            ),
        ]
    )


def button_props():
    return html.Div(
        [
            dac.Button("打开自定义按钮", id="modal-button-props-open"),
            dac.Modal(
                "可分别配置确定和取消按钮。",
                id="modal-button-props",
                title="自定义页脚按钮属性",
                open=False,
                okText="提交",
                cancelText="返回",
                okButtonProps={"danger": True},
                cancelButtonProps={"disabled": True},
            ),
        ]
    )


def width():
    return dac.Space(
        [
            dac.Button("宽度 1000px", id="modal-width-large-open"),
            dac.Button("宽度 70%", id="modal-width-fluid-open"),
            dac.Modal(
                "此模态框的宽度为 1000px。",
                id="modal-width-large",
                title="自定义宽度",
                width=1000,
                open=False,
            ),
            dac.Modal(
                "此模态框使用百分比宽度。",
                id="modal-width-fluid",
                title="自适应宽度",
                width="70%",
                open=False,
            ),
        ],
        wrap=True,
    )


def confirm_methods():
    methods = {
        "confirm": "确认",
        "info": "信息",
        "success": "成功",
        "warning": "警告",
        "error": "错误",
    }
    return dac.Space(
        [
            *[
                dac.Button(
                    label,
                    id={"type": "modal-confirm-method", "index": method},
                )
                for method, label in methods.items()
            ],
            dac.ModalConfirm(
                id="modal-confirm",
                okText="确定",
                cancelText="取消",
            ),
        ],
        wrap=True,
    )


def async_close():
    return html.Div(
        [
            dac.Button("打开异步模态框", id="modal-async-open", type="primary"),
            dac.Modal(
                "点击确定后模拟异步提交，完成后关闭。",
                id="modal-async",
                title="异步关闭",
                open=False,
                okText="提交",
                cancelText="取消",
            ),
        ]
    )


def mask():
    return dac.Space(
        [
            dac.Button("模糊遮罩", id="modal-mask-blur-open"),
            dac.Button("普通遮罩", id="modal-mask-dim-open"),
            dac.Button("无遮罩", id="modal-mask-none-open"),
            dac.Modal(
                "背景使用模糊遮罩。",
                id="modal-mask-blur",
                title="模糊遮罩",
                mask={"enabled": True, "blur": True, "closable": True},
                open=False,
            ),
            dac.Modal(
                "背景使用普通遮罩。",
                id="modal-mask-dim",
                title="普通遮罩",
                mask={"enabled": True, "blur": False, "closable": True},
                open=False,
            ),
            dac.Modal(
                "此模态框不显示遮罩。",
                id="modal-mask-none",
                title="无遮罩",
                mask=False,
                open=False,
            ),
        ],
        wrap=True,
    )


def semantic_style():
    return dac.Space(
        [
            dac.Button("对象样式", id="modal-style-object-open"),
            dac.Button("函数样式", id="modal-style-function-open"),
            dac.Modal(
                "通过对象定制标题和内容区域。",
                id="modal-style-object",
                title="对象语义样式",
                open=False,
                classNames={"container": "border border-dashed border-[var(--ant-color-primary)]"},
                styles={
                    "title": {"color": "var(--ant-color-primary)"},
                    "body": {"background": "var(--ant-color-primary-bg)"},
                },
            ),
            dac.Modal(
                "通过命名浏览器函数返回语义样式。",
                id="modal-style-function",
                title="函数语义样式",
                open=False,
                classNames={"function": "modal.semanticClassNames"},
                styles={"function": "modal.semanticStyles"},
            ),
        ],
        wrap=True,
    )


def dash_state():
    return dac.Flex(
        [
            dac.Button("打开状态示例", id="modal-state-open", type="primary"),
            dac.Modal(
                "分别尝试确定、取消、遮罩和关闭按钮。",
                id="modal-state",
                title="Dash 状态回调",
                open=False,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "open=False\nn_confirm=0\nn_cancel=0\nn_after_close=0",
                            id="modal-state-output",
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
        align="start",
    )


MODAL_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.modal = dacfuncs.modal || {};

dacfuncs.modal.semanticClassNames = function () {
    return {
        container: "border border-dashed border-[var(--ant-color-success)]"
    };
};

dacfuncs.modal.semanticStyles = function () {
    return {
        title: { color: "var(--ant-color-success)" },
        body: { background: "var(--ant-color-success-bg)" }
    };
};
"""

BASIC_CALLBACK = """
@app.callback(
    Output("modal-basic", "open"),
    Input("modal-basic-open", "n_clicks"),
    Input("modal-basic", "n_confirm"),
    Input("modal-basic", "n_cancel"),
    prevent_initial_call=True,
)
def control_basic_modal(_, __, ___):
    return ctx.triggered_id == "modal-basic-open"
"""

FOOTER_CALLBACK = """
@app.callback(
    Output("modal-footer", "open"),
    Input("modal-footer-open", "n_clicks"),
    Input("modal-footer-back", "n_clicks"),
    Input("modal-footer-submit", "n_clicks"),
    prevent_initial_call=True,
)
def control_footer_modal(_, __, ___):
    return ctx.triggered_id == "modal-footer-open"
"""

LOADING_CALLBACK = """
@app.callback(
    Output("modal-loading", "open"),
    Output("modal-loading", "loading"),
    Input("modal-loading-open", "n_clicks"),
    Input("modal-loading", "n_confirm"),
    Input("modal-loading", "n_cancel"),
    prevent_initial_call=True,
)
def control_loading_modal(_, __, ___):
    opened = ctx.triggered_id == "modal-loading-open"
    return opened, opened
"""

BUTTON_PROPS_CALLBACK = """
@app.callback(
    Output("modal-button-props", "open"),
    Input("modal-button-props-open", "n_clicks"),
    Input("modal-button-props", "n_confirm"),
    Input("modal-button-props", "n_cancel"),
    prevent_initial_call=True,
)
def control_button_props_modal(_, __, ___):
    return ctx.triggered_id == "modal-button-props-open"
"""

WIDTH_CALLBACK = """
@app.callback(
    Output("modal-width-large", "open"),
    Output("modal-width-fluid", "open"),
    Input("modal-width-large-open", "n_clicks"),
    Input("modal-width-fluid-open", "n_clicks"),
    Input("modal-width-large", "n_confirm"),
    Input("modal-width-fluid", "n_confirm"),
    Input("modal-width-large", "n_cancel"),
    Input("modal-width-fluid", "n_cancel"),
    prevent_initial_call=True,
)
def control_width_modals(*_):
    return (
        ctx.triggered_id == "modal-width-large-open",
        ctx.triggered_id == "modal-width-fluid-open",
    )
"""

CONFIRM_CALLBACK = """
@app.callback(
    Output("modal-confirm", "type"),
    Output("modal-confirm", "title"),
    Output("modal-confirm", "content"),
    Output("modal-confirm", "open"),
    Input({"type": "modal-confirm-method", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def show_confirm_modal(_):
    modal_type = ctx.triggered_id["index"]
    titles = {
        "confirm": "请确认",
        "info": "信息",
        "success": "操作成功",
        "warning": "请注意",
        "error": "操作失败",
    }
    return modal_type, titles[modal_type], "这是函数式模态框的内容。", True
"""

ASYNC_CALLBACK = """
@app.callback(
    Output("modal-async", "open"),
    Input("modal-async-open", "n_clicks"),
    Input("modal-async", "n_confirm"),
    Input("modal-async", "n_cancel"),
    running=[(Output("modal-async", "confirmLoading"), True, False)],
    prevent_initial_call=True,
)
def control_async_modal(_, confirms, __):
    if ctx.triggered_id == "modal-async-open":
        return True
    if ctx.triggered_id == "modal-async" and confirms:
        time.sleep(1)
    return False
"""

MASK_CALLBACK = """
@app.callback(
    Output("modal-mask-blur", "open"),
    Output("modal-mask-dim", "open"),
    Output("modal-mask-none", "open"),
    Input("modal-mask-blur-open", "n_clicks"),
    Input("modal-mask-dim-open", "n_clicks"),
    Input("modal-mask-none-open", "n_clicks"),
    Input("modal-mask-blur", "n_confirm"),
    Input("modal-mask-dim", "n_confirm"),
    Input("modal-mask-none", "n_confirm"),
    Input("modal-mask-blur", "n_cancel"),
    Input("modal-mask-dim", "n_cancel"),
    Input("modal-mask-none", "n_cancel"),
    prevent_initial_call=True,
)
def control_mask_modals(*_):
    return (
        ctx.triggered_id == "modal-mask-blur-open",
        ctx.triggered_id == "modal-mask-dim-open",
        ctx.triggered_id == "modal-mask-none-open",
    )
"""

STYLE_CALLBACK = """
@app.callback(
    Output("modal-style-object", "open"),
    Output("modal-style-function", "open"),
    Input("modal-style-object-open", "n_clicks"),
    Input("modal-style-function-open", "n_clicks"),
    Input("modal-style-object", "n_confirm"),
    Input("modal-style-function", "n_confirm"),
    Input("modal-style-object", "n_cancel"),
    Input("modal-style-function", "n_cancel"),
    prevent_initial_call=True,
)
def control_style_modals(*_):
    return (
        ctx.triggered_id == "modal-style-object-open",
        ctx.triggered_id == "modal-style-function-open",
    )
"""

STATE_CALLBACK = """
@app.callback(
    Output("modal-state", "open"),
    Output("modal-state-output", "code"),
    Input("modal-state-open", "n_clicks"),
    Input("modal-state", "n_confirm"),
    Input("modal-state", "n_cancel"),
    Input("modal-state", "n_after_close"),
)
def show_modal_state(_, confirms, cancels, after_closes):
    opened = ctx.triggered_id == "modal-state-open"
    state = (
        f"open={opened!r}\\n"
        f"n_confirm={confirms or 0}\\n"
        f"n_cancel={cancels or 0}\\n"
        f"n_after_close={after_closes or 0}"
    )
    if ctx.triggered_id == "modal-state":
        return False, state
    if ctx.triggered_id == "modal-state-open":
        return True, state
    return no_update, state
"""

DEMOS = (
    DemoSpec(
        "modal-basic",
        "modal",
        "基本",
        "基础受控模态框",
        basic,
        python_callback=BASIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "modal-custom-footer",
        "modal",
        "自定义页脚",
        "使用 Dash 组件替换默认页脚",
        custom_footer,
        python_callback=FOOTER_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "modal-loading",
        "modal",
        "加载中",
        "通过 loading 显示模态框骨架屏",
        loading,
        python_callback=LOADING_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "modal-button-props",
        "modal",
        "自定义页脚按钮属性",
        "分别配置确定和取消按钮属性",
        button_props,
        python_callback=BUTTON_PROPS_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "modal-width",
        "modal",
        "自定义模态框宽度",
        "width 支持数值和 CSS 宽度字符串",
        width,
        python_callback=WIDTH_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "modal-confirm",
        "modal",
        "函数式确认对话框",
        "ModalConfirm 对应 confirm、info、success、warning 和 error 方法",
        confirm_methods,
        python_callback=CONFIRM_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "modal-async-close",
        "modal",
        "异步关闭",
        "回调执行期间自动切换确定按钮 loading 状态",
        async_close,
        python_callback=ASYNC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "modal-mask",
        "modal",
        "遮罩",
        "展示模糊遮罩、普通遮罩和无遮罩模式",
        mask,
        python_callback=MASK_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "modal-semantic-style",
        "modal",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象或命名浏览器函数",
        semantic_style,
        javascript=MODAL_JS,
        python_callback=STYLE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "modal-dash-state",
        "modal",
        "Dash 状态回调",
        "区分确定、取消和关闭动画完成事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):  # noqa: C901
    @app.callback(
        Output("modal-basic", "open"),
        prevent_initial_call=True,
        inputs={
            "_": Input("modal-basic-open", "n_clicks"),
            "__": Input("modal-basic", "n_confirm"),
            "___": Input("modal-basic", "n_cancel"),
        },
    )
    def control_basic_modal(_, __, ___):
        return ctx.triggered_id == "modal-basic-open"

    @app.callback(
        Output("modal-footer", "open"),
        prevent_initial_call=True,
        inputs={
            "_": Input("modal-footer-open", "n_clicks"),
            "__": Input("modal-footer-back", "n_clicks"),
            "___": Input("modal-footer-submit", "n_clicks"),
        },
    )
    def control_footer_modal(_, __, ___):
        return ctx.triggered_id == "modal-footer-open"

    @app.callback(
        Output("modal-loading", "open"),
        Output("modal-loading", "loading"),
        prevent_initial_call=True,
        inputs={
            "_": Input("modal-loading-open", "n_clicks"),
            "__": Input("modal-loading", "n_confirm"),
            "___": Input("modal-loading", "n_cancel"),
        },
    )
    def control_loading_modal(_, __, ___):
        opened = ctx.triggered_id == "modal-loading-open"
        return opened, opened

    @app.callback(
        Output("modal-button-props", "open"),
        prevent_initial_call=True,
        inputs={
            "_": Input("modal-button-props-open", "n_clicks"),
            "__": Input("modal-button-props", "n_confirm"),
            "___": Input("modal-button-props", "n_cancel"),
        },
    )
    def control_button_props_modal(_, __, ___):
        return ctx.triggered_id == "modal-button-props-open"

    @app.callback(
        Output("modal-width-large", "open"),
        Output("modal-width-fluid", "open"),
        prevent_initial_call=True,
        inputs={
            "large_open": Input("modal-width-large-open", "n_clicks"),
            "fluid_open": Input("modal-width-fluid-open", "n_clicks"),
            "large_confirms": Input("modal-width-large", "n_confirm"),
            "fluid_confirms": Input("modal-width-fluid", "n_confirm"),
            "large_cancels": Input("modal-width-large", "n_cancel"),
            "fluid_cancels": Input("modal-width-fluid", "n_cancel"),
        },
    )
    def control_width_modals(**_):
        return (
            ctx.triggered_id == "modal-width-large-open",
            ctx.triggered_id == "modal-width-fluid-open",
        )

    @app.callback(
        Output("modal-confirm", "type"),
        Output("modal-confirm", "title"),
        Output("modal-confirm", "content"),
        Output("modal-confirm", "open"),
        prevent_initial_call=True,
        inputs={"_": Input({"type": "modal-confirm-method", "index": ALL}, "n_clicks")},
    )
    def show_confirm_modal(_):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, dict):
            return no_update, no_update, no_update, no_update
        modal_type = triggered_id["index"]
        titles = {
            "confirm": "请确认",
            "info": "信息",
            "success": "操作成功",
            "warning": "请注意",
            "error": "操作失败",
        }
        return modal_type, titles[modal_type], "这是函数式模态框的内容。", True

    @app.callback(
        Output("modal-async", "open"),
        running=[(Output("modal-async", "confirmLoading"), True, False)],
        prevent_initial_call=True,
        inputs={
            "_": Input("modal-async-open", "n_clicks"),
            "confirms": Input("modal-async", "n_confirm"),
            "__": Input("modal-async", "n_cancel"),
        },
    )
    def control_async_modal(_, confirms, __):
        if ctx.triggered_id == "modal-async-open":
            return True
        if ctx.triggered_id == "modal-async" and confirms:
            time.sleep(1)
        return False

    @app.callback(
        Output("modal-mask-blur", "open"),
        Output("modal-mask-dim", "open"),
        Output("modal-mask-none", "open"),
        prevent_initial_call=True,
        inputs={
            "blur_open": Input("modal-mask-blur-open", "n_clicks"),
            "dim_open": Input("modal-mask-dim-open", "n_clicks"),
            "none_open": Input("modal-mask-none-open", "n_clicks"),
            "blur_confirms": Input("modal-mask-blur", "n_confirm"),
            "dim_confirms": Input("modal-mask-dim", "n_confirm"),
            "none_confirms": Input("modal-mask-none", "n_confirm"),
            "blur_cancels": Input("modal-mask-blur", "n_cancel"),
            "dim_cancels": Input("modal-mask-dim", "n_cancel"),
            "none_cancels": Input("modal-mask-none", "n_cancel"),
        },
    )
    def control_mask_modals(**_):
        return (
            ctx.triggered_id == "modal-mask-blur-open",
            ctx.triggered_id == "modal-mask-dim-open",
            ctx.triggered_id == "modal-mask-none-open",
        )

    @app.callback(
        Output("modal-style-object", "open"),
        Output("modal-style-function", "open"),
        prevent_initial_call=True,
        inputs={
            "object_open": Input("modal-style-object-open", "n_clicks"),
            "function_open": Input("modal-style-function-open", "n_clicks"),
            "object_confirms": Input("modal-style-object", "n_confirm"),
            "function_confirms": Input("modal-style-function", "n_confirm"),
            "object_cancels": Input("modal-style-object", "n_cancel"),
            "function_cancels": Input("modal-style-function", "n_cancel"),
        },
    )
    def control_style_modals(**_):
        return (
            ctx.triggered_id == "modal-style-object-open",
            ctx.triggered_id == "modal-style-function-open",
        )

    @app.callback(
        Output("modal-state", "open"),
        Output("modal-state-output", "code"),
        inputs={
            "_": Input("modal-state-open", "n_clicks"),
            "confirms": Input("modal-state", "n_confirm"),
            "cancels": Input("modal-state", "n_cancel"),
            "after_closes": Input("modal-state", "n_after_close"),
        },
    )
    def show_modal_state(_, confirms, cancels, after_closes):
        opened = ctx.triggered_id == "modal-state-open"
        state = f"open={opened!r}\nn_confirm={confirms or 0}\nn_cancel={cancels or 0}\nn_after_close={after_closes or 0}"
        if ctx.triggered_id == "modal-state":
            return False, state
        if ctx.triggered_id == "modal-state-open":
            return True, state
        return no_update, state
