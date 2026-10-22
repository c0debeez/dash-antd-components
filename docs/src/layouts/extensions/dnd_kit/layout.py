from __future__ import annotations

from dash import dcc, html

import dash_antd_components as dac

from ....utils.clientside_source import bundled_clientside_script
from ...spec import DemoSpec

ITEM_STYLE = {
    "padding": "12px 16px",
    "border": "1px solid var(--ant-color-border)",
    "borderRadius": 6,
    "background": "var(--ant-color-bg-container)",
    "boxShadow": "var(--ant-box-shadow-tertiary)",
}

DEMO_BOUNDARY = ".dnd-kit-demo-boundary"

SORTABLE_LIST_STYLE = {
    "display": "flex",
    "flexDirection": "column",
    "alignItems": "center",
    "gap": 18,
    "padding": "0 30px",
    "margin": 0,
    "listStyle": "none",
}

SORTABLE_ITEM_STYLE = {
    "display": "flex",
    "alignItems": "center",
    "justifyContent": "space-between",
    "boxSizing": "border-box",
    "padding": "0 10px 0 20px",
    "border": "1px solid var(--ant-color-border-secondary)",
    "gap": 10,
    "background": "var(--ant-color-bg-container)",
    "borderRadius": 6,
    "fontSize": 14,
    "fontWeight": 300,
    "lineHeight": 1.4,
    "color": "var(--ant-color-text-secondary)",
    "outline": "none",
    "minHeight": 60,
    "boxShadow": "var(--ant-box-shadow-tertiary)",
    "width": "100%",
    "maxWidth": 300,
    "whiteSpace": "nowrap",
    "transition": "box-shadow 300ms ease, background 300ms ease",
}

SORTABLE_HANDLE_STYLE = {
    "width": 42,
    "height": 42,
    "padding": 0,
    "borderRadius": 5,
    "border": "none",
    "outline": "none",
    "appearance": "none",
    "background": "transparent",
    "color": "var(--ant-color-text-tertiary)",
    "userSelect": "none",
}

SORTABLE_ITEM_CLASS_NAME = (
    "data-[dnd-state=over]:border-[var(--ant-color-primary)] "
    "data-[dnd-state=dragging]:backdrop-blur-[5px] "
    "data-[dnd-state=dragging]:border-[var(--ant-color-primary)] "
    "data-[dnd-state=dragging]:shadow-[inset_0_0_1px_rgba(0,0,0,0.5),"
    "-1px_0_15px_rgba(34,33,81,0.01),0_15px_15px_rgba(34,33,81,0.25)]"
)


def basic():
    draggable = dac.Draggable(
        "拖动我",
        id="dnd-basic-card",
        dragId="basic-card",
        data={"label": "拖动我"},
        type="card",
        publishState=False,
        style={**ITEM_STYLE, "width": 120, "textAlign": "center"},
    )
    return dac.DragDropProvider(
        html.Div(
            [
                dac.Flex(
                    [
                        dac.Droppable(
                            draggable,
                            id="dnd-basic-source",
                            dropId="basic-source",
                            accept="card",
                            publishState=False,
                            style={"minWidth": 120, "minHeight": 48},
                        ),
                        dac.Droppable(
                            html.Div(
                                "放到这里",
                                id="dnd-basic-target-content",
                                style={
                                    "display": "flex",
                                    "flexDirection": "column",
                                    "alignItems": "center",
                                    "gap": 12,
                                },
                            ),
                            id="dnd-basic-target",
                            dropId="basic-target",
                            accept="card",
                            publishState=False,
                            className=(
                                "border-[var(--ant-color-border)] "
                                "data-[dnd-state=over]:border-[#1eb99d] "
                                "data-[dnd-state=over]:bg-[var(--ant-color-fill-secondary)]"
                            ),
                            style={
                                "width": 200,
                                "minHeight": 96,
                                "display": "grid",
                                "placeItems": "center",
                                "borderWidth": 1,
                                "borderStyle": "dashed",
                                "borderRadius": 6,
                                "background": "var(--ant-color-fill-quaternary)",
                                "transition": "border-color 180ms ease, background 180ms ease",
                            },
                        ),
                    ],
                    align="center",
                    gap=24,
                    wrap=True,
                ),
                dac.DragOverlay(
                    html.Div("拖动我", style={**ITEM_STYLE, "width": 120, "textAlign": "center"}),
                    dropAnimation={"duration": 180, "easing": "ease"},
                ),
            ],
            className="dnd-kit-demo-boundary",
            style={"minHeight": 180, "padding": 8},
        ),
        id="dnd-basic-provider",
        publishState=False,
        boundarySelector=DEMO_BOUNDARY,
    )


def drag_overlay():
    return dac.DragDropProvider(
        html.Div(
            dac.Flex(
                [
                    # DragOverlay uses the default feedback plugin; "none" prevents it from moving.
                    dac.Sortable(
                        html.Div(
                            [
                                html.Div("任务卡片", style={"fontWeight": 600}),
                                html.Div(
                                    "拖动时显示简洁预览",
                                    style={"color": "var(--ant-color-text-secondary)", "fontSize": 13},
                                ),
                            ]
                        ),
                        id="dnd-overlay-source",
                        sortableId="overlay-task",
                        index=0,
                        publishState=False,
                        style={**ITEM_STYLE, "width": 240},
                    ),
                    dac.DragOverlay(
                        dac.Flex(
                            [dac.Icon(icon="file-text-outlined"), html.Span("任务卡片预览")],
                            align="center",
                            gap=8,
                        ),
                        id="dnd-overlay-preview",
                        dropAnimation={"duration": 180, "easing": "ease-out"},
                        style={
                            "padding": "8px 12px",
                            "border": "1px solid var(--ant-color-primary-border)",
                            "borderRadius": 6,
                            "background": "var(--ant-color-bg-elevated)",
                            "boxShadow": "var(--ant-box-shadow-secondary)",
                            "color": "var(--ant-color-text)",
                        },
                    ),
                ],
                vertical=True,
                gap=12,
            ),
            className="dnd-kit-demo-boundary",
            style={"minHeight": 180, "padding": 8},
        ),
        id="dnd-overlay-provider",
        eventTypes=[],
        publishState=False,
        pointerActivationDistance=1,
        boundarySelector=DEMO_BOUNDARY,
    )


def typed_drop():
    return dac.DragDropProvider(
        html.Div(
            dac.Flex(
                [
                    dac.Flex(
                        [
                            dac.Draggable(
                                "卡片",
                                dragId="typed-card",
                                type="card",
                                publishState=False,
                                style={**ITEM_STYLE, "minWidth": 88, "textAlign": "center"},
                            ),
                            dac.Draggable(
                                "便签",
                                dragId="typed-note",
                                type="note",
                                publishState=False,
                                style={**ITEM_STYLE, "minWidth": 88, "textAlign": "center"},
                            ),
                            dac.Droppable(
                                "仅接收卡片",
                                dropId="typed-target",
                                accept="card",
                                publishState=False,
                                className=(
                                    "border-[var(--ant-color-border)] "
                                    "data-[dnd-state=over]:border-[var(--ant-color-primary)] "
                                    "data-[dnd-state=over]:bg-[var(--ant-color-fill-secondary)]"
                                ),
                                style={
                                    "minWidth": 160,
                                    "minHeight": 64,
                                    "display": "grid",
                                    "placeItems": "center",
                                    "borderWidth": 1,
                                    "borderStyle": "dashed",
                                    "borderRadius": 6,
                                },
                            ),
                        ],
                        align="center",
                        gap=16,
                        wrap=True,
                    ),
                    dac.Highlight("{}", id="dnd-typed-event", language="json"),
                ],
                vertical=True,
                gap=16,
            ),
            className="dnd-kit-demo-boundary",
            style={"minHeight": 180, "padding": 8},
        ),
        id="dnd-typed-provider",
        publishState=False,
        pointerActivationDistance=1,
        boundarySelector=DEMO_BOUNDARY,
    )


TYPED_DROP_CALLBACK = """
@app.callback(
    Output("dnd-typed-event", "code"),
    Input("dnd-typed-provider", "dragEvent"),
    prevent_initial_call=True,
)
def show_typed_drop(event):
    if not event or event["type"] != "dragEnd":
        raise PreventUpdate
    return json.dumps(
        {
            "source": (event.get("source") or {}).get("id"),
            "target": (event.get("target") or {}).get("id"),
        },
        ensure_ascii=False,
        indent=2,
    )
"""


def horizontal_drag():
    return dac.DragDropProvider(
        html.Div(
            dac.Draggable(
                "左右拖动",
                dragId="horizontal-item",
                publishState=False,
                style={**ITEM_STYLE, "width": 120, "textAlign": "center"},
            ),
            style={
                "padding": "24px 16px",
                "border": "1px dashed var(--ant-color-border)",
                "borderRadius": 6,
                "background": "var(--ant-color-fill-quaternary)",
            },
            className="dnd-kit-demo-boundary",
        ),
        id="dnd-horizontal-provider",
        axis="horizontal",
        eventTypes=[],
        publishState=False,
        pointerActivationDistance=1,
        boundarySelector=DEMO_BOUNDARY,
    )


BASIC_DROP_CALLBACK = """
@app.callback(
    Output("dnd-basic-source", "children"),
    Output("dnd-basic-target-content", "children"),
    Input("dnd-basic-provider", "dragEvent"),
    prevent_initial_call=True,
)
def move_to_droppable(event):
    if not event or event["type"] != "dragEnd" or event["canceled"]:
        raise PreventUpdate

    draggable = dac.Draggable(
        "拖动我",
        id="dnd-basic-card",
        dragId="basic-card",
        data={"label": "拖动我"},
        type="card",
        publishState=False,
        style={**ITEM_STYLE, "width": 120, "textAlign": "center"},
    )
    if (event.get("target") or {}).get("id") == "basic-target":
        return None, draggable
    return draggable, "放到这里"
"""


def sortable():
    items = list(range(1, 6))
    return dac.DragDropProvider(
        html.Div(
            dac.Flex(
                [
                    dcc.Store(id="dnd-sortable-order"),
                    dcc.Store(id="dnd-sortable-save-response"),
                    html.Ul(
                        [
                            dac.Sortable(
                                str(item),
                                id=f"dnd-sortable-item-{item}",
                                sortableId=f"sortable-{item}",
                                index=index,
                                group="sortable-list",
                                data={"value": item},
                                tag="li",
                                handle=dac.Icon(icon="holder-outlined", style={"fontSize": 18}),
                                handleAriaLabel=f"拖动第 {item} 项",
                                handleClassName="hover:bg-[var(--ant-color-fill-tertiary)]",
                                handleStyle=SORTABLE_HANDLE_STYLE,
                                className=SORTABLE_ITEM_CLASS_NAME,
                                style=SORTABLE_ITEM_STYLE,
                                dropAnimation=None,
                                transition={"duration": 200, "easing": "cubic-bezier(0.25, 1, 0.5, 1)", "idle": False},
                                publishState=False,
                            )
                            for index, item in enumerate(items)
                        ],
                        id="dnd-sortable-list",
                        style=SORTABLE_LIST_STYLE,
                    ),
                    dac.Collapse(
                        items=[
                            {
                                "key": "callback-output",
                                "label": "回调输出",
                                "forceRender": True,
                                "children": dac.Highlight(
                                    "拖动列表项以查看 dragEvent",
                                    id="dnd-sortable-event",
                                    className=(
                                        "m-0 min-h-32 overflow-auto whitespace-pre-wrap rounded-md "
                                        "border border-[var(--ant-color-border-secondary)] "
                                        "bg-[var(--ant-color-fill-quaternary)] p-4 text-sm"
                                    ),
                                    language="json",
                                ),
                            },
                        ],
                        bordered=False,
                        expandIconPlacement="end",
                    ),
                ],
                vertical=True,
                gap="medium",
            ),
            className="dnd-kit-demo-boundary",
            style={"padding": 8},
        ),
        id="dnd-sortable-provider",
        publishState=False,
        pointerActivationDistance=1,
        axis="vertical",
        boundarySelector=DEMO_BOUNDARY,
    )


SORTABLE_CALLBACK = """
app.clientside_callback(
    ClientsideFunction(namespace="docs", function_name="reorderSortableChildren"),
    Output("dnd-sortable-list", "children"),
    Output("dnd-sortable-event", "code"),
    Output("dnd-sortable-order", "data"),
    Input("dnd-sortable-provider", "dragEvent"),
    State("dnd-sortable-list", "children"),
    State("dnd-sortable-order", "data"),
    prevent_initial_call=True,
)

@app.callback(
    Output("dnd-sortable-save-response", "data"),
    Input("dnd-sortable-order", "data"),
    prevent_initial_call=True,
)
def save_sortable_order(order):
    if not order or len(order.get("ids", [])) != 5 or set(order["ids"]) != {f"sortable-{item}" for item in range(1, 6)}:
        raise PreventUpdate
    return {"revision": order["revision"], "ids": order["ids"]}
"""


DEMOS = (
    DemoSpec(
        "dnd-kit-basic",
        "dnd-kit",
        "拖动与放置",
        "使用 DragDropProvider 组合 Draggable、Droppable 和 DragOverlay",
        basic,
        python_callback=BASIC_DROP_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "dnd-kit-overlay",
        "dnd-kit",
        "自定义拖动预览",
        "拖动卡片时保留原位置，并使用 DragOverlay 显示不同的预览内容",
        drag_overlay,
        source="dash",
    ),
    DemoSpec(
        "dnd-kit-typed-drop",
        "dnd-kit",
        "限制放置类型",
        "将卡片或便签拖到放置区，查看哪些类型被接收",
        typed_drop,
        python_preamble="import json\nfrom dash import Input, Output\nfrom dash.exceptions import PreventUpdate",
        python_callback=TYPED_DROP_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "dnd-kit-horizontal",
        "dnd-kit",
        "限定拖动方向",
        "通过 axis 将拖动限制在水平方向，过程无需 Dash 回调",
        horizontal_drag,
        source="dash",
    ),
    DemoSpec(
        "dnd-kit-sortable",
        "dnd-kit",
        "可排序元素",
        "使用拖拽手柄调整 5 个列表项的顺序，并监听 dragEvent",
        sortable,
        python_callback=SORTABLE_CALLBACK,
        python_preamble="from dash import ClientsideFunction, Input, Output, State\nfrom dash.exceptions import PreventUpdate",
        javascript=bundled_clientside_script("dnd-sort-order.js") + "\n" + bundled_clientside_script("dnd-sortable.js"),
        source="dash",
    ),
)
