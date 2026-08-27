from __future__ import annotations

from typing import TypedDict

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec


class SharedMetaProps(TypedDict):
    avatar: dac.Avatar
    description: str


CARD_ACTIONS = [
    dac.Icon(icon="setting-outlined"),
    dac.Icon(icon="edit-outlined"),
    dac.Icon(icon="ellipsis-outlined"),
]


def simple():
    return dac.Card(
        [
            html.P("卡片内容"),
            html.P("卡片内容"),
            html.P("卡片内容"),
        ],
        style={"width": 300},
    )


def sizes():
    content = [html.P("卡片内容") for _ in range(3)]
    return dac.Flex(
        [
            dac.Card(
                content,
                title="默认尺寸卡片",
                extra=dac.Link("更多", href="#"),
                style={"width": 300},
            ),
            dac.Card(
                content,
                size="small",
                title="小尺寸卡片",
                extra=dac.Link("更多", href="#"),
                style={"width": 300},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def borderless():
    return html.Div(
        dac.Card(
            [html.P("卡片内容"), html.P("卡片内容"), html.P("卡片内容")],
            title="无边框卡片",
            variant="borderless",
            style={"width": 300},
        ),
        className="rounded-lg bg-(--ant-color-fill-alter) p-6",
    )


def flexible_content():
    return html.Div(
        dac.Card(
            dac.CardMeta(
                title="欧洲街头音乐",
                description="www.instagram.com",
            ),
            hoverable=True,
            variant="borderless",
            style={"width": 240},
            cover=html.Img(
                src="https://os.alipayobjects.com/rmsportal/QBnOOoLaAfKPirc.png",
                alt="街头音乐示例",
                draggable="false",
                className="block h-40 w-full object-cover",
            ),
        ),
        className="rounded-lg bg-(--ant-color-fill-alter) p-6",
    )


def grid_card():
    grid_style = {"width": "25%", "textAlign": "center"}
    return dac.Card(
        [
            dac.CardGrid("内容", style=grid_style),
            dac.CardGrid("内容", hoverable=False, style=grid_style),
            *[dac.CardGrid("内容", style=grid_style) for _ in range(5)],
        ],
        title="卡片标题",
    )


def in_columns():
    return dac.Row(
        [
            dac.Col(
                dac.Card("卡片内容", title="卡片标题", variant="borderless"),
                xs=24,
                md=8,
            )
            for _ in range(3)
        ],
        gutter=[16, 16],
        className="rounded-lg bg-(--ant-color-fill-alter) p-4",
    )


def inner_card():
    return dac.Card(
        [
            dac.Card(
                "内部卡片内容",
                type="inner",
                title="内部卡片标题",
                extra=dac.Link("更多", href="#"),
            ),
            dac.Card(
                "内部卡片内容",
                type="inner",
                title="内部卡片标题",
                extra=dac.Link("更多", href="#"),
                style={"marginTop": 16},
            ),
        ],
        title="卡片标题",
    )


def loading_card():
    return dac.Flex(
        [
            dac.Switch(
                id="card-loading-switch",
                checked=False,
                checkedChildren="显示内容",
                unCheckedChildren="显示骨架",
            ),
            dac.Card(
                dac.CardMeta(
                    avatar=dac.Avatar(src="https://api.dicebear.com/10.x/lorelei/svg?seed=1"),
                    title="卡片标题",
                    description=html.Div([html.P("这是描述"), html.P("这是描述")]),
                ),
                id="card-loading-first",
                loading=True,
                actions=CARD_ACTIONS,
                style={"minWidth": 300},
            ),
            dac.Card(
                dac.CardMeta(
                    avatar=dac.Avatar(src="https://api.dicebear.com/10.x/lorelei/svg?seed=2"),
                    title="卡片标题",
                    description=html.Div([html.P("这是描述"), html.P("这是描述")]),
                ),
                id="card-loading-second",
                loading=True,
                actions=CARD_ACTIONS,
                style={"minWidth": 300},
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def meta_card():
    return dac.Card(
        dac.CardMeta(
            avatar=dac.Avatar(src="https://api.dicebear.com/10.x/lorelei/svg?seed=8"),
            title="卡片标题",
            description="这是描述",
        ),
        style={"width": 300},
        cover=html.Img(
            src="https://gw.alipayobjects.com/zos/rmsportal/JiqGstEfoWAOHiTxclqi.png",
            alt="卡片封面示例",
            draggable="false",
            className="block w-full object-cover",
        ),
        actions=CARD_ACTIONS,
    )


def tabs_card():
    return dac.Flex(
        [
            dac.Card(
                html.P("内容 1", id="card-tabs-first-content"),
                id="card-tabs-first",
                title="卡片标题",
                extra=dac.Link("更多", href="#"),
                tabList=[
                    {"key": "tab1", "tab": "页签 1"},
                    {"key": "tab2", "tab": "页签 2"},
                ],
                activeTabKey="tab1",
            ),
            dac.Card(
                html.P("应用内容", id="card-tabs-second-content"),
                id="card-tabs-second",
                tabList=[
                    {"key": "article", "label": "文章"},
                    {"key": "app", "label": "应用"},
                    {"key": "project", "label": "项目"},
                ],
                activeTabKey="app",
                tabBarExtraContent=dac.Link("更多", href="#"),
                tabProps={"size": "medium"},
            ),
        ],
        vertical=True,
        gap="large",
    )


def semantic_style():
    shared_actions = [
        dac.Icon(icon="heart-outlined", style={"color": "#ff6b6b"}),
        dac.Icon(icon="share-alt-outlined", style={"color": "#4ecdc4"}),
        dac.Icon(icon="edit-outlined", style={"color": "#45b7d1"}),
    ]
    shared_meta: SharedMetaProps = {
        "avatar": dac.Avatar(src="https://api.dicebear.com/10.x/lorelei/svg?seed=3"),
        "description": "这是描述",
    }
    return dac.Flex(
        [
            dac.Card(
                dac.CardMeta(title="对象样式 Meta 标题", **shared_meta),
                title="对象样式卡片",
                extra=dac.Button("更多", type="link"),
                actions=shared_actions,
                variant="borderless",
                classNames={
                    "root": "border border-(--ant-color-border-secondary)",
                    "header": "border-b-0",
                },
                styles={
                    "root": {
                        "width": 300,
                        "borderRadius": 8,
                        "boxShadow": "0 2px 8px var(--ant-color-fill-secondary)",
                    },
                    "title": {"fontSize": 16, "fontWeight": 500},
                    "body": {"paddingTop": 0},
                },
            ),
            dac.Card(
                dac.CardMeta(
                    title="函数样式 Meta 标题",
                    styles={
                        "title": {"color": "var(--ant-color-primary-text)"},
                        "description": {"color": "var(--ant-color-text-secondary)"},
                    },
                    **shared_meta,
                ),
                title="函数样式卡片",
                extra=dac.Button("更多", type="link"),
                actions=shared_actions,
                styles={"function": "card.semanticStyles"},
            ),
        ],
        wrap=True,
        gap="medium",
        align="start",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Card(
                html.P("概览内容", id="card-state-content"),
                id="card-state",
                title="受控页签",
                persistence=True,
                persisted_props=["activeTabKey"],
                persistence_type="local",
                tabList=[
                    {"key": "overview", "label": "概览"},
                    {"key": "activity", "label": "动态"},
                    {"key": "settings", "label": "设置"},
                ],
                activeTabKey="overview",
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "activeTabKey='overview'",
                            id="card-state-output",
                            className="m-0 rounded bg-(--ant-color-fill-quaternary) p-3",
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


CARD_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.card = dacfuncs.card || {};

dacfuncs.card.semanticStyles = function (info) {
    var outlined = !info || !info.props || info.props.variant !== "borderless";
    return {
        root: {
            width: 300,
            borderColor: outlined ? "var(--ant-color-primary-border)" : "transparent",
            borderRadius: 8,
            boxShadow: "0 2px 8px var(--ant-color-fill-secondary)"
        },
        title: {
            color: "var(--ant-color-primary-text)",
            fontSize: 16,
            fontWeight: 500
        },
        extra: { color: "var(--ant-color-primary-text)" }
    };
};
"""


LOADING_CALLBACK = """
@app.callback(
    Output("card-loading-first", "loading"),
    Output("card-loading-second", "loading"),
    Input("card-loading-switch", "checked"),
)
def toggle_card_loading(checked):
    loading = not bool(checked)
    return loading, loading
"""


TABS_CALLBACK = """
@app.callback(
    Output("card-tabs-first-content", "children"),
    Input("card-tabs-first", "activeTabKey"),
)
def update_first_card_tab(active_key):
    return {"tab1": "内容 1", "tab2": "内容 2"}.get(active_key, "")


@app.callback(
    Output("card-tabs-second-content", "children"),
    Input("card-tabs-second", "activeTabKey"),
)
def update_second_card_tab(active_key):
    return {
        "article": "文章内容",
        "app": "应用内容",
        "project": "项目内容",
    }.get(active_key, "")
"""


STATE_CALLBACK = """
@app.callback(
    Output("card-state-content", "children"),
    Output("card-state-output", "code"),
    Input("card-state", "activeTabKey"),
)
def show_card_state(active_key):
    content = {
        "overview": "概览内容",
        "activity": "动态内容",
        "settings": "设置内容",
    }.get(active_key, "")
    return content, f"activeTabKey={active_key!r}"
"""


DEMOS = (
    DemoSpec("card-simple", "card", "简洁卡片", "只包含内容区域的卡片", simple),
    DemoSpec("card-size", "card", "基本卡片", "提供默认和小尺寸卡片", sizes),
    DemoSpec("card-borderless", "card", "无边框卡片", "在有背景色的容器中使用无边框卡片", borderless),
    DemoSpec("card-flexible", "card", "灵活的内容", "通过封面与 CardMeta 展示图文信息", flexible_content),
    DemoSpec("card-grid", "card", "栅格卡片", "使用 CardGrid 将内容划分为等宽网格", grid_card),
    DemoSpec("card-column", "card", "栅格布局", "在响应式栅格中排列多张卡片", in_columns),
    DemoSpec("card-inner", "card", "内部卡片", "在普通卡片中展示多层级内容", inner_card),
    DemoSpec(
        "card-loading",
        "card",
        "加载中状态",
        "通过 loading 在骨架占位和真实内容之间切换",
        loading_card,
        python_callback=LOADING_CALLBACK,
    ),
    DemoSpec("card-meta", "card", "支持更多内容配置", "组合封面、操作组、头像、标题和描述", meta_card),
    DemoSpec(
        "card-tabs",
        "card",
        "带页签的卡片",
        "通过 activeTabKey 与 Dash 回调同步卡片页签内容",
        tabs_card,
        python_callback=TABS_CALLBACK,
    ),
    DemoSpec(
        "card-style-class",
        "card",
        "自定义语义结构的样式和类",
        "同时演示 Card 与 CardMeta 的 classNames、styles 对象和命名函数",
        semantic_style,
        javascript=CARD_JS,
    ),
    DemoSpec(
        "card-dash-state",
        "card",
        "Dash 状态回调",
        "监听受控页签键和页签切换次数",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("card-loading-first", "loading"),
        Output("card-loading-second", "loading"),
        Input("card-loading-switch", "checked"),
    )
    def toggle_card_loading(checked):
        loading = not bool(checked)
        return loading, loading

    @app.callback(Output("card-tabs-first-content", "children"), Input("card-tabs-first", "activeTabKey"))
    def update_first_card_tab(active_key):
        return {"tab1": "内容 1", "tab2": "内容 2"}.get(active_key, "")

    @app.callback(
        Output("card-tabs-second-content", "children"),
        Input("card-tabs-second", "activeTabKey"),
    )
    def update_second_card_tab(active_key):
        return {
            "article": "文章内容",
            "app": "应用内容",
            "project": "项目内容",
        }.get(active_key, "")

    @app.callback(
        Output("card-state-content", "children"),
        Output("card-state-output", "code"),
        Input("card-state", "activeTabKey"),
    )
    def show_card_state(active_key):
        content = {
            "overview": "概览内容",
            "activity": "动态内容",
            "settings": "设置内容",
        }.get(active_key, "")
        return content, f"activeTabKey={active_key!r}"
