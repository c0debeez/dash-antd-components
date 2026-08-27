from __future__ import annotations

import json

from dash import Input, Output, ctx, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec

SPLITTER_STYLE = {"height": 200, "boxShadow": "0 0 10px rgba(0,0,0,.1)"}


def _description(text, style=None):
    return dac.Flex(
        dac.Title(
            str(text),
            type="secondary",
            level=5,
            style={"whiteSpace": "nowrap", **(style or {})},
        ),
        justify="center",
        align="center",
        style={"height": "100%"},
    )


def basic():
    return dac.Splitter(
        [
            dac.SplitterPanel(_description("第一面板"), defaultSize="40%", min="20%", max="70%"),
            dac.SplitterPanel(_description("第二面板")),
        ],
        style=SPLITTER_STYLE,
    )


def controlled():
    return dac.Flex(
        [
            dac.Splitter(
                [
                    dac.SplitterPanel(_description("第一面板"), id="splitter-control-first", size="50%", resizable=True),
                    dac.SplitterPanel(_description("第二面板"), id="splitter-control-second", size="50%"),
                ],
                id="splitter-control",
                sizes=["50%", "50%"],
                style=SPLITTER_STYLE,
            ),
            dac.Flex(
                [
                    dac.Switch(
                        id="splitter-control-enabled",
                        value=True,
                        checkedChildren="启用",
                        unCheckedChildren="禁用",
                    ),
                    dac.Button("重置", id="splitter-control-reset"),
                ],
                gap="medium",
                justify="space-between",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def vertical():
    return dac.Splitter(
        [dac.SplitterPanel(_description("第一面板")), dac.SplitterPanel(_description("第二面板"))],
        orientation="vertical",
        style={**SPLITTER_STYLE, "height": 300},
    )


def collapsible():
    panels = [
        dac.SplitterPanel(_description("第一面板"), collapsible=True, min="20%"),
        dac.SplitterPanel(_description("第二面板"), collapsible=True),
    ]
    return dac.Flex(
        [
            dac.Switch(
                id="splitter-motion-control",
                value=True,
                checkedChildren="motion",
                unCheckedChildren="motion",
                style={"width": "fit-content"},
            ),
            dac.Splitter(
                panels,
                id="splitter-motion-horizontal",
                collapsible={"motion": True},
                style=SPLITTER_STYLE,
            ),
            dac.Splitter(
                [
                    dac.SplitterPanel(_description("第一面板"), collapsible=True, min="20%"),
                    dac.SplitterPanel(_description("第二面板"), collapsible=True),
                ],
                id="splitter-motion-vertical",
                orientation="vertical",
                collapsible={"motion": True},
                style={**SPLITTER_STYLE, "height": 300},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def collapsible_icon():
    panel_props = {"start": True, "end": True, "showCollapsibleIcon": True}
    return dac.Flex(
        [
            dac.Flex(
                [
                    html.P("显示折叠图标："),
                    dac.RadioGroup(
                        id="splitter-icon-mode",
                        value=True,
                        optionType="button",
                        options=[
                            {"label": "自动", "value": "auto"},
                            {"label": "是", "value": True},
                            {"label": "否", "value": False},
                        ],
                    ),
                ],
                gap=5,
                align="center",
            ),
            dac.Splitter(
                [
                    dac.SplitterPanel(_description(label), collapsible=panel_props)
                    for label in ("第一面板", "第二面板", "第三面板")
                ],
                id="splitter-icon-display",
                style=SPLITTER_STYLE,
            ),
        ],
        vertical=True,
        gap=20,
    )


def multiple():
    return dac.Splitter(
        [
            dac.SplitterPanel(_description("面板 1"), collapsible=True),
            dac.SplitterPanel(_description("面板 2"), collapsible={"start": True}),
            dac.SplitterPanel(_description("面板 3")),
        ],
        style=SPLITTER_STYLE,
    )


def group():
    return dac.Splitter(
        [
            dac.SplitterPanel(_description("左侧"), collapsible=True),
            dac.SplitterPanel(
                dac.Splitter(
                    [dac.SplitterPanel(_description("顶部")), dac.SplitterPanel(_description("底部"))],
                    orientation="vertical",
                )
            ),
        ],
        style={**SPLITTER_STYLE, "height": 300},
    )


def lazy():
    return dac.Space(
        [
            dac.Splitter(
                [
                    dac.SplitterPanel(_description("第一面板"), defaultSize="40%", min="20%", max="70%"),
                    dac.SplitterPanel(_description("第二面板")),
                ],
                lazy=True,
                style=SPLITTER_STYLE,
            ),
            dac.Splitter(
                [
                    dac.SplitterPanel(_description("第一面板"), defaultSize="40%", min="30%", max="70%"),
                    dac.SplitterPanel(_description("第二面板")),
                ],
                lazy=True,
                orientation="vertical",
                style=SPLITTER_STYLE,
            ),
        ],
        orientation="vertical",
        style={"width": "100%"},
    )


def customize():
    return dac.ConfigProvider(
        dac.Flex(
            [
                dac.Splitter(
                    [
                        dac.SplitterPanel(
                            _description("面板 1"),
                            defaultSize="40%",
                            min="20%",
                            max="70%",
                            collapsible=True,
                        ),
                        dac.SplitterPanel(_description("面板 2"), collapsible=True),
                        dac.SplitterPanel(_description("面板 3"), resizable=False),
                    ],
                    classNames={
                        "dragger": {
                            "default": (
                                "[&::before]:!border [&::before]:!border-dashed "
                                "[&::before]:!border-slate-300 [&::before]:!bg-transparent "
                                "hover:[&::before]:!border-blue-500"
                            ),
                            "active": "[&::before]:!border [&::before]:!border-dashed [&::before]:!border-blue-500",
                        }
                    },
                    draggerIcon=dac.Icon(
                        icon="column-width-outlined",
                        className="text-slate-500 hover:text-blue-500",
                    ),
                    collapsible={
                        "icon": {
                            "start": dac.Icon(
                                icon="caret-left-outlined",
                                className="text-base text-slate-500 hover:text-blue-500",
                            ),
                            "end": dac.Icon(
                                icon="caret-right-outlined",
                                className="text-base text-slate-500 hover:text-blue-500",
                            ),
                        }
                    },
                    style=SPLITTER_STYLE,
                ),
                dac.Divider(),
                dac.Splitter(
                    [
                        dac.SplitterPanel(
                            _description("第一面板"),
                            defaultSize="40%",
                            min="30%",
                            max="70%",
                            collapsible=True,
                        ),
                        dac.SplitterPanel(_description("第二面板"), collapsible=True),
                    ],
                    orientation="vertical",
                    classNames={
                        "dragger": {
                            "default": (
                                "[&::before]:!border [&::before]:!border-dashed "
                                "[&::before]:!border-slate-300 [&::before]:!bg-transparent "
                                "hover:[&::before]:!border-blue-500"
                            ),
                            "active": "[&::before]:!border [&::before]:!border-dashed [&::before]:!border-blue-500",
                        }
                    },
                    draggerIcon=None,
                    collapsible={
                        "icon": {
                            "start": dac.Icon(
                                icon="caret-up-outlined",
                                className="text-base text-slate-500 hover:text-blue-500",
                            ),
                            "end": dac.Icon(
                                icon="caret-down-outlined",
                                className="text-base text-slate-500 hover:text-blue-500",
                            ),
                        }
                    },
                    style=SPLITTER_STYLE,
                ),
            ],
            vertical=True,
        ),
        theme={"components": {"Splitter": {"splitBarSize": 1, "splitTriggerSize": 16}}},
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Splitter(
                [
                    dac.SplitterPanel(_description("第一面板", {"color": "#000"})),
                    dac.SplitterPanel(_description("第二面板", {"color": "#000"})),
                ],
                classNames={"root": "shadow-lg"},
                styles={
                    "root": {"backgroundColor": "#fffbe6"},
                    "dragger": {"default": {"backgroundColor": "rgba(194,223,252,.4)"}},
                },
                style=SPLITTER_STYLE,
            ),
            dac.Splitter(
                [dac.SplitterPanel(_description("第一面板")), dac.SplitterPanel(_description("第二面板"))],
                classNames={"root": "shadow-lg"},
                styles={"function": "splitter.semanticStyles"},
                style=SPLITTER_STYLE,
            ),
        ],
        vertical=True,
        gap="large",
    )


def reset():
    return dac.Splitter(
        [
            dac.SplitterPanel(_description("面板 1"), id="splitter-reset-panel-1", size="30%"),
            dac.SplitterPanel(_description("面板 2"), id="splitter-reset-panel-2", size="40%"),
            dac.SplitterPanel(_description("面板 3"), id="splitter-reset-panel-3", size="30%"),
        ],
        id="splitter-reset",
        sizes=["30%", "40%", "30%"],
        style=SPLITTER_STYLE,
    )


def events():
    return dac.Flex(
        [
            dac.Splitter(
                [
                    dac.SplitterPanel(_description("第一面板"), collapsible=True),
                    dac.SplitterPanel(_description("第二面板"), collapsible=True),
                ],
                id="splitter-events",
                sizes=["50%", "50%"],
                collapsed=[False, False],
                persistence=True,
                persisted_props=["sizes", "collapsed"],
                persistence_type="local",
                style=SPLITTER_STYLE,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            id="splitter-events-output", className="whitespace-pre-wrap", language="json", theme="system"
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="small",
    )


SPLITTER_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.splitter = dacfuncs.splitter || {};
dacfuncs.splitter.semanticStyles = function (info) {
    return info.props.orientation === "horizontal"
        ? { root: { border: "2px dashed #1677ff", marginBottom: 10 } }
        : {};
};"""


CONTROL_CALLBACK = """
@app.callback(
    Output("splitter-control", "sizes"),
    Output("splitter-control", "children"),
    Input("splitter-control-enabled", "value"),
    Input("splitter-control-reset", "n_clicks"),
    Input("usage-preferences", "data"),
)
def control_splitter(enabled, _n_clicks, preferences):
    sizes = ["50%", "50%"] if ctx.triggered_id == "splitter-control-reset" else no_update
    labels = ("First", "Second") if (preferences or {}).get("locale") == "en-us" else ("第一面板", "第二面板")
    children = [
        dac.SplitterPanel(_description(labels[0]), resizable=enabled),
        dac.SplitterPanel(_description(labels[1]), resizable=enabled),
    ]
    return sizes, children
"""


MOTION_CALLBACK = """
@app.callback(
    Output("splitter-motion-horizontal", "collapsible"),
    Output("splitter-motion-vertical", "collapsible"),
    Input("splitter-motion-control", "value"),
)
def update_splitter_motion(motion):
    return {"motion": motion}, {"motion": motion}
"""


ICON_CALLBACK = """
@app.callback(
    Output("splitter-icon-display", "children"),
    Input("splitter-icon-mode", "value"),
)
def update_collapsible_icon(mode):
    value = {"start": True, "end": True, "showCollapsibleIcon": mode}
    return [
        dac.SplitterPanel(_description(label), collapsible=value)
        for label in ("第一面板", "第二面板", "第三面板")
    ]
"""


RESET_CALLBACK = """
app.clientside_callback(
    "function () { return ['30%', '40%', '30%']; }",
    Output("splitter-reset", "sizes"),
    Input("splitter-reset", "n_dragger_double_click"),
    prevent_initial_call=True,
)
"""


EVENT_CALLBACK = """
@app.callback(
    Output("splitter-events-output", "code"),
    Input("splitter-events", "sizes"),
    Input("splitter-events", "collapsed"),
    Input("splitter-events", "n_resize_end"),
    Input("splitter-events", "n_collapse"),
    Input("splitter-events", "draggerDoubleClickIndex"),
    Input("splitter-events", "n_dragger_double_click"),
)
def show_splitter_events(sizes, collapsed, changes, collapses, index, double_clicks):
    return json.dumps({
        "sizes": sizes,
        "collapsed": collapsed,
        "resizes": changes or 0,
        "collapses": collapses or 0,
        "doubleClickIndex": index,
        "doubleClicks": double_clicks or 0,
    }, ensure_ascii=False, indent=2)
"""


DEMOS = (
    DemoSpec("splitter-basic", "splitter", "基本用法", "使用 defaultSize、min 和 max 设置面板尺寸", basic, wide=True),
    DemoSpec(
        "splitter-control",
        "splitter",
        "受控模式",
        "通过 sizes 回调同步面板尺寸并控制是否可拖拽",
        controlled,
        python_callback=CONTROL_CALLBACK,
        wide=True,
    ),
    DemoSpec("splitter-vertical", "splitter", "垂直方向", "垂直分隔两个面板", vertical, wide=True),
    DemoSpec(
        "splitter-collapsible",
        "splitter",
        "可折叠",
        "配置折叠按钮和折叠动画",
        collapsible,
        python_callback=MOTION_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "splitter-collapsible-icon",
        "splitter",
        "可折叠图标显示",
        "配置折叠图标的显示模式",
        collapsible_icon,
        python_callback=ICON_CALLBACK,
        wide=True,
    ),
    DemoSpec("splitter-multiple", "splitter", "多面板", "在一个 Splitter 中放置多个面板", multiple, wide=True),
    DemoSpec("splitter-group", "splitter", "复杂组合", "嵌套水平与垂直 Splitter", group, wide=True),
    DemoSpec("splitter-lazy", "splitter", "延迟渲染模式", "拖动时延迟更新面板内容", lazy, wide=True),
    DemoSpec("splitter-customize", "splitter", "自定义样式", "通过组件 Token、图标和样式自定义拖拽条", customize, wide=True),
    DemoSpec(
        "splitter-style-class",
        "splitter",
        "自定义语义结构的样式和类",
        "styles 支持对象和命名函数引用",
        semantic_style,
        javascript=SPLITTER_JS,
        wide=True,
    ),
    DemoSpec(
        "splitter-reset",
        "splitter",
        "双击重置",
        "双击拖拽条恢复默认面板尺寸",
        reset,
        python_callback=RESET_CALLBACK,
        wide=True,
    ),
    DemoSpec(
        "splitter-events",
        "splitter",
        "Dash 回调事件",
        "读取尺寸、折叠状态和拖拽事件计数",
        events,
        python_callback=EVENT_CALLBACK,
        source="dash",
        wide=True,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("splitter-control", "sizes"),
        Output("splitter-control", "children"),
        inputs={
            "enabled": Input("splitter-control-enabled", "value"),
            "_n_clicks": Input("splitter-control-reset", "n_clicks"),
            "preferences": Input("usage-preferences", "data"),
        },
    )
    def control_splitter(enabled, _n_clicks, preferences):
        sizes = ["50%", "50%"] if ctx.triggered_id == "splitter-control-reset" else no_update
        labels = ("First", "Second") if (preferences or {}).get("locale") == "en-us" else ("第一面板", "第二面板")
        children = [
            dac.SplitterPanel(_description(labels[0]), resizable=enabled),
            dac.SplitterPanel(_description(labels[1]), resizable=enabled),
        ]
        return sizes, children

    @app.callback(
        Output("splitter-motion-horizontal", "collapsible"),
        Output("splitter-motion-vertical", "collapsible"),
        Input("splitter-motion-control", "value"),
    )
    def update_splitter_motion(motion):
        return {"motion": motion}, {"motion": motion}

    @app.callback(Output("splitter-icon-display", "children"), Input("splitter-icon-mode", "value"))
    def update_collapsible_icon(mode):
        value = {"start": True, "end": True, "showCollapsibleIcon": mode}
        return [dac.SplitterPanel(_description(label), collapsible=value) for label in ("第一面板", "第二面板", "第三面板")]

    app.clientside_callback(
        "function () { return ['30%', '40%', '30%']; }",
        Output("splitter-reset", "sizes"),
        Input("splitter-reset", "n_dragger_double_click"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("splitter-events-output", "code"),
        inputs={
            "sizes": Input("splitter-events", "sizes"),
            "collapsed": Input("splitter-events", "collapsed"),
            "changes": Input("splitter-events", "n_resize_end"),
            "collapses": Input("splitter-events", "n_collapse"),
            "index": Input("splitter-events", "draggerDoubleClickIndex"),
            "double_clicks": Input("splitter-events", "n_dragger_double_click"),
        },
    )
    def show_splitter_events(sizes, collapsed, changes, collapses, index, double_clicks):
        return json.dumps(
            {
                "sizes": sizes,
                "collapsed": collapsed,
                "resizes": changes or 0,
                "collapses": collapses or 0,
                "doubleClickIndex": index,
                "doubleClicks": double_clicks or 0,
            },
            ensure_ascii=False,
            indent=2,
        )
