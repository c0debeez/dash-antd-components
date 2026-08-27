from __future__ import annotations

import json

from dash import Input, Output, State, html, no_update
from dash.exceptions import PreventUpdate

import dash_antd_components as dac

from ..spec import DemoSpec

ITEM_STYLE = {
    "padding": "12px 16px",
    "border": "1px solid var(--ant-color-border)",
    "borderRadius": 6,
    "background": "var(--ant-color-bg-container)",
    "boxShadow": "var(--ant-box-shadow-tertiary)",
}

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
        style={**ITEM_STYLE, "width": 120, "textAlign": "center"},
    )
    return dac.DragDropProvider(
        [
            dac.Flex(
                [
                    dac.Droppable(
                        draggable,
                        id="dnd-basic-source",
                        dropId="basic-source",
                        accept="card",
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
        id="dnd-basic-provider",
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
        style={**ITEM_STYLE, "width": 120, "textAlign": "center"},
    )
    if (event.get("target") or {}).get("id") == "basic-target":
        return None, draggable
    return draggable, "放到这里"
"""


def sortable():
    items = list(range(1, 6))
    return dac.DragDropProvider(
        dac.Flex(
            [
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
                            "children": dac.Prism(
                                "拖动列表项以查看 dragEvent",
                                id="dnd-sortable-event",
                                className=(
                                    "m-0 min-h-32 overflow-auto whitespace-pre-wrap rounded-md "
                                    "border border-[var(--ant-color-border-secondary)] "
                                    "bg-[var(--ant-color-fill-quaternary)] p-4 text-sm"
                                ),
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
        ),
        id="dnd-sortable-provider",
        eventTypes=["dragStart", "dragOver", "dragEnd"],
    )


SORTABLE_CALLBACK = """
@app.callback(
    Output("dnd-sortable-list", "children"),
    Output("dnd-sortable-event", "code"),
    Input("dnd-sortable-provider", "dragEvent"),
    State("dnd-sortable-list", "children"),
    prevent_initial_call=True,
)
def move_sortable_item(event, children):
    if not event:
        raise PreventUpdate

    event_output = json.dumps(event, ensure_ascii=False, indent=2)
    if event["type"] != "dragEnd" or event["canceled"]:
        return no_update, event_output

    source = event.get("source") or {}
    source_id = source.get("id")
    target_index = source.get("index")
    items = [
        {**item, "props": {**item["props"]}}
        for item in children
    ]
    source_index = next(
        (index for index, item in enumerate(items) if str(item["props"].get("sortableId")) == str(source_id)),
        None,
    )
    if source_index is None or not isinstance(target_index, int) or source_index == target_index:
        return no_update, event_output
    moved_item = items.pop(source_index)
    items.insert(target_index, moved_item)
    for index, item in enumerate(items):
        item["props"]["index"] = index
    return items, event_output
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
        "dnd-kit-sortable",
        "dnd-kit",
        "可排序元素",
        "使用拖拽手柄调整 5 个列表项的顺序，并监听 dragEvent",
        sortable,
        python_callback=SORTABLE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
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
            style={**ITEM_STYLE, "width": 120, "textAlign": "center"},
        )
        if (event.get("target") or {}).get("id") == "basic-target":
            return None, draggable
        return draggable, "放到这里"

    @app.callback(
        Output("dnd-sortable-list", "children"),
        Output("dnd-sortable-event", "code"),
        Input("dnd-sortable-provider", "dragEvent"),
        State("dnd-sortable-list", "children"),
        prevent_initial_call=True,
    )
    def move_sortable_item(event, children):
        if not event:
            raise PreventUpdate

        event_output = json.dumps(event, ensure_ascii=False, indent=2)
        if event["type"] != "dragEnd" or event["canceled"]:
            return no_update, event_output

        source = event.get("source") or {}
        source_id = source.get("id")
        target_index = source.get("index")
        items = [{**item, "props": {**item["props"]}} for item in children]
        source_index = next(
            (index for index, item in enumerate(items) if str(item["props"].get("sortableId")) == str(source_id)),
            None,
        )
        if source_index is None or not isinstance(target_index, int) or source_index == target_index:
            return no_update, event_output
        moved_item = items.pop(source_index)
        items.insert(target_index, moved_item)
        for index, item in enumerate(items):
            item["props"]["index"] = index
        return items, event_output
