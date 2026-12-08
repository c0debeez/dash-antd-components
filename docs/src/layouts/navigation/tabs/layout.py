from __future__ import annotations

import json
from inspect import getsource
from typing import Any

from dash import dcc, html

import dash_antd_components as dac

from ....callbacks.navigation.tabs import register_tab_edits
from ....config import ASSETS_PATH
from ...spec import DemoSpec

TABS_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tabs = dacfuncs.tabs || {};

dacfuncs.tabs.indicatorSize = function (origin, options) {
    return Math.max(origin - options.subtract, 0);
};

dacfuncs.tabs.bareSvgIcon = function (props, DefaultTabBar, options) {
    const heart = React.createElement("svg", {
        viewBox: "0 0 24 24", width: "1em", height: "1em", fill: "currentColor", "aria-hidden": true,
    }, React.createElement("path", {
        d: "M12 20.7l-1.4-1.3C5.4 14.8 2 11.7 2 8a5 5 0 0 1 10-1.7A5 5 0 0 1 22 8c0 3.7-3.4 6.8-8.6 11.4L12 20.7z",
    }));
    return React.createElement(DefaultTabBar, props, node => {
        if (node.props["data-node-key"] !== options.key) return node;
        return React.cloneElement(node, {}, React.Children.map(node.props.children, child => {
            if (child?.props?.role !== "tab") return child;
            return React.cloneElement(child, {}, React.Children.map(child.props.children, content => {
                if (!content?.props?.className?.endsWith("-tab-icon")) return content;
                return React.cloneElement(content, {}, heart);
            }));
        }));
    });
};

dacfuncs.tabs.stickyTabBar = function (props, DefaultTabBar, options) {
    var tabBar = React.createElement(DefaultTabBar, Object.assign({}, props, {
        style: Object.assign({}, props.style, {
            background: "var(--ant-color-bg-container)"
        })
    }));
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
        tabBar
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
                            data: {key: tabKey},
                            asChild: true,
                            dropAnimation: null,
                            transition: {duration: 200, idle: false},
                            publishState: false,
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

"""

TABS_SEARCH_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.tabs = dacfuncs.tabs || {};

function NavigationTabsSearchPopup({menu, restTabs, onClose, options, activeKey, token}) {
    const [query, setQuery] = React.useState("");
    const menuRef = React.useRef(null);
    const keys = new Set(restTabs
        .filter(tab => String(tab.label).toLowerCase().includes(query.trim().toLowerCase()))
        .map(tab => tab.key));
    const children = [];
    React.Children.forEach(menu.props.children, child => {
        if (keys.has(child.key)) children.push(child);
    });
    return React.createElement(
        "div",
        {
            style: {
                width: 208, background: token.colorBgElevated,
                boxShadow: token.boxShadowSecondary, borderRadius: token.borderRadiusLG,
                overflow: "hidden",
            },
            onKeyDown: event => {
                if (event.key === "Escape") {
                    setQuery("");
                    onClose();
                    document.getElementById(menu.props.id.replace(/-popup$/, ""))?.focus();
                }
            },
        },
        React.createElement("div", {
            style: {padding: 8, borderBottom: "1px solid " + token.colorBorderSecondary},
        }, React.createElement("input", {
            type: "search",
            "aria-label": options.placeholder,
            placeholder: options.placeholder,
            value: query,
            onChange: event => setQuery(event.target.value),
            onKeyDown: event => {
                if (event.key === "ArrowDown" || event.key === "ArrowUp") {
                    event.preventDefault();
                    menuRef.current?.focus();
                }
            },
            style: {
                width: "100%", padding: "4px 8px", background: token.colorBgContainer,
                color: token.colorText, border: "1px solid " + token.colorBorder,
                borderRadius: token.borderRadius,
            },
        })),
        children.length ? React.createElement(
            "div", {style: {maxHeight: 300, overflowY: "auto"}},
            React.cloneElement(menu, {
                ref: menuRef,
                selectedKeys: [activeKey],
                onClick: info => {
                    setQuery("");
                    menu.props.onClick(info);
                },
            }, children)
        ) : React.createElement("div", {
            role: "status",
            style: {padding: 12, textAlign: "center", color: token.colorTextSecondary},
        }, options.empty)
    );
}

dacfuncs.tabs.popupRender = function (menu, {restTabs, onClose}, options, context) {
    return React.createElement(NavigationTabsSearchPopup, {
        menu, restTabs, onClose, options, activeKey: context.props.activeKey, token: context.token,
    });
};
"""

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
        renderTabBar={"function": "tabs.bareSvgIcon", "options": {"key": "3"}},
        items=[
            {
                "key": "1",
                "label": "标签页 1",
                "children": "标签页 1 的内容",
                "icon": dac.Icon(icon="apple-outlined"),
            },
            {
                "key": "2",
                "label": "标签页 2",
                "children": "标签页 2 的内容",
                "icon": dac.Icon(icon="android-outlined"),
            },
            {
                "key": "3",
                "label": "标签页 3",
                "children": "标签页 3 的内容",
                "icon": html.Span(),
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


def overflow_popup():
    return dac.Tabs(
        id="tabs-overflow-search-demo",
        activeKey="1",
        style={"maxWidth": 480},
        items=[
            {"key": str(index), "label": f"Tab-{index}", "children": f"Tab-{index}", "disabled": index == 28}
            for index in range(30)
        ],
        more={
            "trigger": "click",
            "popupRender": {
                "function": "tabs.popupRender",
                "options": {"placeholder": "搜索标签页", "empty": "未找到匹配的标签页"},
            },
        },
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


def editable_labels(tabs_id):
    return dcc.Store(id=f"{tabs_id}-new-labels", data={"label": "新标签页", "children": "新标签页的内容"})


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
            editable_labels("tabs-size-editable"),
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
    return html.Div(
        [
            dac.Tabs(id="tabs-editable-demo", type="editable-card", activeKey="1", items=EDITABLE_ITEMS),
            editable_labels("tabs-editable-demo"),
        ]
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
            editable_labels("tabs-custom-add-demo"),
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
        publishState=False,
    )


def semantic_style():
    shared: dict[str, Any] = {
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
                styles={
                    "root": {
                        "backgroundColor": "var(--ant-color-fill-quaternary)",
                        "borderColor": "var(--ant-color-border)",
                    },
                    "header": {"textAlign": "start"},
                },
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
                persistence=True,
                persisted_props=["activeKey"],
                persistence_type="local",
                items=BASE_ITEMS,
            ),
            dac.Text(
                "先点击当前的标签页 1，再点击标签页 2；前者只记录点击，后者同时记录点击和切换",
                type="secondary",
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            json.dumps(
                                {"activeKey": "1", "clickedKey": None, "n_clicks": 0},
                                ensure_ascii=False,
                                indent=2,
                            ),
                            id="tabs-state-output",
                            className=("m-0 whitespace-pre-wrap rounded-md bg-slate-50 p-4 text-sm dark:bg-[#1f1f1f]"),
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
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

TAB_EDITS_JS = (ASSETS_PATH / "js" / "navigation-parity-tabs.js").read_text(encoding="utf-8")
TAB_EDITS_CALLBACK = getsource(register_tab_edits).rstrip()
TAB_EDITS_PREAMBLE = "from dash import ClientsideFunction, Input, Output, State"

DRAGGABLE_CALLBACK = """
app.clientside_callback(
    ClientsideFunction(namespace="docs", function_name="reorderTabs"),
    Output("tabs-draggable-demo", "items"),
    Output("tabs-draggable-demo", "renderTabBar"),
    Input("tabs-draggable-provider", "dragEvent"),
    State("tabs-draggable-demo", "items"),
    prevent_initial_call=True,
)
"""
DRAGGABLE_JS = (
    TABS_JS
    + """
// tabs-drag-sorting.js
(function () {
    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.docs = window.dash_clientside.docs || {};

    window.dash_clientside.docs.reorderTabs = function (event, items) {
        const noUpdate = window.dash_clientside.no_update;
        const reordered = window.dash_clientside.docs.reorderDragItems(
            event, items, item => "tabs-draggable-" + item.key
        );
        if (reordered === noUpdate) return [noUpdate, noUpdate];
        return [
            reordered,
            {
                function: "tabs.draggableTabBar",
                options: {
                    idPrefix: "tabs-draggable-",
                    group: "tabs-draggable",
                    keys: reordered.map(item => item.key),
                },
            },
        ];
    };
})();
"""
)

STATE_CALLBACK = """
@app.callback(
    Output("tabs-state-output", "code"),
    Input("tabs-state-demo", "activeKey"),
    Input("tabs-state-demo", "clickedKey"),
    Input("tabs-state-demo", "n_clicks"),
)
def show_tabs_state(active_key, clicked_key, clicks):
    return json.dumps(
        {
            "activeKey": active_key,
            "clickedKey": clicked_key,
            "n_clicks": clicks or 0,
        },
        ensure_ascii=False,
        indent=2,
    )
"""


DEMOS = (
    DemoSpec("tabs-basic", "tabs", "基本", "默认选中第一项", basic),
    DemoSpec("tabs-disabled", "tabs", "禁用", "禁用某一项", disabled),
    DemoSpec("tabs-centered", "tabs", "居中", "标签居中展示", centered),
    DemoSpec("tabs-icon", "tabs", "图标", "对比 Ant Design 图标和直接渲染的 SVG 图标", icon, javascript=TABS_JS),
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
        python_preamble=TAB_EDITS_PREAMBLE,
        python_callback=SIZE_CALLBACK + TAB_EDITS_CALLBACK + '\n\nregister_tab_edits(app, "tabs-size-editable")',
        javascript=TAB_EDITS_JS,
    ),
    DemoSpec(
        "tabs-placement",
        "tabs",
        "位置",
        "设置页签的位置",
        placement,
        python_callback=PLACEMENT_CALLBACK,
    ),
    DemoSpec(
        "tabs-overflow-popup",
        "tabs",
        "自定义折叠菜单搜索",
        "通过 more.popupRender 搜索折叠菜单中的标签页，没有匹配项时显示空状态",
        overflow_popup,
        javascript=TABS_SEARCH_JS,
    ),
    DemoSpec("tabs-card", "tabs", "卡片式页签", "卡片式页签用于容器顶部", card),
    DemoSpec(
        "tabs-editable",
        "tabs",
        "新增和关闭页签",
        "动态新增和关闭页签",
        editable_card,
        python_preamble=TAB_EDITS_PREAMBLE,
        python_callback=TAB_EDITS_CALLBACK + '\n\nregister_tab_edits(app, "tabs-editable-demo")',
        javascript=TAB_EDITS_JS,
    ),
    DemoSpec(
        "tabs-custom-add",
        "tabs",
        "自定义新增页签触发器",
        "隐藏默认新增按钮并使用自定义触发器",
        custom_add_trigger,
        python_preamble=TAB_EDITS_PREAMBLE,
        python_callback=TAB_EDITS_CALLBACK + '\n\nregister_tab_edits(app, "tabs-custom-add-demo", "tabs-custom-add-button")',
        javascript=TAB_EDITS_JS,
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
        javascript=DRAGGABLE_JS,
        python_callback=DRAGGABLE_CALLBACK,
    ),
    DemoSpec(
        "tabs-style-class",
        "tabs",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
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
