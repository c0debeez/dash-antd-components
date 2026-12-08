from __future__ import annotations

from dash import dcc, html

import dash_antd_components as dac

from ...spec import DemoSpec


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
                dac.Paragraph("内容加载完成。"),
                id="modal-loading",
                title="加载中",
                open=False,
                loading=False,
            ),
            dcc.Interval(id="modal-loading-timer", interval=2000, max_intervals=1, disabled=True),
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
            dac.Button("响应式宽度", id="modal-width-fluid-open"),
            dac.Modal(
                "此模态框的宽度为 1000px。",
                id="modal-width-large",
                title="自定义宽度",
                width=1000,
                centered=True,
                open=False,
            ),
            dac.Modal(
                "此模态框按断点选择宽度。",
                id="modal-width-fluid",
                title="自适应宽度",
                centered=True,
                open=False,
            ),
        ],
        wrap=True,
    )


def confirm_methods():
    methods = {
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


def footer_render():
    return html.Div(
        [
            dac.Button("打开自定义页脚", id="modal-footer-render-open"),
            dac.Modal(
                "保留默认按钮，并在其前面添加辅助操作。",
                id="modal-footer-render",
                title="自定义页脚渲染函数",
                open=False,
                footer={"function": "feedbackModal.footer", "options": {"label": "显示详情"}},
                okButtonProps={"id": "modal-footer-render-ok"},
            ),
        ]
    )


def context_modal():
    return dac.ConfigProvider(
        dac.App(
            dac.Space(
                [
                    dac.Input(id="modal-context-value", value="Ant Design"),
                    dac.Button("打开模态框", id="modal-context-open"),
                    dac.ModalConfirm(id="modal-context", title="应用上下文", open=False),
                    html.Span(id="modal-context-result", role="status"),
                ],
                wrap=True,
            )
        ),
        locale="en_US",
        theme={"token": {"colorPrimary": "#722ed1"}},
    )


def internationalization():
    return dac.Space(
        [
            dac.RadioGroup(
                id="modal-locale-choice",
                value="zh_CN",
                options=[{"label": "中文", "value": "zh_CN"}, {"label": "English", "value": "en_US"}],
            ),
            dac.Button("打开模态框", id="modal-locale-open"),
            dac.ConfigProvider(
                dac.Modal("页脚文案由当前语言决定。", id="modal-locale", title="国际化", open=False),
                id="modal-locale-provider",
                locale="zh_CN",
            ),
        ],
        wrap=True,
    )


def manual_update():
    return html.Div(
        [
            dac.Button("打开倒计时", id="modal-manual-open"),
            dac.Modal(
                id="modal-manual",
                title="手动更新和移除",
                open=False,
                footer=dac.Button("立即关闭", id="modal-manual-close"),
            ),
            dcc.Interval(id="modal-manual-timer", interval=1000, max_intervals=5, disabled=True),
        ]
    )


def position():
    return dac.Space(
        [
            dac.Button("距离顶部 20px", id="modal-position-top-open"),
            dac.Button("垂直居中", id="modal-position-centered-open"),
            dac.Modal(
                "从视口顶部偏移 20px。",
                title="顶部对话框",
                id="modal-position-top",
                style={"top": 20},
                open=False,
            ),
            dac.Modal("垂直居中的对话框。", title="垂直居中", id="modal-position-centered", centered=True, open=False),
        ],
        wrap=True,
    )


def draggable():
    return html.Div(
        [
            dac.Button("打开可拖拽对话框", id="modal-draggable-open"),
            dac.Modal(
                "拖动标题可在视口内移动对话框。",
                id="modal-draggable",
                title="可拖拽对话框",
                open=False,
                destroyOnHidden=True,
                classNames={"title": "dac-feedback-modal-drag-handle"},
                styles={"title": {"cursor": "move", "touchAction": "none", "userSelect": "none"}},
                modalRender={"function": "feedbackModal.draggable"},
            ),
        ]
    )


def confirmation():
    return dac.Space(
        [
            dac.Button("普通确认", id="modal-confirm-basic-open"),
            dac.Button("异步确认", id="modal-confirm-save-open"),
            dac.Button("删除确认", id="modal-confirm-delete-open", danger=True),
            dac.Button("禁用确定按钮", id="modal-confirm-disabled-open"),
            dac.ModalConfirm(id="modal-confirm-basic", title="请确认", content="是否继续？", open=False),
            dac.Modal(
                [
                    dac.Switch(id="modal-confirm-save-fail", checked=False, checkedChildren="模拟失败"),
                    html.Div(
                        dac.Alert(type="error", title="保存失败，请重试。"),
                        id="modal-confirm-save-error",
                        hidden=True,
                    ),
                ],
                id="modal-confirm-save",
                title="异步确认",
                open=False,
                okText="提交",
            ),
            dac.ModalConfirm(
                id="modal-confirm-delete",
                title="确定删除此任务吗？",
                okText="删除",
                cancelText="取消",
                okButtonProps={"danger": True},
                open=False,
            ),
            dac.ModalConfirm(
                id="modal-confirm-disabled",
                title="确定删除此任务吗？",
                okText="删除",
                cancelText="取消",
                okButtonProps={"danger": True, "disabled": True},
                open=False,
            ),
        ],
        wrap=True,
    )


def route_cleanup():
    return html.Div(
        [
            dac.Button("打开路由确认框", id="modal-route-open"),
            dac.Modal(
                dcc.Link("前往 Alert 页面", href="/components/alert", refresh=False, id="modal-route-link"),
                id="modal-route",
                title="离开页面时销毁对话框",
                open=False,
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
            dac.Button("Python 样式", id="modal-style-function-open"),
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
                "通过命名浏览器Python 返回语义样式。",
                id="modal-style-function",
                title="Python 语义样式",
                open=False,
                classNames={"container": "border border-dashed border-[var(--ant-color-success)]"},
                styles={"title": {"color": "var(--ant-color-success)"}, "body": {"background": "var(--ant-color-success-bg)"}},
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
                        "children": dac.Highlight(
                            "open=False\nn_confirm=0\nn_cancel=0\nn_after_close=0",
                            id="modal-state-output",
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
        align="start",
    )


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
    Output("modal-loading-timer", "disabled"),
    Output("modal-loading-timer", "n_intervals"),
    Input("modal-loading-open", "n_clicks"),
    Input("modal-loading", "n_confirm"),
    Input("modal-loading", "n_cancel"),
    Input("modal-loading-timer", "n_intervals"),
    prevent_initial_call=True,
)
def control_loading_modal(_, __, ___, ticks):
    if ctx.triggered_id == "modal-loading-open":
        return True, True, False, 0
    if ctx.triggered_id == "modal-loading-timer":
        return (no_update, False, True, no_update) if ticks else (no_update,) * 4
    return False, False, True, 0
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
    Output("modal-width-fluid", "width"),
    Input("modal-width-large-open", "n_clicks"),
    Input("modal-width-fluid-open", "n_clicks"),
    Input("modal-width-large", "n_confirm"),
    Input("modal-width-fluid", "n_confirm"),
    Input("modal-width-large", "n_cancel"),
    Input("modal-width-fluid", "n_cancel"),
    prevent_initial_call=True,
)
def control_width_modals(*_):
    responsive = {"xs": "90%", "sm": "80%", "md": "70%", "lg": "60%", "xl": "50%", "xxl": "40%"}
    return (
        ctx.triggered_id == "modal-width-large-open",
        ctx.triggered_id == "modal-width-fluid-open",
        responsive,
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
        time.sleep(2)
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

CONTROLLED_OPEN_JS = """
function (clicks, confirms) {
    const trigger = dash_clientside.callback_context.triggered_id;
    if (trigger?.endsWith("-open") && clicks) return true;
    return confirms ? false : dash_clientside.no_update;
}
"""

CONFIRM_OPEN_JS = "clicks => clicks ? true : dash_clientside.no_update"


def modal_open_source(*modal_ids, confirm=False):
    script = CONFIRM_OPEN_JS if confirm else CONTROLLED_OPEN_JS.strip()
    blocks = []
    for modal_id in modal_ids:
        confirms = "" if confirm else f'    Input("{modal_id}", "n_confirm"),\n'
        blocks.append(
            f'''app.clientside_callback(
    {script!r},
    Output("{modal_id}", "open"),
    Input("{modal_id}-open", "n_clicks"),
{confirms}    prevent_initial_call=True,
)'''
        )
    return "\n\n".join(blocks)


FOOTER_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.feedbackModal = dacfuncs.feedbackModal || {};
dacfuncs.feedbackModal.footer = function (_, buttons, options) {
    const h = window.React.createElement;
    return h(window.React.Fragment, null,
        h("details", { style: { display: "inline-block", marginInlineEnd: 12 } },
            h("summary", null, options.label), h("code", null, "footer(...)")),
        h(buttons.CancelBtn), h(buttons.OkBtn)
    );
};
"""

DRAG_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.feedbackModal = dacfuncs.feedbackModal || {};
dacfuncs.feedbackModal.draggable = function (panel) {
    let drag;
    return window.React.createElement("div", {
        onPointerDown(event) {
            if (event.button !== 0 || !event.target.closest(".dac-feedback-modal-drag-handle")) return;
            const node = event.currentTarget;
            const rect = node.getBoundingClientRect();
            drag = {
                id: event.pointerId, x: event.clientX, y: event.clientY, rect,
                left: Number(node.dataset.x || 0), top: Number(node.dataset.y || 0),
            };
            node.setPointerCapture(event.pointerId);
        },
        onPointerMove(event) {
            if (drag?.id !== event.pointerId) return;
            const node = event.currentTarget;
            const clamp = (value, min, max) => Math.max(min, Math.min(value, max));
            const x = drag.left + clamp(event.clientX - drag.x,
                -drag.rect.left, document.documentElement.clientWidth - drag.rect.right);
            const y = drag.top + clamp(event.clientY - drag.y,
                -drag.rect.top, document.documentElement.clientHeight - drag.rect.bottom);
            node.dataset.x = x;
            node.dataset.y = y;
            node.style.translate = `${x}px ${y}px`;
        },
        onLostPointerCapture() { drag = undefined; },
    }, panel);
};
"""

CONTEXT_CALLBACK = """
@app.callback(
    Output("modal-context", "open"),
    Output("modal-context", "content"),
    Input("modal-context-open", "n_clicks"),
    State("modal-context-value", "value"),
    prevent_initial_call=True,
)
def open_context(_, value):
    return True, value

@app.callback(
    Output("modal-context-result", "children"),
    Input("modal-context", "confirmed"),
    prevent_initial_call=True,
)
def show_context_result(confirmed):
    return no_update if confirmed is None else ("已确认" if confirmed else "已取消")
"""

LOCALE_CALLBACK = """
@app.callback(Output("modal-locale-provider", "locale"), Input("modal-locale-choice", "value"))
def set_modal_locale(locale):
    return locale
"""

MANUAL_CALLBACK = """
@app.callback(
    Output("modal-manual", "open"),
    Output("modal-manual", "children"),
    Output("modal-manual-timer", "disabled"),
    Output("modal-manual-timer", "n_intervals"),
    Input("modal-manual-open", "n_clicks"),
    Input("modal-manual-close", "n_clicks"),
    Input("modal-manual", "n_cancel"),
    Input("modal-manual-timer", "n_intervals"),
    prevent_initial_call=True,
)
def update_countdown(_, close_clicks, cancels, ticks):
    trigger = ctx.triggered_id
    label = "将在 {seconds} 秒后关闭"
    ticks = ticks or 0
    if trigger == "modal-manual-open":
        return True, label.format(seconds=5), False, 0
    if trigger == "modal-manual-timer" and 0 < ticks < 5:
        return no_update, label.format(seconds=5 - ticks), False, no_update
    if (trigger == "modal-manual-close" and close_clicks) or (trigger == "modal-manual" and cancels) or ticks >= 5:
        return False, no_update, True, 0
    return (no_update,) * 4
"""

CONFIRM_SAVE_CALLBACK = """
import time

@app.callback(
    Output("modal-confirm-save", "open"),
    Output("modal-confirm-save-error", "hidden"),
    Input("modal-confirm-save-open", "n_clicks"),
    Input("modal-confirm-save", "n_confirm"),
    State("modal-confirm-save-fail", "checked"),
    running=[(Output("modal-confirm-save", "confirmLoading"), True, False)],
    prevent_initial_call=True,
)
def save_confirmation(_, confirms, fail):
    if ctx.triggered_id == "modal-confirm-save-open":
        return True, True
    if confirms:
        time.sleep(1)
        return no_update if fail else False, not fail
    return no_update, no_update
"""

DEMOS = (
    DemoSpec(
        "modal-basic",
        "modal",
        "基本",
        "基础受控模态框",
        basic,
        python_callback=BASIC_CALLBACK,
    ),
    DemoSpec(
        "modal-custom-footer",
        "modal",
        "自定义页脚",
        "使用 Dash 组件替换默认页脚",
        custom_footer,
        python_callback=FOOTER_CALLBACK,
    ),
    DemoSpec(
        "modal-loading",
        "modal",
        "加载中",
        "先显示骨架屏，内容就绪后自动恢复正文。",
        loading,
        python_callback=LOADING_CALLBACK,
    ),
    DemoSpec(
        "modal-button-props",
        "modal",
        "自定义页脚按钮属性",
        "分别配置确定和取消按钮属性",
        button_props,
        python_callback=BUTTON_PROPS_CALLBACK,
    ),
    DemoSpec(
        "modal-width",
        "modal",
        "自定义模态框宽度",
        "对比固定宽度和按视口断点变化的宽度。",
        width,
        python_callback=WIDTH_CALLBACK,
    ),
    DemoSpec(
        "modal-confirm",
        "modal",
        "状态对话框",
        "用 ModalConfirm 演示信息、成功、警告和错误对话框，不调用 React 静态方法。",
        confirm_methods,
        python_callback=CONFIRM_CALLBACK,
    ),
    DemoSpec(
        "modal-async-close",
        "modal",
        "异步关闭",
        "回调执行期间自动切换确定按钮 loading 状态",
        async_close,
        python_callback=ASYNC_CALLBACK,
    ),
    DemoSpec(
        "modal-mask",
        "modal",
        "遮罩",
        "展示模糊遮罩、普通遮罩和无遮罩模式",
        mask,
        python_callback=MASK_CALLBACK,
    ),
    DemoSpec(
        "modal-semantic-style",
        "modal",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
        python_callback=STYLE_CALLBACK,
    ),
    DemoSpec(
        "modal-footer-render",
        "modal",
        "自定义页脚渲染函数",
        "使用命名渲染函数扩展页脚，并复用内置的确定和取消按钮。",
        footer_render,
        javascript=FOOTER_JS,
        python_callback=modal_open_source("modal-footer-render"),
    ),
    DemoSpec(
        "modal-context",
        "modal",
        "应用上下文",
        "局部 App 中的对话框继承主题和语言，Dash 回调读取作用域内的值并回显确认结果。",
        context_modal,
        python_callback=CONTEXT_CALLBACK,
    ),
    DemoSpec(
        "modal-locale",
        "modal",
        "国际化",
        "用 ConfigProvider 切换默认页脚文案的语言。",
        internationalization,
        python_callback=modal_open_source("modal-locale") + "\n\n" + LOCALE_CALLBACK,
    ),
    DemoSpec(
        "modal-manual",
        "modal",
        "手动更新和移除",
        "倒计时期间更新受控对话框，计时结束或点击按钮后关闭。",
        manual_update,
        python_callback=MANUAL_CALLBACK,
    ),
    DemoSpec(
        "modal-position",
        "modal",
        "自定义位置",
        "对比固定顶部距离和垂直居中。",
        position,
        python_callback=modal_open_source("modal-position-top", "modal-position-centered"),
    ),
    DemoSpec(
        "modal-draggable",
        "modal",
        "可拖拽对话框",
        "用 modalRender 包装对话框，拖动标题时限制在视口范围内。",
        draggable,
        javascript=DRAG_JS,
        python_callback=modal_open_source("modal-draggable"),
    ),
    DemoSpec(
        "modal-confirmation",
        "modal",
        "确认对话框",
        "对比普通确认、自定义按钮和禁用按钮；异步确认失败后可重试，成功则关闭。",
        confirmation,
        python_callback=(
            modal_open_source("modal-confirm-basic", "modal-confirm-delete", "modal-confirm-disabled", confirm=True)
            + "\n\n"
            + CONFIRM_SAVE_CALLBACK
        ),
    ),
    DemoSpec(
        "modal-route",
        "modal",
        "离开页面时销毁对话框",
        "在对话框内切换文档路由，受控对话框随原页面卸载，不会残留。",
        route_cleanup,
        python_callback=modal_open_source("modal-route"),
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
