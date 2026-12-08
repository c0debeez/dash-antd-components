from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec

AVATAR_URL = "https://gw.alipayobjects.com/zos/rmsportal/KDpgvguMpGfqaHPjicRK.svg"
USER_LIST = ["U", "Lucy", "Tom", "Edward"]
COLOR_LIST = ["#f56a00", "#7265e6", "#ffbf00", "#00a2ae"]
GAP_LIST = [4, 3, 2, 1]


def basic():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Avatar(size=64, icon=dac.Icon(icon="user-outlined")),
                    dac.Avatar(size="large", icon=dac.Icon(icon="user-outlined")),
                    dac.Avatar(icon=dac.Icon(icon="user-outlined")),
                    dac.Avatar(size="small", icon=dac.Icon(icon="user-outlined")),
                    dac.Avatar(size=14, icon=dac.Icon(icon="user-outlined")),
                ],
                wrap=True,
                gap="medium",
                align="center",
            ),
            dac.Flex(
                [
                    dac.Avatar(shape="square", size=64, icon=dac.Icon(icon="user-outlined")),
                    dac.Avatar(shape="square", size="large", icon=dac.Icon(icon="user-outlined")),
                    dac.Avatar(shape="square", icon=dac.Icon(icon="user-outlined")),
                    dac.Avatar(shape="square", size="small", icon=dac.Icon(icon="user-outlined")),
                    dac.Avatar(shape="square", size=14, icon=dac.Icon(icon="user-outlined")),
                ],
                wrap=True,
                gap="medium",
                align="center",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def types():
    return dac.Flex(
        [
            dac.Avatar(icon=dac.Icon(icon="user-outlined")),
            dac.Avatar("U"),
            dac.Avatar("USER", size=40),
            dac.Avatar(src=AVATAR_URL),
            dac.Avatar(src=AVATAR_URL, alt="avatar", draggable=False),
            dac.Avatar(
                "U",
                style={"backgroundColor": "#fde3cf", "color": "#f56a00"},
            ),
            dac.Avatar(
                icon=dac.Icon(icon="user-outlined"),
                style={"backgroundColor": "#87d068"},
            ),
        ],
        wrap=True,
        gap="medium",
        align="center",
    )


def dynamic():
    return dac.Flex(
        [
            dac.Avatar(
                USER_LIST[0],
                id="avatar-dynamic",
                size="large",
                gap=GAP_LIST[0],
                style={"backgroundColor": COLOR_LIST[0], "verticalAlign": "middle"},
            ),
            dac.Button("切换用户", id="avatar-change-user", size="small"),
            dac.Button("切换间距", id="avatar-change-gap", size="small"),
        ],
        wrap=True,
        gap="medium",
        align="center",
    )


def fallback():
    return dac.Flex(
        [
            dac.Avatar("A", shape="circle", src="https://invalid.example/not-exist.jpg"),
            dac.Avatar("ABC", shape="circle", src="https://invalid.example/not-exist.jpg"),
        ],
        gap="medium",
    )


def with_badge():
    return dac.Flex(
        [
            dac.Badge(
                dac.Avatar(shape="square", icon=dac.Icon(icon="user-outlined")),
                count=1,
            ),
            dac.Badge(
                dac.Avatar(shape="square", icon=dac.Icon(icon="user-outlined")),
                dot=True,
            ),
        ],
        gap="large",
        align="center",
    )


def group():
    common = [
        dac.Avatar(src="https://api.dicebear.com/10.x/lorelei/svg?seed=1"),
        html.A(
            dac.Avatar("K", style={"backgroundColor": "#f56a00"}),
            href="https://ant.design",
            target="_blank",
        ),
        dac.Tooltip(
            dac.Avatar(
                icon=dac.Icon(icon="user-outlined"),
                style={"backgroundColor": "#87d068"},
            ),
            title="Ant 用户",
            placement="top",
        ),
        dac.Avatar(
            icon=dac.Icon(icon="ant-design-outlined"),
            style={"backgroundColor": "#1677ff"},
        ),
    ]
    max_config = {
        "count": 2,
        "style": {"color": "#f56a00", "backgroundColor": "#fde3cf"},
    }
    return dac.Flex(
        [
            dac.AvatarGroup(common),
            dac.AvatarGroup(common, max=max_config),
            dac.AvatarGroup(common, size="large", max=max_config),
            dac.AvatarGroup(
                common,
                size="large",
                max={
                    **max_config,
                    "style": {**max_config["style"], "cursor": "pointer"},
                    "popover": {"trigger": "click"},
                },
            ),
            dac.AvatarGroup(
                [
                    dac.Avatar("A", style={"backgroundColor": "#fde3cf", "color": "#f56a00"}),
                    dac.Avatar("K", style={"backgroundColor": "#f56a00"}),
                    dac.Avatar(
                        icon=dac.Icon(icon="user-outlined"),
                        style={"backgroundColor": "#87d068"},
                    ),
                    dac.Avatar(
                        icon=dac.Icon(icon="ant-design-outlined"),
                        style={"backgroundColor": "#1677ff"},
                    ),
                ],
                shape="square",
            ),
        ],
        vertical=True,
        gap="large",
    )


def max_count():
    return dac.Flex(
        [
            dac.Space(
                [
                    html.Label("头像数量", htmlFor="avatar-overflow-count"),
                    dac.InputNumber(
                        id="avatar-overflow-count",
                        min=2,
                        max=10,
                        step=1,
                        precision=0,
                        value=4,
                        mode="spinner",
                    ),
                ]
            ),
            dac.Space(
                [
                    html.Label("将溢出项计入上限", htmlFor="avatar-overflow-switch"),
                    dac.Switch(id="avatar-overflow-switch", checked=True),
                ]
            ),
            dac.AvatarGroup(
                [dac.Avatar(label, style={"backgroundColor": "#1677ff"}) for label in "ABCD"],
                id="avatar-overflow-group",
                max={"count": 2},
            ),
        ],
        vertical=True,
        align="start",
        gap="middle",
    )


def responsive():
    return dac.Avatar(
        size={"xs": 24, "sm": 32, "md": 40, "lg": 64, "xl": 80, "xxl": 100},
        icon=dac.Icon(icon="ant-design-outlined"),
    )


def dash_state():
    return dac.Flex(
        [
            dac.Avatar(
                "回退",
                id="avatar-state",
                src="https://invalid.example/avatar-state.jpg",
                size=64,
                style={"backgroundColor": "var(--ant-color-primary)", "cursor": "pointer"},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "n_clicks=0\nn_error=0",
                            id="avatar-state-output",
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
        align="start",
    )


DYNAMIC_CALLBACK = """
@app.callback(
    Output("avatar-dynamic", "children"),
    Output("avatar-dynamic", "style"),
    Output("avatar-dynamic", "gap"),
    Input("avatar-change-user", "n_clicks"),
    Input("avatar-change-gap", "n_clicks"),
    State("avatar-dynamic", "children"),
    State("avatar-dynamic", "style"),
    State("avatar-dynamic", "gap"),
    prevent_initial_call=True,
)
def change_avatar(_, __, user, style, gap):
    style = dict(style or {})
    if ctx.triggered_id == "avatar-change-user":
        index = (USER_LIST.index(user) + 1) % len(USER_LIST)
        style["backgroundColor"] = COLOR_LIST[index]
        return USER_LIST[index], style, gap
    index = (GAP_LIST.index(gap) + 1) % len(GAP_LIST)
    return user, style, GAP_LIST[index]
"""

STATE_CALLBACK = """
@app.callback(
    Output("avatar-state-output", "code"),
    Input("avatar-state", "n_clicks"),
    Input("avatar-state", "n_error"),
)
def show_avatar_state(n_clicks, n_error):
    return f"n_clicks={n_clicks or 0}\\nn_error={n_error or 0}"
"""

MAX_COUNT_CALLBACK = """
from dash import Input, Output

@app.callback(
    Output("avatar-overflow-group", "children"),
    Output("avatar-overflow-group", "max"),
    Input("avatar-overflow-count", "value"),
    Input("avatar-overflow-switch", "checked"),
)
def update_avatar_overflow(count, include_overflow):
    total = min(10, max(2, int(count or 4)))
    limit = 2 if include_overflow and total > 3 else 3
    avatars = [dac.Avatar(chr(65 + index), style={"backgroundColor": "#1677ff"}) for index in range(total)]
    return avatars, {"count": limit}
"""


DEMOS = (
    DemoSpec("avatar-basic", "avatar", "基本", "头像有多种尺寸和圆形、方形两种形状", basic),
    DemoSpec("avatar-type", "avatar", "类型", "支持图片、图标和文字头像", types),
    DemoSpec(
        "avatar-dynamic",
        "avatar",
        "自动调整字符大小",
        "切换文字和 gap，观察字符随头像宽度自动缩放",
        dynamic,
        python_callback=DYNAMIC_CALLBACK,
    ),
    DemoSpec("avatar-fallback", "avatar", "图片加载失败", "图片不可用时回退到图标或文字内容", fallback),
    DemoSpec("avatar-badge", "avatar", "带徽标的头像", "将 Avatar 与 Badge 组合展示提醒状态", with_badge),
    DemoSpec("avatar-group", "avatar", "AvatarGroup", "组合头像并通过 max 收纳超出数量", group),
    DemoSpec(
        "avatar-max-count",
        "avatar",
        "将溢出项计入显示上限",
        "切换是否将 +N 头像计入三个可见位置。",
        max_count,
        python_callback=MAX_COUNT_CALLBACK,
    ),
    DemoSpec("avatar-responsive", "avatar", "响应式尺寸", "根据断点自动调整头像尺寸", responsive),
    DemoSpec(
        "avatar-dash-state",
        "avatar",
        "Dash 状态回调",
        "监听头像点击次数和图片加载错误次数",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
