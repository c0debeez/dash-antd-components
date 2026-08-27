from __future__ import annotations

import time

from dash import Input, Output, State, ctx, no_update

import dash_antd_components as dac

from ..spec import DemoSpec

PLACEMENTS = (
    "topLeft",
    "top",
    "topRight",
    "leftTop",
    "left",
    "leftBottom",
    "rightTop",
    "right",
    "rightBottom",
    "bottomLeft",
    "bottom",
    "bottomRight",
)


def basic():
    return dac.Popconfirm(
        dac.Button("删除"),
        title="删除任务",
        description="确定要删除这个任务吗？",
        okText="确定",
        cancelText="取消",
    )


def locale():
    return dac.Popconfirm(
        dac.Button("Delete"),
        title="Delete the task",
        description="Are you sure you want to delete this task?",
        okText="Yes",
        cancelText="No",
    )


def placement():
    return dac.Flex(
        [
            dac.Popconfirm(
                dac.Button(placement),
                title="确定执行此操作吗？",
                placement=placement,
                arrow={"pointAtCenter": True},
            )
            for placement in PLACEMENTS
        ],
        gap="small",
        wrap=True,
        style={"maxWidth": 680},
    )


def conditional():
    return dac.Flex(
        [
            dac.Switch(
                id="popconfirm-condition-switch",
                checked=False,
                checkedChildren="直接执行",
                unCheckedChildren="需要确认",
            ),
            dac.Popconfirm(
                dac.Button("删除任务", id="popconfirm-condition-button", danger=True),
                id="popconfirm-condition",
                title="删除任务",
                description="确定要删除这个任务吗？",
                disabled=False,
            ),
            dac.Text("等待操作", id="popconfirm-condition-output", type="secondary"),
        ],
        gap="medium",
        wrap=True,
        align="center",
    )


def custom_icon():
    return dac.Popconfirm(
        dac.Button("删除"),
        title="删除任务",
        description="此操作无法撤销。",
        icon=dac.Icon(icon="question-circle-outlined", style={"color": "var(--ant-color-danger)"}),
    )


def async_close():
    return dac.Flex(
        [
            dac.Popconfirm(
                dac.Button("打开异步确认框", type="primary"),
                id="popconfirm-async",
                title="提交更改",
                description="确认后将模拟服务端处理。",
                open=False,
                okButtonProps={"loading": False},
            ),
            dac.Text("尚未提交", id="popconfirm-async-output", type="secondary"),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def trigger_and_accessibility():
    return dac.Space(
        [
            dac.Popconfirm(
                dac.Button("点击或聚焦"),
                title="键盘可访问的确认框",
                trigger=["click", "focus"],
            ),
            dac.Popconfirm(
                dac.Button("已禁用"),
                title="不会显示",
                disabled=True,
            ),
        ],
        wrap=True,
    )


def semantic_style():
    return dac.Space(
        [
            dac.Popconfirm(
                dac.Button("对象样式"),
                title="对象样式",
                description="使用 styles 直接设置语义结构。",
                classNames={"root": "popconfirm-semantic-root"},
                styles={
                    "container": {
                        "border": "2px dashed var(--ant-color-primary)",
                    },
                    "title": {"color": "var(--ant-color-primary)"},
                },
            ),
            dac.Popconfirm(
                dac.Button("函数样式"),
                title="函数样式",
                description="根据组件属性返回样式。",
                classNames={"function": "popconfirm.semanticClassNames"},
                styles={"function": "popconfirm.semanticStyles"},
            ),
        ],
        wrap=True,
    )


def dash_state():
    return dac.Flex(
        [
            dac.Popconfirm(
                dac.Button("执行操作"),
                id="popconfirm-state",
                title="确认操作",
                description="选择确认、取消，或点击气泡内容。",
                open=False,
                persistence=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "open=False\nn_confirm=0\nn_cancel=0\nn_popup_clicks=0",
                            id="popconfirm-state-output",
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


POPCONFIRM_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.popconfirm = dacfuncs.popconfirm || {};

dacfuncs.popconfirm.semanticClassNames = function () {
    return {
        root: "popconfirm-semantic-function-root",
        container: "popconfirm-semantic-function-container"
    };
};

dacfuncs.popconfirm.semanticStyles = function () {
    return {
        container: {
            border: "2px dashed var(--ant-color-success)",
            boxShadow: "var(--ant-box-shadow-secondary)"
        },
        title: { color: "var(--ant-color-success)" }
    };
};"""

CONDITIONAL_CALLBACK = """@app.callback(
    Output("popconfirm-condition", "disabled"),
    Input("popconfirm-condition-switch", "checked"),
)
def set_direct_execution(direct):
    return direct


@app.callback(
    Output("popconfirm-condition-output", "children"),
    Input("popconfirm-condition-button", "n_clicks"),
    Input("popconfirm-condition", "n_confirm"),
    State("popconfirm-condition-switch", "checked"),
    prevent_initial_call=True,
)
def show_conditional_result(_, confirms, direct):
    if ctx.triggered_id == "popconfirm-condition-button" and direct:
        return "已直接执行"
    if ctx.triggered_id == "popconfirm-condition":
        return f"已确认执行 {confirms} 次"
    return no_update
"""

ASYNC_CALLBACK = """@app.callback(
    Output("popconfirm-async", "open"),
    Output("popconfirm-async-output", "children"),
    Input("popconfirm-async", "n_confirm"),
    prevent_initial_call=True,
    running=[
        (Output("popconfirm-async", "okButtonProps"), {"loading": True}, {"loading": False}),
    ],
)
def submit_popconfirm(_):
    time.sleep(1)
    return False, "提交成功"
"""

STATE_CALLBACK = """@app.callback(
    Output("popconfirm-state-output", "code"),
    Input("popconfirm-state", "open"),
    Input("popconfirm-state", "n_confirm"),
    Input("popconfirm-state", "n_cancel"),
    Input("popconfirm-state", "n_popup_clicks"),
)
def show_popconfirm_state(opened, confirms, cancels, popup_clicks):
    return (
        f"open={opened!r}\\n"
        f"n_confirm={confirms or 0}\\n"
        f"n_cancel={cancels or 0}\\n"
        f"n_popup_clicks={popup_clicks or 0}"
    )
"""

DEMOS = (
    DemoSpec(
        "popconfirm-basic",
        "popconfirm",
        "基本",
        "最简单的确认框，同时显示标题和详细描述",
        basic,
    ),
    DemoSpec(
        "popconfirm-locale",
        "popconfirm",
        "国际化",
        "通过 okText 和 cancelText 自定义按钮文字",
        locale,
    ),
    DemoSpec(
        "popconfirm-placement",
        "popconfirm",
        "位置",
        "支持十二个方向，并可让箭头指向目标中心",
        placement,
        wide=True,
    ),
    DemoSpec(
        "popconfirm-conditional",
        "popconfirm",
        "条件触发",
        "根据业务条件决定直接执行或显示确认框",
        conditional,
        python_callback=CONDITIONAL_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "popconfirm-custom-icon",
        "popconfirm",
        "自定义图标",
        "通过 icon 自定义确认框图标",
        custom_icon,
    ),
    DemoSpec(
        "popconfirm-async",
        "popconfirm",
        "异步关闭",
        "确认后显示加载状态，等待 Dash 回调完成再关闭",
        async_close,
        python_callback=ASYNC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "popconfirm-trigger",
        "popconfirm",
        "触发方式与无障碍",
        "组合 click 和 focus 触发以支持键盘访问",
        trigger_and_accessibility,
    ),
    DemoSpec(
        "popconfirm-semantic-style",
        "popconfirm",
        "自定义语义结构的样式和类",
        "通过对象或命名浏览器函数定制语义结构",
        semantic_style,
        javascript=POPCONFIRM_JS,
    ),
    DemoSpec(
        "popconfirm-dash-state",
        "popconfirm",
        "Dash 状态回调",
        "区分显隐、确认、取消和气泡点击事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(Output("popconfirm-condition", "disabled"), Input("popconfirm-condition-switch", "checked"))
    def set_direct_execution(direct):
        return direct

    @app.callback(
        Output("popconfirm-condition-output", "children"),
        Input("popconfirm-condition-button", "n_clicks"),
        Input("popconfirm-condition", "n_confirm"),
        State("popconfirm-condition-switch", "checked"),
        prevent_initial_call=True,
    )
    def show_conditional_result(_, confirms, direct):
        if ctx.triggered_id == "popconfirm-condition-button" and direct:
            return "已直接执行"
        if ctx.triggered_id == "popconfirm-condition":
            return f"已确认执行 {confirms} 次"
        return no_update

    @app.callback(
        Output("popconfirm-async", "open"),
        Output("popconfirm-async-output", "children"),
        Input("popconfirm-async", "n_confirm"),
        prevent_initial_call=True,
        running=[(Output("popconfirm-async", "okButtonProps"), {"loading": True}, {"loading": False})],
    )
    def submit_popconfirm(_):
        time.sleep(1)
        return False, "提交成功"

    @app.callback(
        Output("popconfirm-state-output", "code"),
        Input("popconfirm-state", "open"),
        Input("popconfirm-state", "n_confirm"),
        Input("popconfirm-state", "n_cancel"),
        Input("popconfirm-state", "n_popup_clicks"),
    )
    def show_popconfirm_state(opened, confirms, cancels, popup_clicks):
        return f"open={opened!r}\nn_confirm={confirms or 0}\nn_cancel={cancels or 0}\nn_popup_clicks={popup_clicks or 0}"
