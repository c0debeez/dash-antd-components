"""Dynamic form-list demonstrations backed by stable Dash pattern IDs."""

from __future__ import annotations

from dash import dcc, html

import dash_antd_components as dac


def user_row(user_id, first="", last=""):
    return dac.Flex(
        [
            dac.FormItem(
                dac.Input(id={"type": "form-users-first", "index": user_id}, value=first, placeholder="名字"),
                style={"flex": 1, "marginBottom": 0},
            ),
            dac.FormItem(
                dac.Input(id={"type": "form-users-last", "index": user_id}, value=last, placeholder="姓氏"),
                style={"flex": 1, "marginBottom": 0},
            ),
            dac.Icon(
                icon="minus-circle-outlined",
                id={"type": "form-users-remove", "index": user_id},
                n_clicks=0,
                ariaLabel="删除用户",
                style={"cursor": "pointer", "fontSize": 20},
            ),
        ],
        gap="small",
        align="start",
        style={"marginBottom": 8},
    )


def nested_list():
    return html.Div(
        [
            dcc.Store(id="form-users-state", data={"ids": [], "nextId": 0}),
            dac.Form(
                [
                    html.Div(id="form-users-list"),
                    dac.FormItem(
                        dac.Button(
                            "添加用户",
                            id="form-users-add",
                            type="dashed",
                            icon=dac.Icon(icon="plus-outlined"),
                            block=True,
                        )
                    ),
                    dac.FormItem(dac.Button("提交", type="primary", htmlType="submit")),
                ],
                id="form-users-form",
                name="dynamic_form_nest_item",
                autoComplete="off",
                style={"maxWidth": 600},
            ),
            dac.FormErrorList(id="form-users-errors", errors=[]),
            dac.Highlight("{}", id="form-users-output", language="json", copyable=False),
        ]
    )


def sortable_row(user_id, index, first="", last=""):
    return dac.Sortable(
        html.Div(
            [
                dac.Input(id={"type": "form-sortable-first", "index": user_id}, value=first, placeholder="名字"),
                dac.Input(id={"type": "form-sortable-last", "index": user_id}, value=last, placeholder="姓氏"),
                dac.Icon(
                    icon="minus-circle-outlined",
                    id={"type": "form-sortable-remove", "index": user_id},
                    n_clicks=0,
                    ariaLabel="删除用户",
                    style={"cursor": "pointer", "fontSize": 20},
                ),
            ],
            style={
                "display": "grid",
                "gridTemplateColumns": "minmax(0, 1fr) minmax(0, 1fr) 20px",
                "alignItems": "center",
                "gap": 8,
                "flex": "1 1 auto",
                "minWidth": 0,
            },
        ),
        id=f"form-sortable-{user_id}",
        sortableId=f"form-sortable-{user_id}",
        index=index,
        group="form-sortable",
        handle=dac.Icon(icon="holder-outlined"),
        handleAriaLabel="拖动排序",
        handleClassName="border-0 bg-transparent rounded hover:bg-[var(--ant-color-fill-tertiary)]",
        handleStyle={"order": -1, "width": 32, "height": 32, "padding": 0, "cursor": "move"},
        style={"display": "flex", "alignItems": "center", "gap": 8, "maxWidth": 560, "marginBottom": 8},
        publishState=False,
        feedback="move",
        dropAnimation=None,
        transition={"duration": 200, "easing": "cubic-bezier(0.25, 1, 0.5, 1)", "idle": False},
    )


def sortable_list():
    ids = []
    return html.Div(
        [
            dac.DragDropProvider(
                html.Div(
                    [sortable_row(user_id, index) for index, user_id in enumerate(ids)],
                    id="form-sortable-list",
                    className="dnd-kit-demo-boundary",
                ),
                id="form-sortable-provider",
                axis="vertical",
                pointerActivationDistance=1,
                boundarySelector=".dnd-kit-demo-boundary",
                publishState=False,
            ),
            dcc.Store(id="form-sortable-order", data={"revision": 0, "ids": [f"form-sortable-{index}" for index in ids]}),
            dcc.Store(id="form-sortable-event"),
            dcc.Store(id="form-sortable-next", data=0),
            dac.Button(
                "添加字段",
                id="form-sortable-add",
                type="dashed",
                icon=dac.Icon(icon="plus-outlined"),
                block=True,
                style={"marginTop": 8},
            ),
            dac.Button("提交", id="form-sortable-submit", type="primary", style={"marginTop": 24}),
            dcc.Store(id="form-sortable-output"),
        ],
        style={"maxWidth": 600},
    )


def complex_item(item, position, values):
    item_id = item["id"]
    sub_rows = [
        dac.Space(
            [
                dac.Input(
                    id={"type": "form-complex-first", "index": f"{item_id}:{sub_id}"},
                    value=values.get((item_id, sub_id, "first"), ""),
                    placeholder="第一项",
                ),
                dac.Input(
                    id={"type": "form-complex-second", "index": f"{item_id}:{sub_id}"},
                    value=values.get((item_id, sub_id, "second"), ""),
                    placeholder="第二项",
                ),
                dac.Icon(
                    icon="close-outlined",
                    id={"type": "form-complex-remove-sub", "index": f"{item_id}:{sub_id}"},
                    n_clicks=0,
                    ariaLabel="删除子项",
                    style={"cursor": "pointer"},
                ),
            ],
            wrap=True,
            key=f"sub-{item_id}-{sub_id}",
        )
        for sub_id in item["subIds"]
    ]
    return dac.Card(
        dac.Flex(
            [
                dac.FormItem(
                    dac.Input(
                        id={"type": "form-complex-name", "index": item_id},
                        value=values.get((item_id, None, "name"), ""),
                    ),
                    label="名称",
                ),
                dac.FormItem(
                    dac.Flex(
                        [
                            *sub_rows,
                            dac.Button("添加子项", id={"type": "form-complex-add-sub", "index": item_id}, type="dashed"),
                        ],
                        vertical=True,
                        gap="small",
                    ),
                    label="列表",
                ),
            ],
            vertical=True,
        ),
        title=f"项目 {position + 1}",
        extra=dac.Icon(
            icon="close-outlined",
            id={"type": "form-complex-remove", "index": item_id},
            n_clicks=0,
            ariaLabel="删除项目",
            style={"cursor": "pointer"},
        ),
        size="small",
    )


def complex_list():
    initial = {"items": [{"id": 0, "subIds": [], "nextSubId": 0}], "nextId": 1}
    return html.Div(
        [
            dcc.Store(id="form-complex-state", data=initial),
            dac.Form(
                [
                    dac.Flex(
                        [complex_item(initial["items"][0], 0, {})],
                        id="form-complex-items",
                        vertical=True,
                        gap="middle",
                    ),
                    dac.FormItem(dac.Button("添加项目", id="form-complex-add", type="dashed", block=True)),
                ],
                labelCol={"span": 6},
                wrapperCol={"span": 18},
                style={"maxWidth": 600},
            ),
            dac.Highlight("{}", id="form-complex-output", language="json", copyable=False),
        ]
    )
