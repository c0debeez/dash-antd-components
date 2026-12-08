from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec


def stack(children):
    return dac.Flex(children, vertical=True, gap="medium")


def basic():
    return dac.Alert(title="成功提示文字", type="success")


def styles():
    return stack(
        [
            dac.Alert(title="成功提示文字", type="success"),
            dac.Alert(title="信息提示文字", type="info"),
            dac.Alert(title="警告提示文字", type="warning"),
            dac.Alert(title="错误提示文字", type="error"),
        ]
    )


def filled():
    return stack(
        [
            dac.Alert(title="信息提示文字", type="info", variant="filled"),
        ]
    )


def closable():
    return stack(
        [
            dac.Alert(
                title="点击关闭按钮",
                id="alert-closable",
                type="warning",
                closable={
                    "closeIcon": dac.Icon(icon="close-outlined"),
                    "aria-label": "关闭",
                },
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "n_close=0\nn_after_close=0",
                            id="alert-closable-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ]
    )


def description():
    return stack(
        [
            dac.Alert(
                title="成功提示",
                description="操作已经完成，相关数据已成功保存。",
                type="success",
            ),
            dac.Alert(
                title="信息提示",
                description="这里可以放置更完整的辅助说明。",
                type="info",
            ),
            dac.Alert(
                title="警告提示",
                description="请确认输入内容后再继续操作。",
                type="warning",
            ),
            dac.Alert(
                title="错误提示",
                description="请求处理失败，请稍后重试。",
                type="error",
            ),
        ]
    )


def icons():
    return stack(
        [
            dac.Alert(title="成功提示", type="success", showIcon=True),
            dac.Alert(title="信息提示", type="info", showIcon=True),
            dac.Alert(title="警告提示", type="warning", showIcon=True, closable=True),
            dac.Alert(title="错误提示", type="error", showIcon=True),
            dac.Alert(
                title="包含辅助说明",
                description="显示图标时，说明文字会与标题保持清晰的层级关系。",
                type="success",
                showIcon=True,
            ),
        ]
    )


def banner():
    return stack(
        [
            dac.Alert(title="系统维护通知", banner=True),
            dac.Alert(title="可关闭的顶部公告", banner=True, closable=True),
            dac.Alert(title="不显示图标的公告", banner=True, showIcon=False),
            dac.Alert(title="服务暂时不可用", banner=True, type="error"),
        ]
    )


def custom_icon():
    icon = dac.Icon(icon="smile-outlined")
    return stack(
        [
            dac.Alert(icon=icon, title="showIcon=False", type="success"),
            dac.Alert(icon=icon, title="自定义成功图标", type="success", showIcon=True),
            dac.Alert(icon=icon, title="自定义信息图标", type="info", showIcon=True),
            dac.Alert(icon=icon, title="自定义警告图标", type="warning", showIcon=True),
            dac.Alert(icon=icon, title="自定义错误图标", type="error", showIcon=True),
        ]
    )


def loop_banner():
    return dac.Carousel(
        [html.Div(dac.Alert(title=title, banner=True)) for title in ("系统维护通知", "服务已恢复", "请查看最新公告")],
        autoplay=True,
        autoplaySpeed=3000,
        pauseOnHover=True,
        pauseOnFocus=True,
        dots=False,
    )


def removable_alert():
    return dac.Alert(
        id="alert-smooth-notice",
        key="initial",
        title="成功提示文字",
        type="success",
        closable=True,
        n_after_close=0,
    )


def smooth_close():
    return stack(
        [
            html.Div(removable_alert(), id="alert-smooth-slot"),
            dac.Button("重新显示", id="alert-smooth-reopen", disabled=True, style={"alignSelf": "start"}),
        ]
    )


def error_fallback():
    return stack(
        [
            dac.Space(
                [
                    dac.Button("模拟操作失败", id="alert-fallback-fail", danger=True),
                    dac.Button("重试", id="alert-fallback-retry"),
                ]
            ),
            html.Div(
                dac.Alert(
                    title="操作失败",
                    description="无法加载内容，请重试。",
                    showIcon=True,
                    type="error",
                ),
                id="alert-fallback-message",
                hidden=True,
            ),
        ]
    )


def actions():
    return stack(
        [
            dac.Alert(
                title="操作成功",
                type="success",
                showIcon=True,
                action=dac.Button("撤销", type="text", size="small"),
                closable=True,
            ),
            dac.Alert(
                title="处理失败",
                description="请求未完成，可以查看详细信息后重新提交。",
                type="error",
                showIcon=True,
                action=dac.Button("详情", danger=True, size="small"),
            ),
            dac.Alert(
                title="是否接受新的配置？",
                description="操作区也可以放置多个纵向排列的按钮。",
                type="info",
                action=dac.Flex(
                    [
                        dac.Button("接受", type="primary", size="small", block=True),
                        dac.Button("拒绝", danger=True, ghost=True, size="small", block=True),
                    ],
                    vertical=True,
                    gap="small",
                    style={"minWidth": 80},
                ),
            ),
        ]
    )


def title_alignment():
    first_line_styles = {
        "root": {"alignItems": "flex-start"},
        "icon": {"marginBlockStart": 4},
        "actions": {"marginBlockStart": 0},
        "close": {"marginBlockStart": 5},
    }
    title = "当容器宽度较小时，较长的警告标题会自动换行并保持首行对齐。"
    return dac.Flex(
        [
            dac.Alert(
                title=title,
                type="info",
                showIcon=True,
                closable=True,
                styles=first_line_styles,
            ),
            dac.Alert(
                title=title,
                type="success",
                showIcon=True,
                closable=True,
                action=dac.Button("操作", type="text", size="small"),
                styles=first_line_styles,
            ),
        ],
        vertical=True,
        gap="medium",
        style={"maxWidth": 420},
    )


def semantic_style():
    return stack(
        [
            dac.Alert(
                title="对象样式",
                type="info",
                showIcon=True,
                classNames={
                    "root": "rounded border-2 border-dashed border-[var(--ant-color-primary-border)]",
                },
                styles={
                    "icon": {"fontSize": 18},
                    "section": {"fontWeight": 500},
                },
                action=dac.Button("操作", size="small"),
            ),
            dac.Alert(
                title="Python 样式",
                type="success",
                showIcon=True,
                styles={
                    "root": {"backgroundColor": "var(--ant-color-success-bg)", "borderColor": "var(--ant-color-success-border)"},
                    "icon": {"color": "var(--ant-color-success)"},
                },
            ),
        ]
    )


def dash_state():
    return stack(
        [
            dac.Alert(
                title="关闭后查看 Dash 状态",
                description="n_close 在触发关闭时更新，n_after_close 在关闭动画结束后更新。",
                id="alert-state",
                type="warning",
                showIcon=True,
                closable=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "n_close=0\nn_after_close=0",
                            id="alert-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ]
    )


CLOSABLE_CALLBACK = """
@app.callback(
    Output("alert-closable-output", "code"),
    Input("alert-closable", "n_close"),
    Input("alert-closable", "n_after_close"),
)
def show_alert_close_state(n_close, n_after_close):
    return f"n_close={n_close}\\nn_after_close={n_after_close}"
"""

STATE_CALLBACK = """
@app.callback(
    Output("alert-state-output", "code"),
    Input("alert-state", "n_close"),
    Input("alert-state", "n_after_close"),
)
def show_alert_state(n_close, n_after_close):
    return f"n_close={n_close}\\nn_after_close={n_after_close}"
"""

SMOOTH_CALLBACK = """
@app.callback(
    Output("alert-smooth-slot", "children"),
    Output("alert-smooth-reopen", "disabled"),
    Input("alert-smooth-notice", "n_after_close", allow_optional=True),
    Input("alert-smooth-reopen", "n_clicks"),
    prevent_initial_call=True,
)
def restore_alert(closes, clicks):
    if ctx.triggered_id == "alert-smooth-reopen" and clicks:
        notice = removable_alert()
        notice.key = f"alert-{clicks}"
        return notice, True
    if closes:
        return None, False
    return no_update, no_update
"""

FALLBACK_CALLBACK = """
@app.callback(
    Output("alert-fallback-message", "hidden"),
    Input("alert-fallback-fail", "n_clicks"),
    Input("alert-fallback-retry", "n_clicks"),
    prevent_initial_call=True,
)
def set_error_fallback(_, __):
    return ctx.triggered_id == "alert-fallback-retry"
"""

DEMOS = (
    DemoSpec("alert-basic", "alert", "基本", "最简单的成功提示", basic),
    DemoSpec("alert-style", "alert", "四种样式", "支持成功、信息、警告和错误四种类型", styles),
    DemoSpec("alert-filled", "alert", "无边框", "使用 filled 变体显示无边框提示。", filled),
    DemoSpec(
        "alert-closable",
        "alert",
        "可关闭的警告提示",
        "通过 closable 配置关闭图标，并监听关闭过程",
        closable,
        python_callback=CLOSABLE_CALLBACK,
    ),
    DemoSpec("alert-description", "alert", "辅助性文字", "使用 description 展示更完整的说明", description),
    DemoSpec("alert-icon", "alert", "图标", "通过 showIcon 显示与状态匹配的图标", icons),
    DemoSpec("alert-banner", "alert", "顶部公告", "使用 banner 展示页面级公告", banner),
    DemoSpec("alert-loop-banner", "alert", "轮播公告", "多条公告自动轮换，悬停时暂停。", loop_banner),
    DemoSpec(
        "alert-smooth-close",
        "alert",
        "平滑地卸载",
        "等待关闭动画完成后卸载提示，随后可以重新显示。",
        smooth_close,
        python_callback=SMOOTH_CALLBACK,
    ),
    DemoSpec(
        "alert-error-fallback",
        "alert",
        "错误提示与恢复",
        "用 Dash 回调显示可重试的错误提示，不捕获 React 渲染异常。",
        error_fallback,
        python_callback=FALLBACK_CALLBACK,
    ),
    DemoSpec("alert-custom-icon", "alert", "自定义图标", "传入 Dash Icon 替换默认状态图标", custom_icon),
    DemoSpec("alert-action", "alert", "操作", "在警告提示中放置单个或多个操作按钮", actions),
    DemoSpec(
        "alert-title-alignment",
        "alert",
        "自定义标题对齐",
        "通过语义样式让换行标题的图标、操作和关闭按钮对齐首行",
        title_alignment,
    ),
    DemoSpec(
        "alert-style-class",
        "alert",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "alert-dash-state",
        "alert",
        "Dash 状态回调",
        "区分关闭触发和关闭动画完成两个时机",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
