from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac
from dash_antd_components.Icon import IconName

from ..spec import DemoSpec

PERIOD_OPTIONS = ["每日", "每周", "每月", "每季度", "每年"]


def basic():
    return dac.Segmented(options=PERIOD_OPTIONS, style={"width": "fit-content"})


def vertical():
    return dac.Segmented(
        orientation="vertical",
        style={"width": "fit-content"},
        options=[
            {"value": "列表", "icon": dac.Icon(icon="bars-outlined")},
            {"value": "看板", "icon": dac.Icon(icon="appstore-outlined")},
        ],
    )


def block():
    return dac.Segmented(
        options=[123, 456, "较长的选项文本-较长的选项文本"],
        block=True,
    )


def shape():
    return dac.Flex(
        [
            dac.Segmented(
                id="segmented-shape-size",
                options=["small", "medium", "large"],
                value="medium",
                style={"width": "fit-content"},
            ),
            dac.Segmented(
                id="segmented-round",
                size="medium",
                shape="round",
                style={"width": "fit-content"},
                options=[
                    {"value": "light", "icon": dac.Icon(icon="sun-outlined")},
                    {"value": "dark", "icon": dac.Icon(icon="moon-outlined")},
                ],
            ),
        ],
        vertical=True,
        gap="small",
        align="flex-start",
    )


def disabled():
    return dac.Flex(
        [
            dac.Segmented(
                options=["地图", "公交", "卫星"],
                disabled=True,
                style={"width": "fit-content"},
            ),
            dac.Segmented(
                options=[
                    "每日",
                    {"label": "每周", "value": "每周", "disabled": True},
                    "每月",
                    {"label": "每季度", "value": "每季度", "disabled": True},
                    "每年",
                ],
                style={"width": "fit-content"},
            ),
        ],
        vertical=True,
        gap="small",
        align="flex-start",
    )


def controlled():
    return dac.Flex(
        [
            dac.Segmented(
                id="segmented-controlled",
                options=["地图", "公交", "卫星"],
                value="地图",
                style={"width": "fit-content"},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value='地图'",
                            id="segmented-controlled-output",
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
        gap="small",
        align="flex-start",
    )


def custom():
    def user_option(seed, name, color=None, icon: IconName | None = None):
        avatar = dac.Avatar(
            name if color else None,
            src=None if color else f"https://api.dicebear.com/10.x/lorelei/svg?seed={seed}",
            icon=dac.Icon(icon=icon) if icon else None,
            style={"backgroundColor": color} if color else None,
            alt=name,
        )
        return {
            "label": html.Div([avatar, html.Div(name)], style={"padding": 4}),
            "value": name.lower().replace(" ", ""),
            "tooltip": {"title": f"你好，{name}", "color": "var(--ant-color-primary)"},
        }

    return dac.Flex(
        [
            dac.Segmented(
                options=[
                    user_option("8", "用户 1"),
                    user_option("9", "用户 2", "#f56a00"),
                    user_option("10", "用户 3", "#87d068", "user-outlined"),
                ],
                style={"width": "fit-content"},
            ),
            dac.Segmented(
                options=[
                    {
                        "label": html.Div(
                            [html.Div(season), html.Div(months, className="text-xs opacity-65")],
                            style={"padding": 4},
                        ),
                        "value": season,
                    }
                    for season, months in [
                        ("春季", "一月至三月"),
                        ("夏季", "四月至六月"),
                        ("秋季", "七月至九月"),
                        ("冬季", "十月至十二月"),
                    ]
                ],
                style={"width": "fit-content"},
            ),
        ],
        vertical=True,
        gap="small",
        align="flex-start",
    )


def dynamic():
    return dac.Flex(
        [
            dac.Segmented(
                id="segmented-dynamic",
                options=["每日", "每周", "每月"],
                style={"width": "fit-content"},
            ),
            dac.Button(
                "加载更多选项",
                id="segmented-load-more",
                type="primary",
            ),
        ],
        vertical=True,
        gap="small",
        align="flex-start",
    )


def sizes():
    return dac.Flex(
        [
            dac.Segmented(
                size=size,
                options=PERIOD_OPTIONS,
                style={"width": "fit-content"},
            )
            for size in ("large", "medium", "small")
        ],
        vertical=True,
        gap="small",
        align="flex-start",
    )


def with_icon():
    return dac.Segmented(
        style={"width": "fit-content"},
        options=[
            {"label": "列表", "value": "列表", "icon": dac.Icon(icon="bars-outlined")},
            {"label": "看板", "value": "看板", "icon": dac.Icon(icon="appstore-outlined")},
        ],
    )


def icon_only():
    return dac.Segmented(
        style={"width": "fit-content"},
        options=[
            {
                "value": "列表",
                "icon": dac.Icon(icon="bars-outlined"),
                "tooltip": "列表",
            },
            {
                "value": "看板",
                "icon": dac.Icon(icon="appstore-outlined"),
                "tooltip": "看板",
            },
        ],
    )


def with_name():
    return html.Div(
        [
            dac.Segmented(
                options=PERIOD_OPTIONS,
                style={"width": "fit-content"},
            ),
            html.Div(
                "共享集成后可通过 name 为内部 radio 指定原生表单名称。",
                className="mt-2 text-sm text-[var(--ant-color-text-secondary)]",
            ),
        ]
    )


def semantic_style():
    options = [
        {"label": "加速", "value": "boost", "icon": dac.Icon(icon="rocket-outlined")},
        {"label": "流式", "value": "stream", "icon": dac.Icon(icon="thunderbolt-outlined")},
        {"label": "云端", "value": "cloud", "icon": dac.Icon(icon="cloud-outlined")},
    ]
    return dac.Flex(
        [
            dac.Segmented(
                options=options,
                classNames={"root": "segmented-semantic-root"},
                styles={
                    "root": {
                        "padding": 4,
                        "width": 260,
                        "border": "1px solid var(--ant-color-border)",
                    }
                },
            ),
            dac.Segmented(
                options=options,
                vertical=True,
                classNames={"root": "segmented-semantic-root"},
                styles={"function": "segmented.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
        align="flex-start",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Segmented(
                id="segmented-state",
                options=["列表", "看板", "日历"],
                value="列表",
                style={"width": "fit-content"},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value='列表'",
                            id="segmented-state-output",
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
        gap="small",
        align="flex-start",
    )


SHAPE_CALLBACK = """
@app.callback(
    Output("segmented-round", "size"),
    Input("segmented-shape-size", "value"),
)
def update_segmented_size(size):
    return size
"""

DYNAMIC_CALLBACK = """
@app.callback(
    Output("segmented-dynamic", "options"),
    Output("segmented-load-more", "disabled"),
    Input("segmented-load-more", "n_clicks"),
)
def load_segmented_options(n_clicks):
    options = ["每日", "每周", "每月"]
    if n_clicks:
        return [*options, "每季度", "每年"], True
    return options, False
"""

CONTROLLED_CALLBACK = """
@app.callback(
    Output("segmented-controlled-output", "code"),
    Input("segmented-controlled", "value"),
)
def show_controlled_segmented(value):
    return f"value={value!r}"
"""

STATE_CALLBACK = """
@app.callback(
    Output("segmented-state-output", "code"),
    Input("segmented-state", "value"),
)
def show_segmented_state(value):
    return f"value={value!r}"
"""

SEGMENTED_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.segmented = dacfuncs.segmented || {};

dacfuncs.segmented.semanticStyles = function (info) {
    var vertical = Boolean(info && info.props && info.props.vertical);
    return vertical ? {
        root: {
            width: 112,
            padding: 4,
            border: "1px solid var(--ant-color-primary-border)"
        },
        icon: { color: "var(--ant-color-primary)" },
        item: { textAlign: "start" }
    } : {};
};
"""

DEMOS = (
    DemoSpec("segmented-basic", "segmented", "基本", "最基本的分段控制器。", basic),
    DemoSpec("segmented-vertical", "segmented", "垂直方向", "使用垂直方向排列选项。", vertical),
    DemoSpec("segmented-block", "segmented", "Block 分段选择器", "宽度自适应父元素。", block),
    DemoSpec(
        "segmented-shape",
        "segmented",
        "胶囊形状",
        "切换尺寸并展示圆角胶囊外观。",
        shape,
        python_callback=SHAPE_CALLBACK,
    ),
    DemoSpec("segmented-disabled", "segmented", "不可用", "禁用整体或指定选项。", disabled),
    DemoSpec(
        "segmented-controlled",
        "segmented",
        "受控模式",
        "通过 value 使用受控模式并监听变更。",
        controlled,
        python_callback=CONTROLLED_CALLBACK,
    ),
    DemoSpec("segmented-custom", "segmented", "自定义渲染", "使用 Dash 组件自定义选项内容。", custom),
    DemoSpec(
        "segmented-dynamic",
        "segmented",
        "动态数据",
        "通过 Dash 回调动态增加选项。",
        dynamic,
        python_callback=DYNAMIC_CALLBACK,
    ),
    DemoSpec("segmented-size", "segmented", "三种大小", "展示大、中、小三种尺寸。", sizes),
    DemoSpec("segmented-with-icon", "segmented", "设置图标", "同时展示图标和文字。", with_icon),
    DemoSpec("segmented-icon-only", "segmented", "只设置图标", "仅使用图标并提供悬停提示。", icon_only),
    DemoSpec("segmented-with-name", "segmented", "配合 name 使用", "为内部 radio 设置表单名称。", with_name),
    DemoSpec(
        "segmented-style-class",
        "segmented",
        "自定义语义结构的样式和类",
        "通过对象和命名函数定制语义节点，并适配亮暗主题。",
        semantic_style,
        javascript=SEGMENTED_JS,
    ),
    DemoSpec(
        "segmented-dash-state",
        "segmented",
        "Dash 状态回调",
        "区分当前值与累计切换次数。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(Output("segmented-round", "size"), Input("segmented-shape-size", "value"))
    def update_segmented_size(size):
        return size

    @app.callback(
        Output("segmented-dynamic", "options"),
        Output("segmented-load-more", "disabled"),
        Input("segmented-load-more", "n_clicks"),
    )
    def load_segmented_options(n_clicks):
        options = ["每日", "每周", "每月"]
        if n_clicks:
            return [*options, "每季度", "每年"], True
        return options, False

    @app.callback(
        Output("segmented-controlled-output", "code"),
        Input("segmented-controlled", "value"),
    )
    def show_controlled_segmented(value):
        return f"value={value!r}"

    @app.callback(
        Output("segmented-state-output", "code"),
        Input("segmented-state", "value"),
    )
    def show_segmented_state(value):
        return f"value={value!r}"
