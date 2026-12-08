from __future__ import annotations

from dash import dcc, html

import dash_antd_components as dac

from ...spec import DemoSpec

TEXT = "狗是一种家养动物。它以忠诚和可靠著称，在世界各地的许多家庭中都能作为受欢迎的成员出现。"


def collapse_items() -> list[dac.Collapse.Items]:
    return [
        {
            "key": str(index),
            "label": f"这是面板标题 {index}",
            "children": dac.Paragraph(TEXT),
        }
        for index in range(1, 4)
    ]


def basic():
    return dac.Collapse(items=collapse_items(), activeKey=["1"])


def sizes():
    return dac.Flex(
        [
            dac.Divider("中等尺寸", titlePlacement="start"),
            dac.Collapse(
                items=[{"key": "1", "label": "这是中等尺寸面板标题", "children": dac.Paragraph(TEXT)}],
            ),
            dac.Divider("小尺寸", titlePlacement="start"),
            dac.Collapse(
                size="small",
                items=[{"key": "1", "label": "这是小尺寸面板标题", "children": dac.Paragraph(TEXT)}],
            ),
            dac.Divider("大尺寸", titlePlacement="start"),
            dac.Collapse(
                size="large",
                items=[{"key": "1", "label": "这是大尺寸面板标题", "children": dac.Paragraph(TEXT)}],
            ),
        ],
        vertical=True,
    )


def accordion():
    return dac.Collapse(items=collapse_items(), accordion=True)


def nested():
    nested_items: list[dac.Collapse.Items] = [{"key": "1", "label": "这是嵌套面板", "children": dac.Paragraph(TEXT)}]
    items = collapse_items()
    items[0]["children"] = dac.Collapse(items=nested_items, activeKey="1")
    return dac.Collapse(items=items)


def borderless():
    items = collapse_items()
    for item in items:
        item["children"] = dac.Paragraph(TEXT, style={"paddingInlineStart": 24})
    return dac.Collapse(items=items, bordered=False, activeKey=["1"])


def custom():
    items = collapse_items()
    for item in items:
        item["style"] = {
            "marginBottom": 24,
            "background": "var(--ant-color-fill-alter)",
            "borderRadius": "var(--ant-border-radius-lg)",
            "border": "none",
        }
    return dac.Collapse(
        items=items,
        bordered=False,
        activeKey=["1"],
        expandIcon={"function": "collapse.caretIcon"},
        style={"background": "var(--ant-color-bg-container)"},
    )


def panel_icons():
    chart = dcc.Markdown(
        '<svg viewBox="0 0 24 24" width="1em" height="1em" fill="none" '
        'stroke="currentColor" stroke-width="2" aria-hidden="true">'
        '<path d="M3 3v18h18M7 14l4-4 3 3 5-6"></path></svg>',
        dangerously_allow_html=True,
        style={"display": "contents"},
    )
    return dac.Collapse(
        defaultActiveKey=["ant"],
        items=[
            {
                "key": "ant",
                "label": dac.Flex([dac.Icon(icon="smile-outlined"), "Ant Design 图标"], align="center", gap="small"),
                "children": "标题中的图标与正文垂直居中。",
            },
            {
                "key": "svg",
                "label": dac.Flex([chart, "第三方 SVG 图标"], align="center", gap="small"),
                "children": "标题中的图标与正文垂直居中。",
            },
        ],
    )


def no_arrow():
    return dac.Collapse(
        activeKey=["1"],
        items=[
            {"key": "1", "label": "这是带箭头图标的面板标题", "children": dac.Paragraph(TEXT)},
            {
                "key": "2",
                "label": "这是不带箭头图标的面板标题",
                "children": dac.Paragraph(TEXT),
                "showArrow": False,
            },
        ],
    )


def extra():
    items = collapse_items()
    for item in items:
        item["extra"] = dac.Icon(icon="setting-outlined")
    return dac.Flex(
        [
            dac.Collapse(
                id="collapse-extra",
                items=items,
                activeKey=["1"],
                expandIconPlacement="start",
            ),
            dac.Flex(
                [
                    html.Span("展开图标位置："),
                    dac.Select(
                        id="collapse-extra-placement",
                        value="start",
                        options=[
                            {"label": "start", "value": "start"},
                            {"label": "end", "value": "end"},
                        ],
                        style={"width": 120},
                    ),
                ],
                align="center",
                gap="small",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def ghost():
    return dac.Collapse(items=collapse_items(), activeKey=["1"], ghost=True)


def collapsible():
    return dac.Flex(
        [
            dac.Collapse(
                collapsible="header",
                activeKey=["1"],
                items=[
                    {
                        "key": "1",
                        "label": "点击文字或图标均可折叠此面板",
                        "children": dac.Paragraph(TEXT),
                    }
                ],
            ),
            dac.Collapse(
                collapsible="icon",
                activeKey=["1"],
                items=[
                    {
                        "key": "1",
                        "label": "只有点击图标才能折叠此面板",
                        "children": dac.Paragraph(TEXT),
                    }
                ],
            ),
            dac.Collapse(
                collapsible="disabled",
                items=[
                    {
                        "key": "1",
                        "label": "此面板不可折叠",
                        "children": dac.Paragraph(TEXT),
                    }
                ],
            ),
        ],
        vertical=True,
        gap="medium",
    )


def semantic_style():
    object_styles = {
        "root": {
            "backgroundColor": "var(--ant-color-fill-quaternary)",
            "border": "1px solid var(--ant-color-border)",
            "borderRadius": 8,
        },
        "header": {
            "backgroundColor": "var(--ant-color-fill-tertiary)",
            "padding": "12px 16px",
            "color": "var(--ant-color-text)",
        },
    }
    return dac.Flex(
        [
            dac.Collapse(items=collapse_items(), activeKey=["1"], styles=object_styles),
            dac.Collapse(
                items=collapse_items(),
                activeKey=["2"],
                size="large",
                classNames={"root": "collapse-semantic-root"},
                styles={
                    "root": {
                        "backgroundColor": "var(--ant-color-bg-container)",
                        "border": "1px solid var(--ant-color-primary-border)",
                        "borderRadius": "var(--ant-border-radius-lg)",
                    },
                    "header": {
                        "backgroundColor": "var(--ant-color-primary-bg)",
                        "padding": "12px 16px",
                        "color": "var(--ant-color-text)",
                    },
                },
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Collapse(
                id="collapse-state",
                items=collapse_items(),
                activeKey=["1"],
                persistence=True,
                persisted_props=["activeKey"],
                persistence_type="local",
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "activeKey=['1']",
                            id="collapse-state-output",
                            className="m-0 rounded bg-(--ant-color-fill-quaternary) p-3",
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


COLLAPSE_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.collapse = dacfuncs.collapse || {};

dacfuncs.collapse.caretIcon = function (panelProps) {
    var dac = window.dash_antd_components;
    return React.createElement(dac.Icon, {
        icon: "caret-right",
        rotate: panelProps && panelProps.isActive ? 90 : 0
    });
};


"""

EXTRA_CALLBACK = """
@app.callback(
    Output("collapse-extra", "expandIconPlacement"),
    Input("collapse-extra-placement", "value"),
)
def update_collapse_icon_placement(value):
    return value
"""

STATE_CALLBACK = """
@app.callback(
    Output("collapse-state-output", "code"),
    Input("collapse-state", "activeKey"),
)
def show_collapse_state(active_key):
    return f"activeKey={active_key!r}"
"""

DEMOS = (
    DemoSpec("collapse-basic", "collapse", "折叠面板", "基础折叠面板，可以同时展开多个面板", basic),
    DemoSpec("collapse-size", "collapse", "面板尺寸", "折叠面板提供大、中、小三种尺寸", sizes),
    DemoSpec("collapse-accordion", "collapse", "手风琴", "手风琴模式下每次只能展开一个面板", accordion),
    DemoSpec("collapse-mix", "collapse", "面板嵌套", "折叠面板可以嵌套使用", nested),
    DemoSpec("collapse-borderless", "collapse", "简洁风格", "无边框的简洁样式", borderless),
    DemoSpec(
        "collapse-custom",
        "collapse",
        "自定义面板",
        "自定义背景、间距和展开图标",
        custom,
        javascript=COLLAPSE_JS,
    ),
    DemoSpec(
        "collapse-panel-icons",
        "collapse",
        "面板标题图标",
        "比较标题中 Ant Design 图标和原生 SVG 图标的对齐。",
        panel_icons,
    ),
    DemoSpec("collapse-no-arrow", "collapse", "隐藏箭头", "通过 showArrow 隐藏指定面板的箭头", no_arrow),
    DemoSpec(
        "collapse-extra",
        "collapse",
        "额外节点",
        "在面板标题末尾渲染额外节点并切换图标位置",
        extra,
        python_callback=EXTRA_CALLBACK,
    ),
    DemoSpec("collapse-ghost", "collapse", "幽灵折叠面板", "透明且无边框的折叠面板", ghost),
    DemoSpec(
        "collapse-collapsible",
        "collapse",
        "可折叠触发区域",
        "限制为标题、图标触发，或完全禁用折叠",
        collapsible,
    ),
    DemoSpec(
        "collapse-style-class",
        "collapse",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec(
        "collapse-dash-state",
        "collapse",
        "Dash 状态回调",
        "通过 activeKey 监听当前展开面板",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
