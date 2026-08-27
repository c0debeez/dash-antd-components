from __future__ import annotations

from dash import Input, Output

import dash_antd_components as dac

from ..spec import DemoSpec


def _stack(children):
    return dac.Flex(children, vertical=True, gap="medium")


def basic():
    return dac.Alert(title="成功提示文字", type="success")


def styles():
    return _stack(
        [
            dac.Alert(title="成功提示文字", type="success"),
            dac.Alert(title="信息提示文字", type="info"),
            dac.Alert(title="警告提示文字", type="warning"),
            dac.Alert(title="错误提示文字", type="error"),
        ]
    )


def filled():
    return _stack(
        [
            dac.Alert(title="描边样式", type="info", variant="outlined"),
            dac.Alert(title="填充样式", type="info", variant="filled"),
        ]
    )


def closable():
    return _stack(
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
                        "children": dac.Prism(
                            "n_close=0\nn_after_close=0",
                            id="alert-closable-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ]
    )


def description():
    return _stack(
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
    return _stack(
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
    return _stack(
        [
            dac.Alert(title="系统维护通知", banner=True),
            dac.Alert(title="可关闭的顶部公告", banner=True, closable=True),
            dac.Alert(title="不显示图标的公告", banner=True, showIcon=False),
            dac.Alert(title="服务暂时不可用", banner=True, type="error"),
        ]
    )


def custom_icon():
    icon = dac.Icon(icon="smile-outlined")
    return _stack(
        [
            dac.Alert(icon=icon, title="showIcon=False", type="success"),
            dac.Alert(icon=icon, title="自定义成功图标", type="success", showIcon=True),
            dac.Alert(icon=icon, title="自定义信息图标", type="info", showIcon=True),
            dac.Alert(icon=icon, title="自定义警告图标", type="warning", showIcon=True),
            dac.Alert(icon=icon, title="自定义错误图标", type="error", showIcon=True),
        ]
    )


def actions():
    return _stack(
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


def error_boundary():
    return dac.AlertErrorBoundary(
        dac.Flex(
            [
                dac.Button("受错误边界保护的子组件", danger=True),
                dac.Text("AlertErrorBoundary 会捕获子组件渲染阶段的 React 错误。", type="secondary"),
            ],
            vertical=True,
            gap="small",
            align="start",
        ),
        title="组件渲染失败",
        description="请刷新页面或联系管理员。",
    )


def semantic_style():
    return _stack(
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
                title="函数样式",
                type="success",
                showIcon=True,
                styles={"function": "alert.semanticStyles"},
            ),
        ]
    )


def dash_state():
    return _stack(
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
                        "children": dac.Prism(
                            "n_close=0\nn_after_close=0",
                            id="alert-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ]
    )


ALERT_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.alert = dacfuncs.alert || {};

dacfuncs.alert.semanticStyles = function (info) {
    const type = info && info.props ? info.props.type : undefined;
    if (type === "success") {
        return {
            root: {
                backgroundColor: "var(--ant-color-success-bg)",
                borderColor: "var(--ant-color-success-border)"
            },
            icon: { color: "var(--ant-color-success)" }
        };
    }
    return {};
};
"""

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


DEMOS = (
    DemoSpec("alert-basic", "alert", "基本", "最简单的成功提示", basic),
    DemoSpec("alert-style", "alert", "四种样式", "支持成功、信息、警告和错误四种类型", styles),
    DemoSpec("alert-filled", "alert", "样式变体", "使用 variant 切换描边和填充样式", filled),
    DemoSpec(
        "alert-closable",
        "alert",
        "可关闭的警告提示",
        "通过 closable 配置关闭图标，并监听关闭过程",
        closable,
        python_callback=CLOSABLE_CALLBACK,
        source="dash",
    ),
    DemoSpec("alert-description", "alert", "辅助性文字", "使用 description 展示更完整的说明", description),
    DemoSpec("alert-icon", "alert", "图标", "通过 showIcon 显示与状态匹配的图标", icons),
    DemoSpec("alert-banner", "alert", "顶部公告", "使用 banner 展示页面级公告", banner),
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
        "alert-error-boundary",
        "alert",
        "React 错误处理",
        "AlertErrorBoundary 为子组件提供统一的 React 错误回退界面",
        error_boundary,
    ),
    DemoSpec(
        "alert-style-class",
        "alert",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象及命名浏览器函数",
        semantic_style,
        javascript=ALERT_JS,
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


def register_callbacks(app):
    @app.callback(
        Output("alert-closable-output", "code"),
        Input("alert-closable", "n_close"),
        Input("alert-closable", "n_after_close"),
    )
    def show_alert_close_state(n_close, n_after_close):
        return f"n_close={n_close}\nn_after_close={n_after_close}"

    @app.callback(
        Output("alert-state-output", "code"),
        Input("alert-state", "n_close"),
        Input("alert-state", "n_after_close"),
    )
    def show_alert_state(n_close, n_after_close):
        return f"n_close={n_close}\nn_after_close={n_after_close}"
