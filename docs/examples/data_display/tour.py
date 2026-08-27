from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec


def _target_row(prefix: str):
    return dac.Flex(
        [
            dac.Button("上传", id=f"{prefix}-upload", icon=dac.Icon(icon="upload-outlined")),
            dac.Button("保存", id=f"{prefix}-save", icon=dac.Icon(icon="save-outlined")),
            dac.Button("更多", id=f"{prefix}-more", icon=dac.Icon(icon="ellipsis-outlined")),
        ],
        gap="small",
        wrap=True,
    )


def _steps(prefix: str):
    return [
        {
            "title": "上传文件",
            "description": "将文件上传到工作区。",
            "target": f"#{prefix}-upload",
        },
        {
            "title": "保存更改",
            "description": "保存当前页面上的全部更改。",
            "target": f"#{prefix}-save",
        },
        {
            "title": "更多操作",
            "description": "在这里查看其他可用操作。",
            "target": f"#{prefix}-more",
        },
    ]


def basic():
    return dac.Flex(
        [
            dac.Button("开始引导", id="tour-basic-start", type="primary"),
            _target_row("tour-basic"),
            dac.Tour(id="tour-basic", open=False, current=0, steps=_steps("tour-basic")),
        ],
        vertical=True,
        gap="large",
    )


def non_modal():
    return dac.Flex(
        [
            dac.Button("开始非模态引导", id="tour-non-modal-start", type="primary"),
            _target_row("tour-non-modal"),
            dac.Tour(
                id="tour-non-modal",
                open=False,
                current=0,
                mask=False,
                type="primary",
                steps=_steps("tour-non-modal"),
            ),
        ],
        vertical=True,
        gap="large",
    )


def placement():
    placements = [
        "left",
        "leftTop",
        "leftBottom",
        "right",
        "rightTop",
        "rightBottom",
        "top",
        "topLeft",
        "topRight",
        "bottom",
        "bottomLeft",
        "bottomRight",
    ]
    return dac.Flex(
        [
            dac.Button("查看全部位置", id="tour-placement-start", type="primary"),
            html.Div(
                [dac.Button(value, id=f"tour-placement-{value}", className="w-full") for value in placements],
                className="grid grid-cols-2 gap-2 md:grid-cols-4",
            ),
            dac.Tour(
                id="tour-placement",
                open=False,
                current=0,
                steps=[
                    {
                        "title": value,
                        "description": f"引导卡片位于目标的 {value} 方向。",
                        "placement": value,
                        "target": f"#tour-placement-{value}",
                    }
                    for value in placements
                ],
            ),
        ],
        vertical=True,
        gap="large",
    )


def custom_mask():
    return dac.Flex(
        [
            dac.Button("开始引导", id="tour-mask-start", type="primary"),
            _target_row("tour-mask"),
            dac.Tour(
                id="tour-mask",
                open=False,
                current=0,
                mask={
                    "color": "rgba(5, 145, 255, 0.16)",
                    "style": {"boxShadow": "inset 0 0 24px rgba(22, 119, 255, 0.35)"},
                },
                steps=_steps("tour-mask"),
            ),
        ],
        vertical=True,
        gap="large",
    )


def custom_indicators():
    return dac.Flex(
        [
            dac.Button("开始引导", id="tour-indicators-start", type="primary"),
            _target_row("tour-indicators"),
            dac.Tour(
                id="tour-indicators",
                open=False,
                current=0,
                indicatorsRender={"function": "tour.indicators"},
                steps=_steps("tour-indicators"),
            ),
        ],
        vertical=True,
        gap="large",
    )


def custom_actions():
    return dac.Flex(
        [
            dac.Button("开始引导", id="tour-actions-start", type="primary"),
            _target_row("tour-actions"),
            dac.Tour(
                id="tour-actions",
                open=False,
                current=0,
                actionsRender={"function": "tour.actions"},
                steps=_steps("tour-actions"),
            ),
        ],
        vertical=True,
        gap="large",
    )


def custom_gap():
    return dac.Flex(
        [
            dac.Flex(
                [
                    html.Span("圆角："),
                    dac.Slider(id="tour-gap-radius", value=8, min=0, max=24, style={"width": 160}),
                    html.Span("间距："),
                    dac.Slider(id="tour-gap-offset", value=10, min=0, max=30, style={"width": 160}),
                ],
                align="center",
                gap="small",
                wrap=True,
            ),
            dac.Button("开始引导", id="tour-gap-start", type="primary"),
            _target_row("tour-gap"),
            dac.Tour(
                id="tour-gap",
                open=False,
                current=0,
                gap={"offset": 10, "radius": 8},
                steps=_steps("tour-gap"),
            ),
        ],
        vertical=True,
        gap="large",
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Button("对象样式", id="tour-semantic-object-start", type="primary"),
            dac.Button("函数样式", id="tour-semantic-function-start"),
            _target_row("tour-semantic"),
            dac.Tour(
                id="tour-semantic-object",
                open=False,
                current=0,
                classNames={"section": "tour-semantic-section"},
                styles={
                    "section": {
                        "border": "1px solid var(--ant-color-primary-border)",
                    },
                    "title": {"color": "var(--ant-color-primary-text)"},
                },
                steps=_steps("tour-semantic"),
            ),
            dac.Tour(
                id="tour-semantic-function",
                open=False,
                current=0,
                styles={"function": "tour.semanticStyles"},
                steps=_steps("tour-semantic"),
            ),
        ],
        vertical=True,
        gap="large",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Button("开始引导", id="tour-state-start", type="primary"),
            _target_row("tour-state"),
            dac.Tour(
                id="tour-state",
                open=False,
                current=0,
                steps=_steps("tour-state"),
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "open=False\ncurrent=0\nn_close=0\nn_finish=0",
                            id="tour-state-output",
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
        gap="large",
    )


TOUR_INDICATORS_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tour = dacfuncs.tour || {};

dacfuncs.tour.indicators = function (current, total) {
    return React.createElement(
        "span",
        { style: { color: "var(--ant-color-text-secondary)" } },
        (current + 1) + " / " + total
    );
};
"""

TOUR_ACTIONS_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tour = dacfuncs.tour || {};

dacfuncs.tour.actions = function (originNode, info) {
    return React.createElement(
        "span",
        null,
        originNode,
        React.createElement(
            "span",
            {
                style: {
                    marginInlineStart: 8,
                    color: "var(--ant-color-text-secondary)",
                    fontSize: 12
                }
            },
            "Step " + (info.current + 1)
        )
    );
};
"""

TOUR_SEMANTIC_STYLES_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tour = dacfuncs.tour || {};

dacfuncs.tour.semanticStyles = function () {
    return {
        section: {
            border: "1px dashed var(--ant-color-warning-border)",
            background: "var(--ant-color-bg-elevated)"
        },
        title: { color: "var(--ant-color-warning-text)" },
        description: { color: "var(--ant-color-text-secondary)" }
    };
};
"""

BASIC_CALLBACK = """
@app.callback(
    Output("tour-basic", "open"),
    Output("tour-basic", "current"),
    Input("tour-basic-start", "n_clicks"),
    prevent_initial_call=True,
)
def open_basic_tour(_):
    return True, 0
"""

NON_MODAL_CALLBACK = """
@app.callback(
    Output("tour-non-modal", "open"),
    Output("tour-non-modal", "current"),
    Input("tour-non-modal-start", "n_clicks"),
    prevent_initial_call=True,
)
def open_non_modal_tour(_):
    return True, 0
"""

PLACEMENT_CALLBACK = """
@app.callback(
    Output("tour-placement", "open"),
    Output("tour-placement", "current"),
    Input("tour-placement-start", "n_clicks"),
    prevent_initial_call=True,
)
def open_placement_tour(_):
    return True, 0
"""

MASK_CALLBACK = """
@app.callback(
    Output("tour-mask", "open"),
    Output("tour-mask", "current"),
    Input("tour-mask-start", "n_clicks"),
    prevent_initial_call=True,
)
def open_mask_tour(_):
    return True, 0
"""

INDICATORS_CALLBACK = """
@app.callback(
    Output("tour-indicators", "open"),
    Output("tour-indicators", "current"),
    Input("tour-indicators-start", "n_clicks"),
    prevent_initial_call=True,
)
def open_indicators_tour(_):
    return True, 0
"""

ACTIONS_CALLBACK = """
@app.callback(
    Output("tour-actions", "open"),
    Output("tour-actions", "current"),
    Input("tour-actions-start", "n_clicks"),
    prevent_initial_call=True,
)
def open_actions_tour(_):
    return True, 0
"""

GAP_CALLBACK = """
@app.callback(
    Output("tour-gap", "open"),
    Output("tour-gap", "current"),
    Output("tour-gap", "gap"),
    Input("tour-gap-start", "n_clicks"),
    Input("tour-gap-radius", "value"),
    Input("tour-gap-offset", "value"),
    prevent_initial_call=True,
)
def update_gap_tour(n_clicks, radius, offset):
    return bool(n_clicks), 0, {"radius": radius, "offset": offset}
"""

SEMANTIC_CALLBACK = """
from dash import ctx


@app.callback(
    Output("tour-semantic-object", "open"),
    Output("tour-semantic-object", "current"),
    Output("tour-semantic-function", "open"),
    Output("tour-semantic-function", "current"),
    Input("tour-semantic-object-start", "n_clicks"),
    Input("tour-semantic-function-start", "n_clicks"),
    prevent_initial_call=True,
)
def open_semantic_tour(object_clicks, function_clicks):
    triggered = ctx.triggered_id
    return triggered == "tour-semantic-object-start", 0, triggered == "tour-semantic-function-start", 0
"""

STATE_CALLBACK = """
@app.callback(
    Output("tour-state", "open"),
    Output("tour-state", "current"),
    Input("tour-state-start", "n_clicks"),
    prevent_initial_call=True,
)
def open_state_tour(_):
    return True, 0


@app.callback(
    Output("tour-state-output", "code"),
    Input("tour-state", "open"),
    Input("tour-state", "current"),
    Input("tour-state", "n_close"),
    Input("tour-state", "n_finish"),
)
def show_tour_state(opened, current, n_close, n_finish):
    return (
        f"open={opened!r}\\ncurrent={current!r}\\n"
        f"n_close={n_close or 0}\\nn_finish={n_finish or 0}"
    )
"""

DEMOS = (
    DemoSpec(
        "tour-basic",
        "tour",
        "基本",
        "最简单的漫游式引导。",
        basic,
        python_callback=BASIC_CALLBACK,
    ),
    DemoSpec(
        "tour-non-modal",
        "tour",
        "非模态",
        "关闭遮罩后，用户可以在引导过程中继续操作页面。",
        non_modal,
        python_callback=NON_MODAL_CALLBACK,
    ),
    DemoSpec(
        "tour-placement",
        "tour",
        "位置",
        "依次展示引导卡片支持的十二种位置。",
        placement,
        python_callback=PLACEMENT_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "tour-mask",
        "tour",
        "自定义遮罩样式",
        "通过 mask 配置遮罩颜色和样式。",
        custom_mask,
        python_callback=MASK_CALLBACK,
    ),
    DemoSpec(
        "tour-indicators",
        "tour",
        "自定义指示器",
        "通过命名浏览器函数显示当前步骤和总步骤数。",
        custom_indicators,
        javascript=TOUR_INDICATORS_JS,
        python_callback=INDICATORS_CALLBACK,
    ),
    DemoSpec(
        "tour-actions",
        "tour",
        "自定义操作按钮",
        "保留默认操作按钮并附加当前步骤信息。",
        custom_actions,
        javascript=TOUR_ACTIONS_JS,
        python_callback=ACTIONS_CALLBACK,
    ),
    DemoSpec(
        "tour-gap",
        "tour",
        "自定义高亮区域",
        "动态调整高亮区域的间距和圆角。",
        custom_gap,
        python_callback=GAP_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "tour-style-class",
        "tour",
        "自定义语义结构的样式和类",
        "通过对象或命名函数定制 Tour 的语义结构，并适配亮暗主题。",
        semantic_style,
        javascript=TOUR_SEMANTIC_STYLES_JS,
        python_callback=SEMANTIC_CALLBACK,
    ),
    DemoSpec(
        "tour-dash-state",
        "tour",
        "Dash 状态回调",
        "监听步骤变化、关闭和完成事件。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    def register_open_callback(tour_id: str, button_id: str):
        @app.callback(
            Output(tour_id, "open"),
            Output(tour_id, "current"),
            Input(button_id, "n_clicks"),
            prevent_initial_call=True,
        )
        def open_tour(_):
            return True, 0

    for tour_id, button_id in (
        ("tour-basic", "tour-basic-start"),
        ("tour-non-modal", "tour-non-modal-start"),
        ("tour-placement", "tour-placement-start"),
        ("tour-mask", "tour-mask-start"),
        ("tour-indicators", "tour-indicators-start"),
        ("tour-actions", "tour-actions-start"),
    ):
        register_open_callback(tour_id, button_id)

    @app.callback(
        Output("tour-gap", "open"),
        Output("tour-gap", "current"),
        Output("tour-gap", "gap"),
        prevent_initial_call=True,
        inputs={
            "n_clicks": Input("tour-gap-start", "n_clicks"),
            "radius": Input("tour-gap-radius", "value"),
            "offset": Input("tour-gap-offset", "value"),
        },
    )
    def update_gap_tour(n_clicks, radius, offset):
        return bool(n_clicks), 0, {"radius": radius, "offset": offset}

    @app.callback(
        Output("tour-semantic-object", "open"),
        Output("tour-semantic-object", "current"),
        Output("tour-semantic-function", "open"),
        Output("tour-semantic-function", "current"),
        Input("tour-semantic-object-start", "n_clicks"),
        Input("tour-semantic-function-start", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_semantic_tour(object_clicks, function_clicks):
        from dash import ctx

        triggered = ctx.triggered_id
        return (
            triggered == "tour-semantic-object-start",
            0,
            triggered == "tour-semantic-function-start",
            0,
        )

    @app.callback(
        Output("tour-state", "open"),
        Output("tour-state", "current"),
        Input("tour-state-start", "n_clicks"),
        prevent_initial_call=True,
    )
    def open_state_tour(_):
        return True, 0

    @app.callback(
        Output("tour-state-output", "code"),
        inputs={
            "opened": Input("tour-state", "open"),
            "current": Input("tour-state", "current"),
            "n_close": Input("tour-state", "n_close"),
            "n_finish": Input("tour-state", "n_finish"),
        },
    )
    def show_tour_state(opened, current, n_close, n_finish):
        return f"open={opened!r}\ncurrent={current!r}\nn_close={n_close or 0}\nn_finish={n_finish or 0}"
