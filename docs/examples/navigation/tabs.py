from __future__ import annotations

from dash import Input, Output, State, ctx, html
from dash.exceptions import PreventUpdate

import dash_antd_components as dac

from ...i18n import localize_component, normalize_locale
from ..spec import DemoSpec

TABS_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tabs = dacfuncs.tabs || {};

dacfuncs.tabs.indicatorSize = function (origin, options) {
    return Math.max(origin - options.subtract, 0);
};

dacfuncs.tabs.stickyTabBar = function (props, DefaultTabBar, options, context) {
    return React.createElement(
        "div",
        {
            style: {
                position: "sticky",
                top: options.offsetTop,
                bottom: options.offsetBottom,
                zIndex: 1
            }
        },
        React.createElement(DefaultTabBar, Object.assign({}, props, {
            style: Object.assign({}, props.style, {
                marginBottom: 0,
                background: context.token.colorBgContainer
            })
        }))
    );
};

dacfuncs.tabs.draggableTabBar = function (props, DefaultTabBar, options) {
    var Sortable = window.dash_antd_components.Sortable;
    return React.createElement(
        React.Fragment,
        {key: "tabs-draggable-" + options.keys.join("-")},
        React.createElement(
            DefaultTabBar,
            props,
            function (node) {
                var tabKey = node.props["data-node-key"];
                return React.createElement(
                    React.Fragment,
                    {key: tabKey},
                    React.createElement(
                        Sortable,
                        {
                            sortableId: options.idPrefix + tabKey,
                            index: options.keys.indexOf(tabKey),
                            group: options.group,
                            asChild: true,
                            className: (
                                "data-[dnd-state=dragging]:text-[var(--ant-color-primary)] " +
                                "data-[dnd-state=dragging]:opacity-70"
                            ),
                            style: {
                                cursor: "move",
                                touchAction: "none"
                            }
                        },
                        node
                    )
                );
            }
        )
    );
};

dacfuncs.tabs.semanticStyles = function (info, options, context) {
    if (info && info.props && info.props.type === "card") {
        return {
            root: {
                backgroundColor: context.token.colorFillQuaternary,
                borderColor: context.token.colorBorder
            },
            header: {
                textAlign: "start"
            }
        };
    }
    return {};
};"""

BASE_ITEMS = [
    {"key": "1", "label": "标签页 1", "children": "标签页 1 的内容"},
    {"key": "2", "label": "标签页 2", "children": "标签页 2 的内容"},
    {"key": "3", "label": "标签页 3", "children": "标签页 3 的内容"},
]

EDITABLE_ITEMS = [
    {"key": "1", "label": "标签页 1", "children": "标签页 1 的内容"},
    {"key": "2", "label": "标签页 2", "children": "标签页 2 的内容"},
    {"key": "3", "label": "标签页 3", "children": "标签页 3 的内容", "closable": False},
]


def basic():
    return dac.Tabs(defaultActiveKey="1", items=BASE_ITEMS)


def disabled():
    return dac.Tabs(
        defaultActiveKey="1",
        items=[
            {"key": "1", "label": "标签页 1", "children": "标签页 1 的内容"},
            {"key": "2", "label": "标签页 2", "children": "标签页 2 的内容", "disabled": True},
            {"key": "3", "label": "标签页 3", "children": "标签页 3 的内容"},
        ],
    )


def centered():
    return dac.Tabs(defaultActiveKey="1", centered=True, items=BASE_ITEMS)


def icon():
    return dac.Tabs(
        defaultActiveKey="2",
        items=[
            {
                "key": "1",
                "label": "标签页 1",
                "children": "标签页 1 的内容",
                "icon": dac.Icon(icon="AppleOutlined"),
            },
            {
                "key": "2",
                "label": "标签页 2",
                "children": "标签页 2 的内容",
                "icon": dac.Icon(icon="AndroidOutlined"),
            },
        ],
    )


def indicator():
    return html.Div(
        [
            dac.Segmented(
                id="tabs-indicator-align",
                value="center",
                options=[
                    {"label": "起始", "value": "start"},
                    {"label": "居中", "value": "center"},
                    {"label": "末尾", "value": "end"},
                ],
                style={"marginBottom": 8},
            ),
            dac.Tabs(
                id="tabs-indicator-demo",
                defaultActiveKey="1",
                items=BASE_ITEMS,
                indicator={
                    "size": {
                        "function": "tabs.indicatorSize",
                        "options": {"subtract": 20},
                    },
                    "align": "center",
                },
            ),
        ]
    )


def slide():
    items = [
        {
            "key": str(index),
            "label": html.Span(["标签页", f"-{index}"]),
            "children": html.Span(["标签页内容", f" {index}"]),
            "disabled": index == 28,
        }
        for index in range(30)
    ]
    return dac.Flex(
        [
            dac.RadioGroup(
                id="tabs-slide-placement",
                value="top",
                optionType="button",
                options=[
                    {"label": "横向", "value": "top"},
                    {"label": "纵向", "value": "start"},
                ],
            ),
            dac.Tabs(
                id="tabs-slide-demo",
                defaultActiveKey="1",
                tabPlacement="top",
                style={"height": 220},
                items=items,
            ),
        ],
        vertical=True,
        gap="small",
    )


def extra():
    return dac.Flex(
        [
            dac.Tabs(
                items=BASE_ITEMS,
                tabBarExtraContent={"right": dac.Button("附加操作")},
            ),
            dac.Divider(),
            dac.Text("也可以指定附加内容的位置，或同时显示在两侧"),
            dac.CheckboxGroup(
                id="tabs-extra-position",
                value=["left", "right"],
                options=[
                    {"label": "左侧", "value": "left"},
                    {"label": "右侧", "value": "right"},
                ],
            ),
            dac.Tabs(
                id="tabs-extra-demo",
                items=BASE_ITEMS,
                tabBarExtraContent={
                    "left": dac.Button("左侧附加操作", style={"marginInlineEnd": 16}),
                    "right": dac.Button("右侧附加操作", style={"marginInlineStart": 16}),
                },
            ),
        ],
        vertical=True,
        gap="small",
    )


def sizes():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="tabs-size-value",
                value="small",
                optionType="button",
                options=[
                    {"label": "小", "value": "small"},
                    {"label": "中", "value": "medium"},
                    {"label": "大", "value": "large"},
                ],
            ),
            dac.Tabs(
                id="tabs-size-line",
                defaultActiveKey="1",
                size="small",
                items=BASE_ITEMS,
            ),
            dac.Tabs(
                id="tabs-size-card",
                defaultActiveKey="1",
                type="card",
                size="small",
                items=[
                    {
                        "key": item["key"],
                        "label": html.Span(["卡片", " ", item["label"]]),
                        "children": item["children"],
                    }
                    for item in BASE_ITEMS
                ],
            ),
            dac.Tabs(
                id="tabs-size-editable",
                type="editable-card",
                size="small",
                activeKey="1",
                items=EDITABLE_ITEMS,
            ),
        ],
        vertical=True,
        gap="large",
    )


def placement():
    return dac.Flex(
        [
            dac.Space(
                [
                    dac.Text("页签位置："),
                    dac.RadioGroup(
                        id="tabs-placement-value",
                        value="start",
                        optionType="button",
                        options=[
                            {"label": "顶部", "value": "top"},
                            {"label": "底部", "value": "bottom"},
                            {"label": "起始侧", "value": "start"},
                            {"label": "结束侧", "value": "end"},
                        ],
                    ),
                ],
                wrap=True,
            ),
            dac.Tabs(
                id="tabs-placement-demo",
                tabPlacement="start",
                items=BASE_ITEMS,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def card():
    return dac.Tabs(defaultActiveKey="1", type="card", items=BASE_ITEMS)


def editable_card():
    return dac.Tabs(
        id="tabs-editable-demo",
        type="editable-card",
        activeKey="1",
        items=EDITABLE_ITEMS,
    )


def custom_add_trigger():
    return dac.Flex(
        [
            dac.Button("新增", id="tabs-custom-add-button"),
            dac.Tabs(
                id="tabs-custom-add-demo",
                hideAdd=True,
                type="editable-card",
                activeKey="1",
                items=BASE_ITEMS[:2],
            ),
        ],
        vertical=True,
        gap="medium",
    )


def custom_tab_bar():
    items = [
        {
            **item,
            "style": {"height": 200} if item["key"] == "1" else None,
        }
        for item in BASE_ITEMS
    ]
    return dac.Tabs(
        defaultActiveKey="1",
        items=items,
        renderTabBar={
            "function": "tabs.stickyTabBar",
            "options": {"offsetTop": 64, "offsetBottom": 20},
        },
    )


def draggable_tabs():
    return dac.DragDropProvider(
        dac.Tabs(
            id="tabs-draggable-demo",
            defaultActiveKey="1",
            items=BASE_ITEMS,
            rootClassName="m-0",
            renderTabBar={
                "function": "tabs.draggableTabBar",
                "options": {
                    "idPrefix": "tabs-draggable-",
                    "group": "tabs-draggable",
                    "keys": [item["key"] for item in BASE_ITEMS],
                },
            },
        ),
        id="tabs-draggable-provider",
        eventTypes=["dragEnd"],
        pointerActivationDistance=10,
    )


def semantic_style():
    shared = {
        "items": BASE_ITEMS,
        "defaultActiveKey": "1",
        "classNames": {"root": ("mb-2.5 border-2 border-dashed border-[var(--ant-color-border)] p-4")},
    }
    return dac.Flex(
        [
            dac.Tabs(
                **shared,
                styles={
                    "root": {
                        "borderWidth": 2,
                        "borderStyle": "dashed",
                        "borderColor": "var(--ant-color-border)",
                        "padding": 16,
                        "marginBottom": 10,
                    },
                    "header": {"backgroundColor": "var(--ant-color-fill-quaternary)"},
                    "item": {
                        "fontWeight": "bold",
                        "color": "var(--ant-color-primary)",
                        "padding": "6px 10px",
                    },
                    "indicator": {
                        "backgroundColor": "var(--ant-color-error-border)",
                        "height": 4,
                    },
                    "body": {"backgroundColor": "var(--ant-color-fill-quaternary)"},
                    "content": {"padding": 16},
                },
            ),
            dac.Tabs(
                **shared,
                tabPlacement="start",
                type="card",
                styles={"function": "tabs.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Tabs(
                id="tabs-state-demo",
                defaultActiveKey="1",
                items=BASE_ITEMS,
            ),
            dac.Text(
                "先点击当前的标签页 1，再点击标签页 2；前者只记录点击，后者同时记录点击和切换",
                type="secondary",
            ),
            html.Pre(
                [
                    "activeKey=1     ",
                    "当前活动页签（由 defaultActiveKey 初始化）",
                    "\nclickedKey=None ",
                    "尚未点击任何页签",
                    "\nn_changes=0    ",
                    "活动页签切换次数",
                    "\nn_clicks=0     ",
                    "页签点击次数",
                ],
                id="tabs-state-output",
                className=("m-0 whitespace-pre-wrap rounded-md bg-slate-50 p-4 text-sm dark:bg-[#1f1f1f]"),
            ),
        ],
        vertical=True,
        gap="medium",
    )


INDICATOR_CALLBACK = """
@app.callback(
    Output("tabs-indicator-demo", "indicator"),
    Input("tabs-indicator-align", "value"),
)
def update_indicator(align):
    return {
        "size": {
            "function": "tabs.indicatorSize",
            "options": {"subtract": 20},
        },
        "align": align,
    }
"""

SLIDE_CALLBACK = """
@app.callback(
    Output("tabs-slide-demo", "tabPlacement"),
    Input("tabs-slide-placement", "value"),
)
def update_slide_placement(value):
    return value
"""

EXTRA_CALLBACK = """
@app.callback(
    Output("tabs-extra-demo", "tabBarExtraContent"),
    Input("tabs-extra-position", "value"),
)
def update_extra_content(positions):
    content = {}
    if "left" in (positions or []):
        content["left"] = dac.Button("左侧附加操作", style={"marginInlineEnd": 16})
    if "right" in (positions or []):
        content["right"] = dac.Button("右侧附加操作", style={"marginInlineStart": 16})
    return content or None
"""

SIZE_CALLBACK = """
@app.callback(
    Output("tabs-size-line", "size"),
    Output("tabs-size-card", "size"),
    Output("tabs-size-editable", "size"),
    Input("tabs-size-value", "value"),
)
def update_sizes(value):
    return value, value, value
"""

PLACEMENT_CALLBACK = """
@app.callback(
    Output("tabs-placement-demo", "tabPlacement"),
    Input("tabs-placement-value", "value"),
)
def update_placement(value):
    return value
"""

EDITABLE_CALLBACK = """
@app.callback(
    Output("tabs-editable-demo", "items"),
    Output("tabs-editable-demo", "activeKey"),
    Input("tabs-editable-demo", "n_edits"),
    State("tabs-editable-demo", "editAction"),
    State("tabs-editable-demo", "editedKey"),
    State("tabs-editable-demo", "items"),
    State("tabs-editable-demo", "activeKey"),
    prevent_initial_call=True,
)
def edit_tabs(n_edits, action, target_key, items, active_key):
    if action == "add":
        new_key = f"newTab{n_edits}"
        return [
            *items,
            {"key": new_key, "label": "新标签页", "children": "新标签页的内容"},
        ], new_key

    target_index = next(index for index, item in enumerate(items) if item["key"] == target_key)
    new_items = [item for item in items if item["key"] != target_key]
    if target_key == active_key and new_items:
        active_key = new_items[min(target_index, len(new_items) - 1)]["key"]
    return new_items, active_key
"""

CUSTOM_ADD_CALLBACK = """
@app.callback(
    Output("tabs-custom-add-demo", "items"),
    Output("tabs-custom-add-demo", "activeKey"),
    Input("tabs-custom-add-button", "n_clicks"),
    State("tabs-custom-add-demo", "items"),
    prevent_initial_call=True,
)
def add_custom_tab(n_clicks, items):
    new_key = f"newTab{n_clicks}"
    return [
        *items,
        {"key": new_key, "label": "新标签页", "children": "新标签页的内容"},
    ], new_key
"""

DRAGGABLE_CALLBACK = """
@app.callback(
    Output("tabs-draggable-demo", "items"),
    Output("tabs-draggable-demo", "renderTabBar"),
    Input("tabs-draggable-provider", "dragEvent"),
    State("tabs-draggable-demo", "items"),
    prevent_initial_call=True,
)
def reorder_tabs(event, items):
    if not event or event["type"] != "dragEnd" or event["canceled"]:
        raise PreventUpdate

    source = event.get("source") or {}
    source_index = source.get("initialIndex")
    target_index = source.get("index")
    if (
        not isinstance(source_index, int)
        or not isinstance(target_index, int)
        or source_index == target_index
    ):
        raise PreventUpdate

    reordered = [{**item} for item in items]
    moved_item = reordered.pop(source_index)
    reordered.insert(target_index, moved_item)
    return reordered, {
        "function": "tabs.draggableTabBar",
        "options": {
            "idPrefix": "tabs-draggable-",
            "group": "tabs-draggable",
            "keys": [item["key"] for item in reordered],
        },
    }
"""

STATE_CALLBACK = """
@app.callback(
    Output("tabs-state-output", "children"),
    Input("tabs-state-demo", "activeKey"),
    Input("tabs-state-demo", "clickedKey"),
    Input("tabs-state-demo", "n_changes"),
    Input("tabs-state-demo", "n_clicks"),
)
def show_tabs_state(active_key, clicked_key, changes, clicks):
    return [
        f"activeKey={active_key}     ",
        "当前活动页签（仅切换时变化）",
        f"\\nclickedKey={clicked_key} ",
        "最近点击页签（点击当前页签也会变化）",
        f"\\nn_changes={changes or 0}    ",
        "活动页签切换次数",
        f"\\nn_clicks={clicks or 0}     ",
        "页签点击次数",
    ]
"""


DEMOS = (
    DemoSpec("tabs-basic", "tabs", "基本", "默认选中第一项", basic),
    DemoSpec("tabs-disabled", "tabs", "禁用", "禁用某一项", disabled),
    DemoSpec("tabs-centered", "tabs", "居中", "标签居中展示", centered),
    DemoSpec("tabs-icon", "tabs", "图标", "有图标的标签", icon),
    DemoSpec(
        "tabs-indicator",
        "tabs",
        "指示条",
        "通过 indicator 自定义指示条宽度和对齐方式",
        indicator,
        javascript=TABS_JS,
        python_callback=INDICATOR_CALLBACK,
    ),
    DemoSpec(
        "tabs-slide",
        "tabs",
        "滑动",
        "可以左右、上下滑动，容纳更多标签",
        slide,
        python_callback=SLIDE_CALLBACK,
    ),
    DemoSpec(
        "tabs-extra",
        "tabs",
        "附加内容",
        "在页签两边添加附加操作",
        extra,
        python_callback=EXTRA_CALLBACK,
    ),
    DemoSpec(
        "tabs-size",
        "tabs",
        "大小",
        "展示三种尺寸和页签类型",
        sizes,
        python_callback=SIZE_CALLBACK,
    ),
    DemoSpec(
        "tabs-placement",
        "tabs",
        "位置",
        "设置页签的位置",
        placement,
        python_callback=PLACEMENT_CALLBACK,
    ),
    DemoSpec("tabs-card", "tabs", "卡片式页签", "卡片式页签用于容器顶部", card),
    DemoSpec(
        "tabs-editable",
        "tabs",
        "新增和关闭页签",
        "动态新增和关闭页签",
        editable_card,
        python_callback=EDITABLE_CALLBACK,
    ),
    DemoSpec(
        "tabs-custom-add",
        "tabs",
        "自定义新增页签触发器",
        "隐藏默认新增按钮并使用自定义触发器",
        custom_add_trigger,
        python_callback=CUSTOM_ADD_CALLBACK,
    ),
    DemoSpec(
        "tabs-custom-tab-bar",
        "tabs",
        "自定义页签头",
        "通过 renderTabBar 自定义吸顶页签头",
        custom_tab_bar,
        javascript=TABS_JS,
    ),
    DemoSpec(
        "tabs-draggable",
        "tabs",
        "可拖拽标签",
        "结合 DndKit 的 Sortable 拖拽调整页签顺序",
        draggable_tabs,
        javascript=TABS_JS,
        python_callback=DRAGGABLE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "tabs-style-class",
        "tabs",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象或命名函数引用",
        semantic_style,
        javascript=TABS_JS,
    ),
    DemoSpec(
        "tabs-dash-state",
        "tabs",
        "Dash 状态回调",
        "区分活动页签变化和页签点击事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def _edit_items(n_edits, action, target_key, items, active_key, locale="zh-cn"):
    if action == "add":
        new_key = f"newTab{n_edits}"
        return [
            *items,
            {
                "key": new_key,
                "label": localize_component("新标签页", locale),
                "children": localize_component("新标签页的内容", locale),
            },
        ], new_key

    if action != "remove" or not target_key:
        raise PreventUpdate

    target_index = next(index for index, item in enumerate(items) if item["key"] == target_key)
    new_items = [item for item in items if item["key"] != target_key]
    if target_key == active_key and new_items:
        active_key = new_items[min(target_index, len(new_items) - 1)]["key"]
    return new_items, active_key


def register_callbacks(app):  # noqa: C901
    @app.callback(
        Output("tabs-indicator-demo", "indicator"),
        Input("tabs-indicator-align", "value"),
    )
    def update_indicator(align):
        return {
            "size": {
                "function": "tabs.indicatorSize",
                "options": {"subtract": 20},
            },
            "align": align,
        }

    @app.callback(
        Output("tabs-slide-demo", "tabPlacement"),
        Input("tabs-slide-placement", "value"),
    )
    def update_slide_placement(value):
        return value

    @app.callback(
        Output("tabs-extra-demo", "tabBarExtraContent"),
        Input("tabs-extra-position", "value"),
        State("usage-preferences", "data"),
    )
    def update_extra_content(positions, preferences):
        locale = normalize_locale(preferences)
        content = {}
        if "left" in (positions or []):
            content["left"] = dac.Button(
                localize_component("左侧附加操作", locale),
                style={"marginInlineEnd": 16},
            )
        if "right" in (positions or []):
            content["right"] = dac.Button(
                localize_component("右侧附加操作", locale),
                style={"marginInlineStart": 16},
            )
        return content or None

    @app.callback(
        Output("tabs-size-line", "size"),
        Output("tabs-size-card", "size"),
        Output("tabs-size-editable", "size"),
        Input("tabs-size-value", "value"),
    )
    def update_sizes(value):
        return value, value, value

    @app.callback(
        Output("tabs-size-editable", "items"),
        Output("tabs-size-editable", "activeKey"),
        Input("tabs-size-editable", "n_edits"),
        State("tabs-size-editable", "editAction"),
        State("tabs-size-editable", "editedKey"),
        State("tabs-size-editable", "items"),
        State("tabs-size-editable", "activeKey"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )
    def edit_size_tabs(n_edits, action, target_key, items, active_key, preferences):
        return _edit_items(
            n_edits,
            action,
            target_key,
            items,
            active_key,
            normalize_locale(preferences),
        )

    @app.callback(
        Output("tabs-placement-demo", "tabPlacement"),
        Input("tabs-placement-value", "value"),
    )
    def update_placement(value):
        return value

    @app.callback(
        Output("tabs-editable-demo", "items"),
        Output("tabs-editable-demo", "activeKey"),
        Input("tabs-editable-demo", "n_edits"),
        State("tabs-editable-demo", "editAction"),
        State("tabs-editable-demo", "editedKey"),
        State("tabs-editable-demo", "items"),
        State("tabs-editable-demo", "activeKey"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )
    def edit_tabs(n_edits, action, target_key, items, active_key, preferences):
        return _edit_items(
            n_edits,
            action,
            target_key,
            items,
            active_key,
            normalize_locale(preferences),
        )

    @app.callback(
        Output("tabs-custom-add-demo", "items"),
        Output("tabs-custom-add-demo", "activeKey"),
        Input("tabs-custom-add-button", "n_clicks"),
        Input("tabs-custom-add-demo", "n_edits"),
        State("tabs-custom-add-demo", "editAction"),
        State("tabs-custom-add-demo", "editedKey"),
        State("tabs-custom-add-demo", "items"),
        State("tabs-custom-add-demo", "activeKey"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )
    def edit_custom_tabs(add_clicks, n_edits, action, target_key, items, active_key, preferences):
        locale = normalize_locale(preferences)
        if ctx.triggered_id == "tabs-custom-add-button":
            return _edit_items(add_clicks, "add", None, items, active_key, locale)
        return _edit_items(n_edits, action, target_key, items, active_key, locale)

    @app.callback(
        Output("tabs-draggable-demo", "items"),
        Output("tabs-draggable-demo", "renderTabBar"),
        Input("tabs-draggable-provider", "dragEvent"),
        State("tabs-draggable-demo", "items"),
        prevent_initial_call=True,
    )
    def reorder_tabs(event, items):
        if not event or event["type"] != "dragEnd" or event["canceled"]:
            raise PreventUpdate

        source = event.get("source") or {}
        source_index = source.get("initialIndex")
        target_index = source.get("index")
        if not isinstance(source_index, int) or not isinstance(target_index, int) or source_index == target_index:
            raise PreventUpdate

        reordered = [{**item} for item in items]
        moved_item = reordered.pop(source_index)
        reordered.insert(target_index, moved_item)
        return reordered, {
            "function": "tabs.draggableTabBar",
            "options": {
                "idPrefix": "tabs-draggable-",
                "group": "tabs-draggable",
                "keys": [item["key"] for item in reordered],
            },
        }

    @app.callback(
        Output("tabs-state-output", "children"),
        Input("tabs-state-demo", "activeKey"),
        Input("tabs-state-demo", "clickedKey"),
        Input("tabs-state-demo", "n_changes"),
        Input("tabs-state-demo", "n_clicks"),
        State("usage-preferences", "data"),
    )
    def show_tabs_state(active_key, clicked_key, changes, clicks, preferences):
        locale = normalize_locale(preferences)
        return [
            f"activeKey={active_key}     ",
            localize_component("当前活动页签（仅切换时变化）", locale),
            f"\nclickedKey={clicked_key} ",
            localize_component("最近点击页签（点击当前页签也会变化）", locale),
            f"\nn_changes={changes or 0}    ",
            localize_component("活动页签切换次数", locale),
            f"\nn_clicks={clicks or 0}     ",
            localize_component("页签点击次数", locale),
        ]
