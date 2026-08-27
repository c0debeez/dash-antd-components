from __future__ import annotations

from typing import Any, Literal

from dash import Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec

STEPS_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
var dac = window.dash_antd_components;
dacfuncs.steps = dacfuncs.steps || {};

dacfuncs.steps.customDot = function (dot, info, options, context) {
    var item = info && info.item ? info.item : {};
    var props = context && context.props ? context.props : {};
    var index = info && typeof info.index === "number" ? info.index : 0;
    var current = typeof props.current === "number" ? props.current : 0;
    var initial = typeof props.initial === "number" ? props.initial : 0;
    var stepIndex = initial + index;
    var status = item.status || (info && info.status);
    if (!status) {
        status = stepIndex < current
            ? "finish"
            : stepIndex === current
                ? (props.status || "process")
                : "wait";
    }
    return React.createElement(
        dac.Tooltip,
        { title: "step " + index + " status: " + status },
        dot
    );
};

dacfuncs.steps.semanticStyles = function (info) {
    if (info && info.props && info.props.type === "navigation") {
        return {
            root: {
                borderColor: "#1890ff"
            }
        };
    }
    return {};
};"""

BASIC_ITEMS = [
    {"title": "已完成", "content": "这是内容"},
    {"title": "进行中", "content": "这是内容", "subTitle": "剩余 00:00:08"},
    {"title": "等待中", "content": "这是内容"},
]

STEP_ITEMS = [
    {"title": "步骤 1", "content": "这是内容"},
    {"title": "步骤 2", "content": "这是内容"},
    {"title": "步骤 3", "content": "这是内容"},
]

INLINE_ITEMS = [{"title": f"步骤 {index}", "subTitle": "副标题", "content": f"这是步骤 {index}"} for index in range(1, 6)]


def basic():
    return dac.Flex(
        [
            dac.Steps(current=1, items=BASIC_ITEMS),
            dac.Steps(current=1, items=BASIC_ITEMS, variant="outlined"),
            dac.Steps(current=1, items=BASIC_ITEMS, size="small"),
            dac.Steps(current=1, items=BASIC_ITEMS, size="small", variant="outlined"),
        ],
        vertical=True,
        gap="large",
    )


def error():
    return dac.Steps(current=1, status="error", items=BASIC_ITEMS)


def vertical():
    return dac.Flex(
        [
            html.Div(dac.Steps(orientation="vertical", current=1, items=BASIC_ITEMS), style={"flex": 1}),
            html.Div(
                dac.Steps(orientation="vertical", current=1, items=BASIC_ITEMS, size="small"),
                style={"flex": 1},
            ),
        ],
        gap="medium",
        wrap="wrap",
    )


def clickable():
    return dac.Flex(
        [
            dac.Steps(
                id="steps-clickable-horizontal",
                current=0,
                clickable=True,
                items=STEP_ITEMS,
            ),
            dac.Divider(),
            dac.Steps(
                id="steps-clickable-vertical",
                current=0,
                clickable=True,
                orientation="vertical",
                items=STEP_ITEMS,
                style={"maxWidth": 420},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def panel():
    shared: dict[str, Any] = {
        "type": "panel",
        "current": 0,
        "clickable": True,
        "items": [
            {"title": "步骤 1", "subTitle": "00:00", "content": "这是内容"},
            {"title": "步骤 2", "content": "这是内容", "status": "error"},
            {"title": "步骤 3", "content": "这是内容"},
        ],
    }
    return dac.Flex(
        [
            dac.Steps(id="steps-panel-filled", **shared),
            dac.Steps(
                id="steps-panel-outlined",
                **shared,
                size="small",
                variant="outlined",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def icon():
    return dac.Steps(
        items=[
            {"title": "登入", "status": "finish", "icon": dac.Icon(icon="user-outlined")},
            {"title": "验证", "status": "finish", "icon": dac.Icon(icon="solution-outlined")},
            {"title": "支付", "status": "process", "icon": dac.Icon(icon="loading-outlined")},
            {"title": "完成", "status": "wait", "icon": dac.Icon(icon="smile-outlined")},
        ]
    )


def title_placement():
    return dac.Flex(
        [
            dac.Steps(current=1, titlePlacement="vertical", items=BASIC_ITEMS, ellipsis=True),
            dac.Steps(current=1, percent=60, titlePlacement="vertical", items=BASIC_ITEMS),
            dac.Steps(current=1, percent=80, size="small", titlePlacement="vertical", items=BASIC_ITEMS),
        ],
        vertical=True,
        gap="large",
    )


def max_count():
    aria_props: dict[str, Any] = {"aria-label": "步骤数量"}
    return dac.Flex(
        [
            dac.Title("步骤数量", level=5, style={"margin": 0}),
            dac.Steps(
                id="steps-max-count-steps",
                current=3,
                maxCount=5,
                items=[{"title": f"步骤 {index}"} for index in range(1, 8)],
            ),
            dac.Flex(
                [
                    dac.Button(
                        icon=dac.Icon(icon="left-outlined"),
                        id="steps-max-count-prev",
                    ),
                    dac.InputNumber(
                        id="steps-max-count-input",
                        min=3,
                        max=7,
                        value=7,
                        style={"width": 120},
                        **aria_props,
                    ),
                    dac.Button(
                        icon=dac.Icon(icon="right-outlined"),
                        id="steps-max-count-next",
                        disabled=False,
                    ),
                ],
                gap="small",
                align="center",
                style={"alignSelf": "center"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def progress_dot():
    shared: dict[str, Any] = {"type": "dot", "current": 1, "items": BASIC_ITEMS}
    return dac.Flex(
        [
            dac.Steps(**shared),
            dac.Steps(**shared, variant="outlined"),
            dac.Divider(),
            dac.Flex(
                [
                    dac.Steps(**shared, orientation="vertical", style={"flex": "auto"}),
                    dac.Steps(
                        **shared,
                        orientation="vertical",
                        variant="outlined",
                        style={"flex": "auto"},
                    ),
                ],
                gap="medium",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def custom_progress_dot():
    return dac.Steps(
        current=1,
        type="dot",
        iconRender={"function": "steps.customDot"},
        items=[
            {"title": "已完成"},
            {"title": "进行中"},
            {"title": "等待中"},
            {"title": "等待中"},
        ],
    )


def navigation():
    return dac.Flex(
        [
            dac.Steps(
                id="steps-navigation-small",
                type="navigation",
                size="small",
                current=0,
                clickable=True,
                items=[
                    {
                        "title": "步骤 1",
                        "subTitle": "00:00:05",
                        "status": "finish",
                        "content": "这是内容",
                    },
                    {
                        "title": "步骤 2",
                        "subTitle": "00:01:02",
                        "status": "process",
                        "content": "这是内容",
                    },
                    {
                        "title": "步骤 3",
                        "subTitle": "等待很长时间",
                        "status": "wait",
                        "content": "这是内容",
                    },
                ],
            ),
            dac.Steps(
                id="steps-navigation-default",
                type="navigation",
                current=0,
                clickable=True,
                items=[
                    {"status": "finish", "title": "步骤 1"},
                    {"status": "process", "title": "步骤 2"},
                    {"status": "wait", "title": "步骤 3"},
                    {"status": "wait", "title": "步骤 4"},
                ],
            ),
            dac.Steps(
                id="steps-navigation-disabled",
                type="navigation",
                size="small",
                current=0,
                clickable=True,
                items=[
                    {"status": "finish", "title": "完成 1"},
                    {"status": "finish", "title": "完成 2"},
                    {"status": "process", "title": "当前处理"},
                    {"status": "wait", "title": "等待", "disabled": True},
                ],
            ),
        ],
        vertical=True,
        gap="large",
    )


def inline():
    records: tuple[tuple[str, int, Literal["error"] | None], ...] = (
        ("Ant Design 标题 1", 0, None),
        ("Ant Design 标题 2", 1, "error"),
        ("Ant Design 标题 3", 2, None),
        ("Ant Design 标题 4", 1, None),
    )
    return html.Div(
        [
            html.Div(
                [
                    dac.Flex(
                        [
                            dac.Avatar(
                                src=f"https://api.dicebear.com/10.x/lorelei/svg?seed={index}",
                            ),
                            dac.Flex(
                                [
                                    dac.Link(title, href="https://ant.design", target="_blank"),
                                    dac.Text(
                                        "Ant Design 是一套面向企业级后台应用的设计语言，由蚂蚁用户体验技术部打磨",
                                        type="secondary",
                                    ),
                                ],
                                vertical=True,
                                gap=2,
                            ),
                        ],
                        align="center",
                        gap="small",
                        style={"minWidth": 280},
                    ),
                    dac.Steps(
                        type="inline",
                        current=current,
                        status=status,
                        items=STEP_ITEMS,
                        style={"flex": 1, "marginTop": 8},
                    ),
                ],
                className=(
                    "flex flex-col gap-4 border-b border-solid border-[var(--ant-color-split)] "
                    "py-4 lg:flex-row lg:items-center lg:justify-between"
                ),
            )
            for index, (title, current, status) in enumerate(records)
        ]
    )


def inline_variant():
    return dac.Flex(
        [
            dac.Steps(type="inline", current=1, items=INLINE_ITEMS),
            dac.Steps(
                type="inline",
                current=4,
                items=INLINE_ITEMS,
                status="finish",
                styles={
                    "itemTitle": {"color": "var(--ant-color-primary-text)"},
                    "itemSubtitle": {"color": "var(--ant-color-primary-text-active)"},
                    "itemRail": {"background": "var(--ant-color-text-disabled)"},
                },
            ),
            dac.Steps(type="inline", current=1, items=INLINE_ITEMS[2:], offset=2),
        ],
        vertical=True,
    )


def semantic_style():
    shared: dict[str, Any] = {
        "items": BASIC_ITEMS,
        "current": 1,
        "classNames": {
            "root": (
                "rounded-[var(--ant-border-radius)] border-2 border-dashed "
                "border-[var(--ant-color-border)] p-[var(--ant-padding)]"
            )
        },
    }
    return dac.Flex(
        [
            dac.Steps(
                **shared,
                styles={
                    "itemIcon": {"borderRadius": "30%"},
                    "itemContent": {"fontStyle": "italic"},
                },
            ),
            dac.Steps(
                **shared,
                type="navigation",
                styles={"function": "steps.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Steps(
                id="steps-state-demo",
                current=0,
                persistence=True,
                persisted_props=["current"],
                persistence_type="local",
                clickable=True,
                items=STEP_ITEMS,
            ),
            dac.Text("current=0, value=0", id="steps-state-output", type="secondary"),
        ],
        vertical=True,
        gap="medium",
    )


STATE_CALLBACK = """
@app.callback(
    Output("steps-state-output", "children"),
    Input("steps-state-demo", "current"),
    Input("steps-state-demo", "value"),
)
def show_steps_state(current, changes):
    return f"current={current}, value={changes or 0}"
"""

MAX_COUNT_CALLBACK = """
@app.callback(
    Output("steps-max-count-steps", "items"),
    Output("steps-max-count-steps", "current"),
    Output("steps-max-count-prev", "disabled"),
    Output("steps-max-count-next", "disabled"),
    Input("steps-max-count-input", "value"),
    Input("steps-max-count-prev", "n_clicks"),
    Input("steps-max-count-next", "n_clicks"),
    State("steps-max-count-steps", "current"),
)
def update_max_count(count, _prev_clicks, _next_clicks, current):
    count = int(count or 3)
    if ctx.triggered_id == "steps-max-count-prev":
        current = max((current or 0) - 1, 0)
    elif ctx.triggered_id == "steps-max-count-next":
        current = min((current or 0) + 1, count - 1)
    else:
        current = (count - 1) // 2

    items = [{"title": f"步骤 {index}"} for index in range(1, count + 1)]
    return items, current, current <= 0, current >= count - 1
"""

CLICKABLE_CALLBACK = """
@app.callback(
    Output("steps-clickable-horizontal", "current"),
    Output("steps-clickable-vertical", "current"),
    Input("steps-clickable-horizontal", "current"),
    Input("steps-clickable-vertical", "current"),
    prevent_initial_call=True,
)
def sync_clickable_steps(horizontal, vertical):
    current = horizontal if ctx.triggered_id == "steps-clickable-horizontal" else vertical
    return current, current
"""

PANEL_CALLBACK = """
@app.callback(
    Output("steps-panel-filled", "current"),
    Output("steps-panel-outlined", "current"),
    Input("steps-panel-filled", "current"),
    Input("steps-panel-outlined", "current"),
    prevent_initial_call=True,
)
def sync_panel_steps(filled, outlined):
    current = filled if ctx.triggered_id == "steps-panel-filled" else outlined
    return current, current
"""

NAVIGATION_CALLBACK = """
@app.callback(
    Output("steps-navigation-small", "current"),
    Output("steps-navigation-default", "current"),
    Output("steps-navigation-disabled", "current"),
    Input("steps-navigation-small", "current"),
    Input("steps-navigation-default", "current"),
    Input("steps-navigation-disabled", "current"),
    prevent_initial_call=True,
)
def sync_navigation_steps(small, default, disabled):
    current = {
        "steps-navigation-small": small,
        "steps-navigation-default": default,
        "steps-navigation-disabled": disabled,
    }[ctx.triggered_id]
    return current, current, current
"""


DEMOS = (
    DemoSpec("steps-basic", "steps", "基本用法", "使用 variant 设置样式，并通过 size 控制大小", basic),
    DemoSpec("steps-error", "steps", "步骤运行错误", "使用 status 指定当前步骤的错误状态", error),
    DemoSpec("steps-vertical", "steps", "竖直方向的步骤条", "使用 orientation 设置竖直步骤条", vertical),
    DemoSpec(
        "steps-clickable",
        "steps",
        "可点击",
        "设置 clickable 后可以点击切换当前步骤",
        clickable,
        python_callback=CLICKABLE_CALLBACK,
    ),
    DemoSpec(
        "steps-panel",
        "steps",
        "面板式步骤",
        "面板类型的步骤条",
        panel,
        python_callback=PANEL_CALLBACK,
    ),
    DemoSpec("steps-icon", "steps", "带图标的步骤条", "通过 items 的 icon 设置自定义图标", icon),
    DemoSpec(
        "steps-title-placement",
        "steps",
        "标签放置位置与进度",
        "使用 titlePlacement 设置标签位置，通过 percent 显示进度",
        title_placement,
    ),
    DemoSpec(
        "steps-max-count",
        "steps",
        "限量展示",
        "通过 maxCount 聚合超出数量的步骤",
        max_count,
        python_callback=MAX_COUNT_CALLBACK,
    ),
    DemoSpec("steps-progress-dot", "steps", "点状步骤条", "使用 type='dot' 显示点状步骤条", progress_dot),
    DemoSpec(
        "steps-custom-progress-dot",
        "steps",
        "自定义点状步骤条",
        "通过 type='dot' 和 iconRender 函数引用自定义步骤点",
        custom_progress_dot,
        javascript=STEPS_JS,
    ),
    DemoSpec(
        "steps-navigation",
        "steps",
        "导航步骤",
        "导航类型的步骤条",
        navigation,
        python_callback=NAVIGATION_CALLBACK,
    ),
    DemoSpec("steps-inline", "steps", "内联步骤", "在列表内容中展示对象当前所在的流程", inline, wide=True),
    DemoSpec(
        "steps-inline-variant",
        "steps",
        "内联样式组合",
        "修改内联步骤条样式，并通过 offset 对齐",
        inline_variant,
    ),
    DemoSpec(
        "steps-style-class",
        "steps",
        "自定义语义结构的样式和类",
        "classNames 支持对象，styles 支持对象或命名函数引用",
        semantic_style,
        javascript=STEPS_JS,
    ),
    DemoSpec(
        "steps-dash-state",
        "steps",
        "Dash 状态回调",
        "监听 current 和 value",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("steps-max-count-steps", "items"),
        Output("steps-max-count-steps", "current"),
        Output("steps-max-count-prev", "disabled"),
        Output("steps-max-count-next", "disabled"),
        inputs={
            "count": Input("steps-max-count-input", "value"),
            "_prev_clicks": Input("steps-max-count-prev", "n_clicks"),
            "_next_clicks": Input("steps-max-count-next", "n_clicks"),
            "current": State("steps-max-count-steps", "current"),
        },
    )
    def update_max_count(count, _prev_clicks, _next_clicks, current):
        count = int(count or 3)
        if ctx.triggered_id == "steps-max-count-prev":
            current = max((current or 0) - 1, 0)
        elif ctx.triggered_id == "steps-max-count-next":
            current = min((current or 0) + 1, count - 1)
        else:
            current = (count - 1) // 2

        items = [{"title": f"步骤 {index}"} for index in range(1, count + 1)]
        return items, current, current <= 0, current >= count - 1

    @app.callback(
        Output("steps-clickable-horizontal", "current"),
        Output("steps-clickable-vertical", "current"),
        Input("steps-clickable-horizontal", "current"),
        Input("steps-clickable-vertical", "current"),
        prevent_initial_call=True,
    )
    def sync_clickable_steps(horizontal, vertical):
        current = horizontal if ctx.triggered_id == "steps-clickable-horizontal" else vertical
        return current, current

    @app.callback(
        Output("steps-panel-filled", "current"),
        Output("steps-panel-outlined", "current"),
        Input("steps-panel-filled", "current"),
        Input("steps-panel-outlined", "current"),
        prevent_initial_call=True,
    )
    def sync_panel_steps(filled, outlined):
        current = filled if ctx.triggered_id == "steps-panel-filled" else outlined
        return current, current

    @app.callback(
        Output("steps-navigation-small", "current"),
        Output("steps-navigation-default", "current"),
        Output("steps-navigation-disabled", "current"),
        prevent_initial_call=True,
        inputs={
            "small": Input("steps-navigation-small", "current"),
            "default": Input("steps-navigation-default", "current"),
            "disabled": Input("steps-navigation-disabled", "current"),
        },
    )
    def sync_navigation_steps(small, default, disabled):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, str):
            return no_update, no_update, no_update
        current = {
            "steps-navigation-small": small,
            "steps-navigation-default": default,
            "steps-navigation-disabled": disabled,
        }[triggered_id]
        return current, current, current

    @app.callback(
        Output("steps-state-output", "children"),
        Input("steps-state-demo", "current"),
        Input("steps-state-demo", "current"),
    )
    def show_steps_state(current, changes):
        return f"current={current}, value={changes or 0}"
