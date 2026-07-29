from __future__ import annotations

from dash import Input, Output, State, ctx, html

import dash_antd_components as dac

from ..spec import DemoSpec

STEPS_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.steps = dacfuncs.steps || {};

dacfuncs.steps.customDot = function (dot, info) {
    return React.createElement(
        "span",
        { title: "step " + info.index + " status: " + info.status },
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
    {"title": "Finished", "content": "This is a content."},
    {"title": "In Progress", "content": "This is a content.", "subTitle": "Left 00:00:08"},
    {"title": "Waiting", "content": "This is a content."},
]

STEP_ITEMS = [
    {"title": "Step 1", "content": "This is a content."},
    {"title": "Step 2", "content": "This is a content."},
    {"title": "Step 3", "content": "This is a content."},
]

INLINE_ITEMS = [{"title": f"Step {index}", "subTitle": "Sub Title", "content": f"This is Step {index}"} for index in range(1, 6)]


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
            dac.Steps(current=0, clickable=True, items=STEP_ITEMS),
            dac.Divider(),
            dac.Steps(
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
    shared = {
        "type": "panel",
        "current": 0,
        "clickable": True,
        "items": [
            {"title": "Step 1", "subTitle": "00:00", "content": "This is a content."},
            {"title": "Step 2", "content": "This is a content.", "status": "error"},
            {"title": "Step 3", "content": "This is a content."},
        ],
    }
    return dac.Flex(
        [
            dac.Steps(**shared),
            dac.Steps(**shared, size="small", variant="outlined"),
        ],
        vertical=True,
        gap="medium",
    )


def icon():
    return dac.Steps(
        items=[
            {"title": "Login", "status": "finish", "icon": dac.Icon(icon="UserOutlined")},
            {"title": "Verification", "status": "finish", "icon": dac.Icon(icon="SolutionOutlined")},
            {"title": "Pay", "status": "process", "icon": dac.Icon(icon="LoadingOutlined")},
            {"title": "Done", "status": "wait", "icon": dac.Icon(icon="SmileOutlined")},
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
    return dac.Flex(
        [
            dac.Title("Number of Steps", level=5, style={"margin": 0}),
            dac.Steps(
                id="steps-max-count-steps",
                current=3,
                maxCount=5,
                items=[{"title": f"Step {index}"} for index in range(1, 8)],
            ),
            dac.Flex(
                [
                    dac.Button(
                        icon=dac.Icon(icon="LeftOutlined"),
                        id="steps-max-count-prev",
                    ),
                    dac.InputNumber(
                        id="steps-max-count-input",
                        min=3,
                        max=7,
                        value=7,
                        style={"width": 120},
                        **{"aria-label": "Number of Steps"},
                    ),
                    dac.Button(
                        icon=dac.Icon(icon="RightOutlined"),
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
    shared = {"type": "dot", "current": 1, "items": BASIC_ITEMS}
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
        progressDot={"function": "steps.customDot"},
        items=[
            {"title": "Finished", "content": "You can hover on the dot."},
            {"title": "In Progress", "content": "You can hover on the dot."},
            {"title": "Waiting", "content": "You can hover on the dot."},
            {"title": "Waiting", "content": "You can hover on the dot."},
        ],
    )


def navigation():
    return dac.Flex(
        [
            dac.Steps(
                type="navigation",
                size="small",
                current=0,
                clickable=True,
                items=[
                    {
                        "title": "Step 1",
                        "subTitle": "00:00:05",
                        "status": "finish",
                        "content": "This is a content.",
                    },
                    {
                        "title": "Step 2",
                        "subTitle": "00:01:02",
                        "status": "process",
                        "content": "This is a content.",
                    },
                    {
                        "title": "Step 3",
                        "subTitle": "waiting for longlong time",
                        "status": "wait",
                        "content": "This is a content.",
                    },
                ],
            ),
            dac.Steps(
                type="navigation",
                current=1,
                clickable=True,
                items=[{"title": f"Step {index}"} for index in range(1, 5)],
            ),
            dac.Steps(
                type="navigation",
                size="small",
                current=2,
                clickable=True,
                items=[
                    {"status": "finish", "title": "finish 1"},
                    {"status": "finish", "title": "finish 2"},
                    {"status": "process", "title": "current process"},
                    {"status": "wait", "title": "wait", "disabled": True},
                ],
            ),
        ],
        vertical=True,
        gap="large",
    )


def inline():
    records = [
        ("Ant Design Title 1", 0, None),
        ("Ant Design Title 2", 1, "error"),
        ("Ant Design Title 3", 2, None),
        ("Ant Design Title 4", 1, None),
    ]
    return dac.Flex(
        [
            html.Div(
                [
                    dac.Flex(
                        [
                            dac.Avatar(str(index + 1)),
                            dac.Flex(
                                [
                                    dac.Link(title, href="https://ant.design", target="_blank"),
                                    dac.Text(
                                        "Ant Design, a design language for background applications",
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
                        style={"flex": 1},
                    ),
                ],
                className="flex flex-col gap-4 border-b border-solid border-gray-200 py-4 lg:flex-row lg:items-center",
            )
            for index, (title, current, status) in enumerate(records)
        ],
        vertical=True,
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
                    "itemTitle": {"color": "#1677ff"},
                    "itemSubtitle": {"color": "#0958d9"},
                    "itemRail": {"background": "rgba(0, 0, 0, 0.25)"},
                },
            ),
            dac.Steps(type="inline", current=1, items=INLINE_ITEMS[2:], offset=2),
        ],
        vertical=True,
    )


def semantic_style():
    shared = {
        "items": BASIC_ITEMS,
        "current": 1,
        "classNames": {"root": "border-2 border-dashed rounded-md p-4"},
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
                clickable=True,
                items=STEP_ITEMS,
            ),
            dac.Text("current=0, n_changes=0", id="steps-state-output", type="secondary"),
        ],
        vertical=True,
        gap="medium",
    )


STATE_CALLBACK = """
@app.callback(
    Output("steps-state-output", "children"),
    Input("steps-state-demo", "current"),
    Input("steps-state-demo", "n_changes"),
)
def show_steps_state(current, changes):
    return f"current={current}, n_changes={changes or 0}"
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

    items = [{"title": f"Step {index}"} for index in range(1, count + 1)]
    return items, current, current <= 0, current >= count - 1
"""


DEMOS = (
    DemoSpec("steps-basic", "steps", "基本用法", "使用 variant 设置样式，并通过 size 控制大小", basic),
    DemoSpec("steps-error", "steps", "步骤运行错误", "使用 status 指定当前步骤的错误状态", error),
    DemoSpec("steps-vertical", "steps", "竖直方向的步骤条", "使用 orientation 设置竖直步骤条", vertical),
    DemoSpec("steps-clickable", "steps", "可点击", "设置 clickable 后可以点击切换当前步骤", clickable),
    DemoSpec("steps-panel", "steps", "面板式步骤", "面板类型的步骤条", panel),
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
        "通过命名 JavaScript 函数引用自定义步骤点",
        custom_progress_dot,
        javascript=STEPS_JS,
    ),
    DemoSpec("steps-navigation", "steps", "导航步骤", "导航类型的步骤条", navigation),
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
        "监听 current 和 n_changes",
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

        items = [{"title": f"Step {index}"} for index in range(1, count + 1)]
        return items, current, current <= 0, current >= count - 1

    @app.callback(
        Output("steps-state-output", "children"),
        Input("steps-state-demo", "current"),
        Input("steps-state-demo", "n_changes"),
    )
    def show_steps_state(current, changes):
        return f"current={current}, n_changes={changes or 0}"
