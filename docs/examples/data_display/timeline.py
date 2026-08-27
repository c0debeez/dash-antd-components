from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

EVENTS = [
    {"content": "创建服务站点 2015-09-01"},
    {"content": "解决初始网络问题 2015-09-01"},
    {"content": "技术测试 2015-09-01"},
    {"content": "网络问题正在解决 2015-09-01"},
]


def basic():
    return dac.Timeline(items=EVENTS)


def variant():
    return dac.Flex(
        [
            dac.Timeline(items=EVENTS, variant="outlined"),
            dac.Timeline(items=EVENTS, variant="filled"),
        ],
        gap="large",
        wrap=True,
    )


def pending_reverse():
    return dac.Flex(
        [
            dac.Timeline(
                id="timeline-reverse",
                reverse=False,
                items=[
                    *EVENTS[:3],
                    {"loading": True, "content": "记录中..."},
                ],
            ),
            dac.Button("切换排序", id="timeline-reverse-button", type="primary"),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def alternate():
    return dac.Timeline(
        mode="alternate",
        items=[
            EVENTS[0],
            {**EVENTS[1], "color": "green"},
            {
                "icon": dac.Icon(icon="clock-circle-outlined", style={"fontSize": 16}),
                "content": "较长的说明内容可以在时间轴两侧交替展示。",
            },
            {**EVENTS[3], "color": "red"},
            EVENTS[0],
            {
                "icon": dac.Icon(icon="clock-circle-outlined", style={"fontSize": 16}),
                "content": EVENTS[2]["content"],
            },
        ],
    )


def horizontal():
    items = [
        {"content": "初始化"},
        {"content": "开始"},
        {"content": "等待"},
        {"content": "完成"},
    ]
    return dac.Flex(
        [
            dac.Timeline(items=items, orientation="horizontal", mode="start"),
            dac.Divider(),
            dac.Timeline(items=items, orientation="horizontal", mode="end"),
            dac.Divider(),
            dac.Timeline(items=items, orientation="horizontal", mode="alternate"),
        ],
        vertical=True,
        style={"width": "100%"},
    )


def custom_icon():
    return dac.Timeline(
        items=[
            EVENTS[0],
            EVENTS[1],
            {
                "icon": dac.Icon(
                    icon="clock-circle-outlined",
                    style={
                        "fontSize": 20,
                        "background": "var(--ant-color-bg-container)",
                    },
                ),
                "color": "red",
                "content": EVENTS[2]["content"],
            },
            EVENTS[3],
        ]
    )


def mode_end():
    return dac.Timeline(
        mode="end",
        items=[
            EVENTS[0],
            EVENTS[1],
            {
                "icon": dac.Icon(icon="clock-circle-outlined"),
                "color": "red",
                "content": EVENTS[2]["content"],
            },
            EVENTS[3],
        ],
    )


def title():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="timeline-title-mode",
                value="start",
                options=[
                    {"label": "开始侧", "value": "start"},
                    {"label": "结束侧", "value": "end"},
                    {"label": "交替", "value": "alternate"},
                ],
                optionType="button",
                buttonStyle="solid",
                style={"width": "fit-content"},
            ),
            dac.Timeline(
                id="timeline-title",
                mode="start",
                items=[
                    {"title": "2015-09-01", "content": "创建服务"},
                    {
                        "title": "2015-09-01 09:12:11",
                        "content": "解决初始网络问题",
                    },
                    {"content": "技术测试"},
                    {
                        "title": "2015-09-01 09:12:11",
                        "content": "网络问题正在解决",
                    },
                ],
            ),
        ],
        vertical=True,
        gap="large",
    )


def title_span():
    items = [
        {"title": "05:10", "content": "创建服务"},
        {"title": "09:03", "content": "解决初始网络问题"},
        {"content": "技术测试"},
        {"title": "11:28", "content": "网络问题正在解决"},
    ]
    return dac.Flex(
        [
            html.Strong("titleSpan = 100px"),
            dac.Timeline(items=items, titleSpan="100px"),
            html.Strong("titleSpan = 25%"),
            dac.Timeline(items=items, titleSpan="25%"),
            html.Strong("titleSpan = 18, mode = end"),
            dac.Timeline(items=items, titleSpan=18, mode="end"),
        ],
        vertical=True,
        gap="small",
    )


def semantic_items():
    return dac.Timeline(
        items=[
            EVENTS[0],
            {
                **EVENTS[1],
                "styles": {
                    "root": {"height": 100},
                    "rail": {"borderStyle": "dashed"},
                },
            },
            {
                "content": "...需要较长时间...",
                "styles": {
                    "root": {"height": 100},
                    "rail": {"borderStyle": "dashed"},
                    "content": {"opacity": 0.45},
                },
            },
            EVENTS[2],
            EVENTS[3],
        ]
    )


def semantic_style():
    items = [
        {"title": "2015-09-01", "content": "创建服务站点"},
        {
            "title": "2015-09-01 09:12:11",
            "content": "解决初始网络问题",
        },
        {"content": "技术测试"},
    ]
    return dac.Flex(
        [
            dac.Timeline(
                items=items,
                orientation="horizontal",
                classNames={"root": "timeline-semantic-root"},
                styles={"itemIcon": {"borderColor": "var(--ant-color-primary)"}},
            ),
            dac.Timeline(
                items=items,
                orientation="vertical",
                classNames={"root": "timeline-semantic-root"},
                styles={"function": "timeline.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="large",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Select(
                        id="timeline-state-mode",
                        value="start",
                        options=[
                            {"label": "start", "value": "start"},
                            {"label": "alternate", "value": "alternate"},
                            {"label": "end", "value": "end"},
                        ],
                        style={"width": 140},
                    ),
                    dac.Switch(
                        id="timeline-state-reverse",
                        checked=False,
                        checkedChildren="倒序",
                        unCheckedChildren="正序",
                    ),
                ],
                gap="small",
                align="center",
            ),
            dac.Timeline(id="timeline-state", items=EVENTS, mode="start", reverse=False),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "mode='start'\nreverse=False",
                            id="timeline-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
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
    )


TIMELINE_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.timeline = dacfuncs.timeline || {};

dacfuncs.timeline.semanticStyles = function (info) {
    if (!info || !info.props || info.props.orientation !== "vertical") return {};
    return {
        root: {
            padding: "10px 6px",
            border: "1px solid var(--ant-color-primary-border)",
            borderRadius: "var(--ant-border-radius)"
        },
        itemIcon: {
            borderColor: "var(--ant-color-primary)"
        }
    };
};
"""

REVERSE_CALLBACK = """
@app.callback(
    Output("timeline-reverse", "reverse"),
    Input("timeline-reverse-button", "n_clicks"),
)
def toggle_timeline_reverse(n_clicks):
    return bool((n_clicks or 0) % 2)
"""

TITLE_CALLBACK = """
@app.callback(
    Output("timeline-title", "mode"),
    Input("timeline-title-mode", "value"),
)
def update_timeline_title_mode(mode):
    return mode
"""

STATE_CALLBACK = """
@app.callback(
    Output("timeline-state", "mode"),
    Output("timeline-state", "reverse"),
    Output("timeline-state-output", "code"),
    Input("timeline-state-mode", "value"),
    Input("timeline-state-reverse", "checked"),
)
def update_timeline_state(mode, reverse):
    return mode, reverse, f"mode={mode!r}\\nreverse={reverse!r}"
"""

DEMOS = (
    DemoSpec("timeline-basic", "timeline", "基本用法", "基本的时间轴", basic),
    DemoSpec("timeline-variant", "timeline", "变体样式", "展示描边和填充两种时间轴样式", variant),
    DemoSpec(
        "timeline-pending-reverse",
        "timeline",
        "等待及排序",
        "使用 loading 节点并切换时间轴顺序",
        pending_reverse,
        python_callback=REVERSE_CALLBACK,
    ),
    DemoSpec("timeline-alternate", "timeline", "交替展现", "内容在时间轴两侧轮流出现", alternate),
    DemoSpec(
        "timeline-horizontal",
        "timeline",
        "水平布局",
        "比较水平时间轴的三种排列方式",
        horizontal,
        wide=True,
    ),
    DemoSpec("timeline-custom-icon", "timeline", "自定义时间轴点", "使用图标自定义时间轴节点", custom_icon),
    DemoSpec("timeline-mode-end", "timeline", "另一侧时间轴点", "将时间轴点放置在内容另一侧", mode_end),
    DemoSpec(
        "timeline-title",
        "timeline",
        "标题",
        "单独展示时间标题并切换排列方式",
        title,
        python_callback=TITLE_CALLBACK,
    ),
    DemoSpec("timeline-title-span", "timeline", "标题占比", "通过 titleSpan 调整标题区域宽度", title_span),
    DemoSpec(
        "timeline-semantic-items",
        "timeline",
        "语义化自定义",
        "为单个时间轴节点设置语义样式",
        semantic_items,
    ),
    DemoSpec(
        "timeline-style-class",
        "timeline",
        "自定义语义结构的样式和类",
        "通过对象和命名函数定制语义结构并适配主题",
        semantic_style,
        javascript=TIMELINE_JS,
        wide=True,
    ),
    DemoSpec(
        "timeline-dash-state",
        "timeline",
        "Dash 状态回调",
        "通过 Dash 回调同步排列方式、排序状态和状态输出",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(Output("timeline-reverse", "reverse"), Input("timeline-reverse-button", "n_clicks"))
    def toggle_timeline_reverse(n_clicks):
        return bool((n_clicks or 0) % 2)

    @app.callback(Output("timeline-title", "mode"), Input("timeline-title-mode", "value"))
    def update_timeline_title_mode(mode):
        return mode

    @app.callback(
        Output("timeline-state", "mode"),
        Output("timeline-state", "reverse"),
        Output("timeline-state-output", "code"),
        Input("timeline-state-mode", "value"),
        Input("timeline-state-reverse", "checked"),
    )
    def update_timeline_state(mode, reverse):
        return mode, reverse, f"mode={mode!r}\nreverse={reverse!r}"
