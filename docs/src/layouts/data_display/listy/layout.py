from __future__ import annotations

from typing import TypedDict

import dash_antd_components as dac

from ...spec import DemoSpec


class Contact(TypedDict):
    id: int
    name: str


class Notification(TypedDict):
    id: int
    user: str
    message: str
    time: str


BASIC_ITEMS = [{"id": index, "children": f"Item {index}"} for index in range(20)]
VIRTUAL_ITEMS = [{"id": index, "children": f"Virtual item {index}"} for index in range(10_000)]
CONTACTS: list[Contact] = [
    {"id": index, "name": name}
    for index, name in enumerate(
        [
            "Aaron Baker",
            "Alice Adams",
            "Bella Carter",
            "Brian Diaz",
            "Chloe Evans",
            "Colin Foster",
            "Daisy Garcia",
            "David Hayes",
            "Elena Ingram",
            "Eric Jensen",
            "Fiona Kim",
            "Frank Lopez",
            "Grace Miller",
            "Gavin Nguyen",
            "Hannah Ortiz",
            "Henry Parker",
            "Iris Quincy",
            "Ivan Reed",
            "Jack Smith",
            "Julia Turner",
        ]
    )
]
USERS = ["Olivia", "Liam", "Emma", "Noah", "Ava", "Ethan", "Sophia", "Lucas"]
MESSAGES = [
    "commented on your merge request",
    (
        "invited you to the quarterly planning review. Please confirm your availability "
        "before Friday so the agenda can be finalized in time."
    ),
    "mentioned you in the design review thread",
    "assigned you a task that is due next Monday. It covers the remaining accessibility issues found in the latest audit.",
    "starred the report you shared yesterday",
    "requested changes on your pull request. Most of the comments are about naming and the test coverage of the new cache layer.",
]
NOTIFICATIONS: list[Notification] = [
    {
        "id": index,
        "user": USERS[index % len(USERS)],
        "message": MESSAGES[index % len(MESSAGES)],
        "time": f"{(8 + index) % 24:02d}:{(index * 17) % 60:02d}",
    }
    for index in range(12)
]
PAGE_SIZE = 50
INFINITE_ITEMS = [{"id": index, "children": f"Item {index}"} for index in range(PAGE_SIZE)]
CONTACT_COLORS = ["#f56a00", "#7265e6", "#ffbf00", "#00a2ae", "#87d068"]
NOTIFICATION_COLORS = ["#f56a00", "#7265e6", "#ffbf00", "#00a2ae"]
SORTABLE_ITEM_STYLE = {
    "display": "flex",
    "alignItems": "center",
    "gap": 8,
    "width": "100%",
}
SORTABLE_HANDLE_STYLE = {
    "order": -1,
    "width": 24,
    "height": 24,
    "padding": 0,
    "border": 0,
    "background": "transparent",
    "color": "inherit",
    "cursor": "move",
}


def _contact_items():
    return [
        {
            **contact,
            "children": dac.Flex(
                [
                    dac.Avatar(
                        contact["name"][0],
                        size="small",
                        style={"backgroundColor": CONTACT_COLORS[(ord(contact["name"][0]) - 65) % len(CONTACT_COLORS)]},
                    ),
                    contact["name"],
                ],
                align="center",
                gap="small",
            ),
        }
        for contact in CONTACTS
    ]


def _notification_items():
    return [
        {
            **item,
            "children": dac.Flex(
                [
                    dac.Avatar(
                        item["user"][0],
                        style={
                            "backgroundColor": NOTIFICATION_COLORS[USERS.index(item["user"]) % len(NOTIFICATION_COLORS)],
                            "flex": "none",
                        },
                    ),
                    dac.Flex(
                        [
                            dac.Flex(
                                [
                                    dac.Text(item["user"], strong=True),
                                    dac.Text(item["time"], type="secondary"),
                                ],
                                justify="space-between",
                                gap="small",
                            ),
                            dac.Text(item["message"], type="secondary"),
                        ],
                        vertical=True,
                        flex="auto",
                        style={"minWidth": 0},
                    ),
                ],
                gap="middle",
                align="flex-start",
            ),
        }
        for item in NOTIFICATIONS
    ]


LISTY_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.listy = dacfuncs.listy || {};

dacfuncs.listy.contactGroup = function(item) {
  return item.name.charAt(0).toUpperCase();
};

dacfuncs.listy.groupTitle = function(groupKey) {
  return groupKey;
};

dacfuncs.listy.semanticStyles = function() {
  return {
    root: { borderColor: 'var(--ant-color-primary-border)' },
    groupHeader: {
      color: 'var(--ant-color-primary-text)',
      background: 'var(--ant-color-primary-bg)'
    },
    item: { minHeight: 48 }
  };
};
"""


def basic():
    return dac.Listy(
        items=BASIC_ITEMS,
        height=400,
        rowKey="id",
    )


def item_field():
    return dac.Listy(
        items=[
            {
                "id": index,
                "content": dac.Tag(f"Task {index}", color="blue" if index % 2 else "green"),
            }
            for index in range(20)
        ],
        height=400,
        rowKey="id",
        itemRender="content",
    )


def virtual():
    return dac.Listy(
        items=VIRTUAL_ITEMS,
        height=400,
        rowKey="id",
        virtual=True,
    )


def _sortable_item(item_id: int, index: int):
    return {
        "id": item_id,
        "children": dac.Sortable(
            f"Item {item_id}",
            sortableId=item_id,
            index=index,
            group="listy-drag-sorting",
            data={"id": item_id},
            handle=dac.Icon(icon="holder-outlined"),
            handleStyle=SORTABLE_HANDLE_STYLE,
            style=SORTABLE_ITEM_STYLE,
        ),
    }


def drag_sorting():
    items = [_sortable_item(item_id, index) for index, item_id in enumerate(range(20))]
    return dac.DragDropProvider(
        dac.Listy(
            id="listy-drag-sorting-list",
            className="listy-drag-sorting-list",
            items=items,
            height=400,
            rowKey="id",
        ),
        id="listy-drag-sorting-provider",
        eventTypes=["dragEnd"],
        pointerActivationDistance=1,
    )


def grouped():
    return dac.Listy(
        items=_contact_items(),
        height=400,
        rowKey="id",
        group={
            "key": {"function": "listy.contactGroup"},
            "title": {"function": "listy.groupTitle"},
        },
        sticky=True,
    )


def rich_item_renderer():
    return dac.Listy(
        items=_notification_items(),
        height=400,
        rowKey="id",
    )


def infinite_loading():
    return dac.Flex(
        [
            dac.Listy(
                id="listy-infinite-demo",
                virtual=True,
                items=INFINITE_ITEMS,
                rowKey="id",
                height=400,
            ),
            dac.Flex(
                [
                    dac.Spin(id="listy-infinite-spinner", size="small", hidden=True),
                    dac.Text(
                        f"{PAGE_SIZE} items loaded",
                        id="listy-infinite-status",
                        type="secondary",
                    ),
                ],
                justify="center",
                align="center",
                style={"height": 24},
            ),
        ],
        vertical=True,
        gap="small",
    )


def semantic_style():
    return dac.Listy(
        items=_contact_items(),
        height=400,
        rowKey="id",
        group={
            "key": {"function": "listy.contactGroup"},
            "title": {"function": "listy.groupTitle"},
        },
        classNames={
            "root": "listy-semantic-root",
            "item": "listy-semantic-item",
            "groupHeader": "listy-semantic-group-header",
        },
        styles={"function": "listy.semanticStyles"},
    )


def imperative_scroll():
    items = [
        {
            "id": f"item-{index}",
            "children": f"Item {index}",
            "group": f"Group {index // 25 + 1}",
        }
        for index in range(200)
    ]
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Button("回到顶部", id="listy-scroll-top"),
                    dac.Button("定位第 151 项", id="listy-scroll-item", type="primary"),
                ],
                wrap=True,
            ),
            dac.Listy(
                id="listy-scroll-demo",
                items=items,
                height=360,
                rowKey="id",
                virtual=True,
            ),
        ],
        vertical=True,
        gap="middle",
    )


SCROLL_CALLBACK = """
@app.callback(
    Output("listy-scroll-demo", "scrollTo"),
    Input("listy-scroll-top", "n_clicks"),
    Input("listy-scroll-item", "n_clicks"),
    prevent_initial_call=True,
)
def scroll_listy(_top, _item):
    if ctx.triggered_id == "listy-scroll-item":
        return {"key": "item-150", "align": "top"}
    return 0
"""

INFINITE_CALLBACK = """
@app.callback(
    Output("listy-infinite-demo", "items"),
    Output("listy-infinite-status", "children"),
    Input("listy-infinite-demo", "scrollPosition"),
    State("listy-infinite-demo", "items"),
    prevent_initial_call=True,
    running=[
        (Output("listy-infinite-spinner", "hidden"), False, True),
        (Output("listy-infinite-status", "hidden"), True, False),
    ],
)
def load_more_items(position, items):
    if not position or position["scrollHeight"] - position["scrollTop"] - position["clientHeight"] > 200:
        return no_update, no_update
    time.sleep(0.6)
    offset = len(items or [])
    next_items = [*(items or []), *[
        {"id": offset + index, "children": f"Item {offset + index}"}
        for index in range(PAGE_SIZE)
    ]]
    return next_items, f"{len(next_items)} items loaded"
"""

DRAG_SORTING_CALLBACK = """
@app.callback(
    Output("listy-drag-sorting-list", "items"),
    Input("listy-drag-sorting-provider", "dragEvent"),
    State("listy-drag-sorting-list", "items"),
    prevent_initial_call=True,
)
def reorder_listy_items(event, items):
    if not event or event["type"] != "dragEnd" or event["canceled"]:
        return no_update

    source = event.get("source") or {}
    target = event.get("target") or {}
    source_id = source.get("id")
    target_id = target.get("id")
    if target_id is None or source_id == target_id:
        return no_update

    item_ids = [item["id"] for item in items]
    source_index = next(
        (index for index, item_id in enumerate(item_ids) if item_id == source_id),
        None,
    )
    target_index = next(
        (index for index, item_id in enumerate(item_ids) if item_id == target_id),
        None,
    )
    if source_index is None or target_index is None:
        return no_update

    item_ids.insert(target_index, item_ids.pop(source_index))
    return [_sortable_item(item_id, index) for index, item_id in enumerate(item_ids)]
"""


DEMOS = (
    DemoSpec(
        "listy-basic",
        "listy",
        "基本用法",
        "在 items 的 children 字段中直接传入列表项内容。",
        basic,
    ),
    DemoSpec(
        "listy-item-field",
        "listy",
        "指定内容字段",
        "使用 itemRender 指定携带 Dash 子组件的字段名。",
        item_field,
    ),
    DemoSpec(
        "listy-virtual",
        "listy",
        "虚拟列表",
        "仅渲染可视区域，可流畅承载一万条数据。",
        virtual,
    ),
    DemoSpec(
        "listy-drag-sorting",
        "listy",
        "拖拽排序",
        "使用 DndKit 和独立拖拽手柄调整列表项顺序。",
        drag_sorting,
        python_callback=DRAG_SORTING_CALLBACK,
    ),
    DemoSpec(
        "listy-group",
        "listy",
        "分组与吸顶标题",
        "按联系人首字母分组，并在滚动时固定当前分组标题。",
        grouped,
        javascript=LISTY_JS,
    ),
    DemoSpec(
        "listy-rich-item",
        "listy",
        "复杂列表项",
        "直接在 items 中组合头像、排版和多层 Dash 布局。",
        rich_item_renderer,
    ),
    DemoSpec(
        "listy-infinite",
        "listy",
        "无限加载",
        "接近列表底部时异步追加下一页数据，并显示加载状态。",
        infinite_loading,
        python_callback=INFINITE_CALLBACK,
    ),
    DemoSpec(
        "listy-style-class",
        "listy",
        "语义化样式",
        "通过 root、item 和 groupHeader 语义槽位定制样式和类名。",
        semantic_style,
        javascript=LISTY_JS,
    ),
    DemoSpec(
        "listy-scroll-to",
        "listy",
        "命令式滚动",
        "通过 Dash 回调更新 scrollTo，定位列表顶部或指定数据项。",
        imperative_scroll,
        python_callback=SCROLL_CALLBACK,
    ),
)
