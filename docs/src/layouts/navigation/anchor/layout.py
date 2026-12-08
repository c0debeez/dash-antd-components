from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ....config import ASSETS_PATH
from ...spec import DemoSpec

ANCHOR_INTERACTIONS_JS = (ASSETS_PATH / "js" / "navigation-parity-anchor.js").read_text(encoding="utf-8")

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
            targetContainer="#content-scroll",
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
                targetContainer="#content-scroll",
                items=ANCHOR_DOC_ITEMS,
            ),
            dac.Text("尚未点击", id="anchor-click-output", type="secondary"),
        ],
        vertical=True,
        gap=12,
        id="anchor-click-scope",
        className="min-h-52 rounded-md border border-solid border-gray-200 p-5 dark:border-gray-700",
    )


def custom_highlight():
    return html.Div(
        dac.Anchor(
            affix=False,
            targetContainer="#content-scroll",
            getCurrentAnchor={"function": "anchor.fixedHighlight", "options": {"href": "#anchor-static"}},
            items=ANCHOR_DOC_ITEMS,
        ),
        className="min-h-44 rounded-md border border-solid border-gray-200 p-5 dark:border-gray-700",
    )


def target_offset():
    return html.Div(
        [
            html.Div(
                "固定顶部区域",
                id="anchor-offset-header",
                className="w-3/4 bg-black/85 p-4 text-white",
                style={"position": "sticky", "top": 0, "zIndex": 10, "minHeight": "clamp(4rem, 20vh, 10rem)"},
            ),
            dac.Row(
                [
                    dac.Col(
                        [
                            html.Div(
                                "第一部分",
                                id="anchor-offset-part-1",
                                className=f"{SECTION_CLASS} bg-red-50/40",
                                style={"height": "28rem"},
                            ),
                            html.Div(
                                "第二部分",
                                id="anchor-offset-part-2",
                                className=f"{SECTION_CLASS} bg-green-50/40",
                                style={"height": "28rem"},
                            ),
                            html.Div(
                                "第三部分",
                                id="anchor-offset-part-3",
                                className=f"{SECTION_CLASS} bg-blue-50/40",
                                style={"height": "28rem"},
                            ),
                        ],
                        span=18,
                    ),
                    dac.Col(
                        dac.Anchor(
                            id="anchor-offset-demo",
                            targetContainer=".anchor-offset-viewport",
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
        ],
        className=f"anchor-offset-viewport {DEMO_VIEWPORT_CLASS}",
        style={"position": "relative", "height": "32rem", "overflowY": "auto"},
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
                targetContainer="#content-scroll",
                items=ANCHOR_DOC_ITEMS,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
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
                        styles={"root": {"backgroundColor": "transparent", "minHeight": "100%"}},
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
"""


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
        "阻止点击更新 URL 哈希，并通过 clickedLink 和 n_clicks 读取事件",
        click_event,
        python_callback=CLICK_CALLBACK,
        javascript=ANCHOR_INTERACTIONS_JS,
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
        "测量滚动容器内固定顶部区域的高度，并在尺寸改变时更新 targetOffset",
        target_offset,
        javascript=ANCHOR_INTERACTIONS_JS,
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
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
        wide=True,
    ),
)
