from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec

DEMO_VIEWPORT_CLASS = (
    "relative h-[32rem] overflow-y-auto overflow-x-hidden rounded-md border "
    "border-solid border-gray-200 bg-white scroll-smooth dark:border-gray-700 dark:bg-gray-950"
)
SECTION_CLASS = "h-[28rem] p-4 font-semibold"
ANCHOR_DOC_ITEMS = [
    {"key": "1", "href": "#anchor-basic", "title": "基本"},
    {"key": "2", "href": "#anchor-static", "title": "静态位置"},
    {
        "key": "3",
        "href": "#api",
        "title": "API",
        "children": [
            {"key": "4", "href": "#anchor-props", "title": "Anchor Props"},
            {"key": "5", "href": "#anchor-item", "title": "AnchorItem"},
            {"key": "6", "href": "#hash-navigation", "title": "URL 哈希导航"},
        ],
    },
]


def basic():
    return html.Div(
        dac.Row(
            [
                dac.Col(
                    [
                        html.Div(id="anchor-basic-part-1", className=f"{SECTION_CLASS} bg-red-50/40"),
                        html.Div(id="anchor-basic-part-2", className=f"{SECTION_CLASS} bg-green-50/40"),
                        html.Div(id="anchor-basic-part-3", className=f"{SECTION_CLASS} bg-blue-50/40"),
                    ],
                    span=16,
                ),
                dac.Col(
                    dac.Anchor(
                        targetContainer=".anchor-basic-viewport",
                        items=[
                            {"key": "part-1", "href": "#anchor-basic-part-1", "title": "第一部分"},
                            {"key": "part-2", "href": "#anchor-basic-part-2", "title": "第二部分"},
                            {"key": "part-3", "href": "#anchor-basic-part-3", "title": "第三部分"},
                        ],
                    ),
                    span=8,
                ),
            ]
        ),
        className=f"anchor-basic-viewport {DEMO_VIEWPORT_CLASS}",
    )


def horizontal():
    return html.Div(
        [
            html.Div(
                dac.Anchor(
                    direction="horizontal",
                    targetContainer=".anchor-horizontal-viewport",
                    items=[
                        {"key": "part-1", "href": "#anchor-horizontal-part-1", "title": "第一部分"},
                        {"key": "part-2", "href": "#anchor-horizontal-part-2", "title": "第二部分"},
                        {"key": "part-3", "href": "#anchor-horizontal-part-3", "title": "第三部分"},
                    ],
                ),
                className="p-5",
            ),
            html.Div(
                [
                    html.Div(id="anchor-horizontal-part-1", className=f"{SECTION_CLASS} w-full bg-green-50/40 text-center"),
                    html.Div(id="anchor-horizontal-part-2", className=f"{SECTION_CLASS} w-full bg-blue-50/40 text-center"),
                    html.Div(id="anchor-horizontal-part-3", className=f"{SECTION_CLASS} w-full bg-yellow-50 text-center"),
                ]
            ),
        ],
        className=(
            f"anchor-horizontal-viewport {DEMO_VIEWPORT_CLASS} ![scrollbar-width:none] "
            "[&::-webkit-scrollbar]:!hidden "
            "[&_.ant-anchor-wrapper-horizontal_.ant-anchor]:![scrollbar-width:none] "
            "[&_.ant-anchor-wrapper-horizontal_.ant-anchor::-webkit-scrollbar]:!hidden"
        ),
    )


def static():
    return html.Div(
        dac.Anchor(
            affix=False,
            targetContainer="#usage-content-scroll",
            items=ANCHOR_DOC_ITEMS,
        ),
        className="min-h-44 rounded-md border border-solid border-gray-200 p-5 dark:border-gray-700",
    )


def click_event():
    return dac.Flex(
        [
            dac.Anchor(
                id="anchor-click-demo",
                affix=False,
                targetContainer="#usage-content-scroll",
                items=ANCHOR_DOC_ITEMS,
            ),
            dac.Text("尚未点击", id="anchor-click-output", type="secondary"),
        ],
        vertical=True,
        gap=12,
        className="min-h-52 rounded-md border border-solid border-gray-200 p-5 dark:border-gray-700",
    )


def custom_highlight():
    return html.Div(
        dac.Anchor(
            affix=False,
            targetContainer="#usage-content-scroll",
            getCurrentAnchor={"function": "anchor.fixedHighlight", "options": {"href": "#anchor-static"}},
            items=ANCHOR_DOC_ITEMS,
        ),
        className="min-h-44 rounded-md border border-solid border-gray-200 p-5 dark:border-gray-700",
    )


def target_offset():
    return html.Div(
        [
            dac.Row(
                [
                    dac.Col(
                        [
                            html.Div(
                                "第一部分",
                                id="anchor-offset-part-1",
                                className=f"{SECTION_CLASS} mt-[9.6rem] bg-red-50/40",
                            ),
                            html.Div(
                                "第二部分",
                                id="anchor-offset-part-2",
                                className=f"{SECTION_CLASS} bg-green-50/40",
                            ),
                            html.Div(
                                "第三部分",
                                id="anchor-offset-part-3",
                                className=f"{SECTION_CLASS} bg-blue-50/40",
                            ),
                        ],
                        span=18,
                    ),
                    dac.Col(
                        dac.Anchor(
                            targetContainer=".anchor-offset-viewport",
                            targetOffset=154,
                            items=[
                                {"key": "part-1", "href": "#anchor-offset-part-1", "title": "第一部分"},
                                {"key": "part-2", "href": "#anchor-offset-part-2", "title": "第二部分"},
                                {"key": "part-3", "href": "#anchor-offset-part-3", "title": "第三部分"},
                            ],
                        ),
                        span=6,
                    ),
                ]
            ),
            html.Div(
                "固定顶部区域",
                className="absolute start-0 top-0 z-10 h-[9.6rem] w-3/4 bg-black/85 p-4 text-white",
            ),
        ],
        className=f"anchor-offset-viewport {DEMO_VIEWPORT_CLASS}",
    )


def hash_navigation():
    return html.Div(
        dac.Row(
            [
                dac.Col(
                    [
                        html.Div(
                            "第一部分",
                            id="anchor-hash-part-1",
                            className=f"{SECTION_CLASS} bg-red-50/40",
                        ),
                        html.Div(
                            "第二部分",
                            id="anchor-hash-part-2",
                            className=f"{SECTION_CLASS} bg-green-50/40",
                        ),
                        html.Div(
                            "第三部分",
                            id="anchor-hash-part-3",
                            className=f"{SECTION_CLASS} bg-blue-50/40",
                        ),
                    ],
                    span=16,
                ),
                dac.Col(
                    dac.Anchor(
                        targetContainer=".anchor-hash-viewport",
                        targetOffset=16,
                        items=[
                            {"key": "part-1", "href": "#anchor-hash-part-1", "title": "第一部分"},
                            {"key": "part-2", "href": "#anchor-hash-part-2", "title": "第二部分"},
                            {"key": "part-3", "href": "#anchor-hash-part-3", "title": "第三部分"},
                        ],
                    ),
                    span=8,
                ),
            ]
        ),
        className=f"anchor-hash-viewport {DEMO_VIEWPORT_CLASS}",
    )


def change_event():
    return dac.Flex(
        [
            dac.Anchor(
                id="anchor-change-demo",
                affix=False,
                targetContainer="#usage-content-scroll",
                items=ANCHOR_DOC_ITEMS,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            id="anchor-change-output",
                            className="m-0 whitespace-pre-wrap text-sm",
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap=12,
        className="min-h-52 rounded-md border border-solid border-gray-200 p-5 dark:border-gray-700",
    )


def replace_history():
    return html.Div(
        dac.Row(
            [
                dac.Col(
                    [
                        html.Div(id="anchor-replace-part-1", className=f"{SECTION_CLASS} bg-red-50/40"),
                        html.Div(id="anchor-replace-part-2", className=f"{SECTION_CLASS} bg-green-50/40"),
                        html.Div(id="anchor-replace-part-3", className=f"{SECTION_CLASS} bg-blue-50/40"),
                    ],
                    span=16,
                ),
                dac.Col(
                    dac.Anchor(
                        replace=True,
                        targetContainer=".anchor-replace-viewport",
                        items=[
                            {"key": "part-1", "href": "#anchor-replace-part-1", "title": "第一部分"},
                            {"key": "part-2", "href": "#anchor-replace-part-2", "title": "第二部分"},
                            {"key": "part-3", "href": "#anchor-replace-part-3", "title": "第三部分"},
                        ],
                    ),
                    span=8,
                ),
            ]
        ),
        className=f"anchor-replace-viewport {DEMO_VIEWPORT_CLASS}",
    )


def semantic_style():
    return html.Div(
        dac.Row(
            [
                dac.Col(
                    [
                        html.Div(id="anchor-style-part-1", className=f"{SECTION_CLASS} bg-red-50/80"),
                        html.Div(id="anchor-style-part-2", className=f"{SECTION_CLASS} bg-green-50/80"),
                        html.Div(id="anchor-style-part-3", className=f"{SECTION_CLASS} bg-blue-50/80"),
                    ],
                    span=16,
                ),
                dac.Col(
                    dac.Anchor(
                        replace=True,
                        targetContainer=".anchor-style-viewport",
                        classNames={
                            "root": "demo-anchor-root",
                            "item": "demo-anchor-item",
                            "itemTitle": "demo-anchor-title",
                            "indicator": "demo-anchor-indicator",
                        },
                        styles={"function": "anchor.semanticStyles"},
                        items=[
                            {"key": "part-1", "href": "#anchor-style-part-1", "title": "第一部分"},
                            {"key": "part-2", "href": "#anchor-style-part-2", "title": "第二部分"},
                            {"key": "part-3", "href": "#anchor-style-part-3", "title": "第三部分"},
                        ],
                    ),
                    span=8,
                ),
            ]
        ),
        className=f"anchor-style-viewport {DEMO_VIEWPORT_CLASS}",
    )


ANCHOR_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.anchor = dacfuncs.anchor || {};
dacfuncs.anchor.fixedHighlight = function (_activeLink, options) {
    return options.href;
};
dacfuncs.anchor.semanticStyles = function (info) {
    return {
        root: {
            backgroundColor: info.props.direction === "vertical" ? "rgba(255, 251, 230, 0.5)" : "transparent",
            minHeight: "100%"
        }
    };
};"""


CLICK_CALLBACK = """
@app.callback(
    Output("anchor-click-output", "children"),
    Input("anchor-click-demo", "clickedLink"),
    Input("anchor-click-demo", "n_clicks"),
)
def show_clicked_anchor(clicked_link, count):
    if not clicked_link:
        return "尚未点击"
    return f"clickedLink={clicked_link}, n_clicks={count}"
"""


CHANGE_CALLBACK = """
@app.callback(
    Output("anchor-change-output", "code"),
    Input("anchor-change-demo", "activeLink"),
)
def show_active_anchor(active_link):
    return f"activeLink={active_link or '-'}"
"""


DEMOS = (
    DemoSpec("anchor-basic", "anchor", "基本", "最简单的锚点导航用法", basic, wide=True),
    DemoSpec("anchor-horizontal", "anchor", "横向 Anchor", "使用 direction 设置横向导航", horizontal, wide=True),
    DemoSpec("anchor-static", "anchor", "静态位置", "关闭 affix，并显示静态位置指示器", static),
    DemoSpec(
        "anchor-on-click",
        "anchor",
        "监听锚点点击",
        "通过 clickedLink 和 n_clicks 在 Dash 回调中读取点击链接和累计点击次数",
        click_event,
        python_callback=CLICK_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "anchor-custom-highlight",
        "anchor",
        "自定义锚点高亮",
        "使用命名 JavaScript 函数引用决定高亮链接",
        custom_highlight,
        javascript=ANCHOR_JS,
    ),
    DemoSpec(
        "anchor-target-offset",
        "anchor",
        "设置锚点滚动偏移量",
        "targetOffset 与固定顶部区域高度保持一致",
        target_offset,
        wide=True,
    ),
    DemoSpec(
        "anchor-hash-navigation",
        "anchor",
        "URL 哈希导航",
        "点击锚点后刷新页面，Anchor 会恢复目标位置，并在异步内容加载期间保持对齐",
        hash_navigation,
        wide=True,
    ),
    DemoSpec(
        "anchor-on-change",
        "anchor",
        "监听锚点链接改变",
        "通过 activeLink 在 Dash 回调中读取当前高亮链接",
        change_event,
        python_callback=CHANGE_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "anchor-replace",
        "anchor",
        "替换历史中的 href",
        "使用 replace 更新当前历史记录，而不是新增记录",
        replace_history,
        wide=True,
    ),
    DemoSpec(
        "anchor-style-class",
        "anchor",
        "自定义语义结构的样式和类",
        "classNames 支持对象，styles 支持对象或命名函数引用",
        semantic_style,
        javascript=ANCHOR_JS,
        wide=True,
    ),
)
