from __future__ import annotations

from dash import ALL, Input, Output, State, html

import dash_antd_components as dac

from ..spec import DemoSpec

SIMPLE_DATA = [
    "赛车向人群喷出燃烧的燃料。",
    "日本公主将与平民结婚。",
    "澳大利亚人在内陆事故后步行 100 公里。",
    "男子因婚礼女孩失踪案被起诉。",
    "洛杉矶正在对抗大规模山火。",
]


def _meta(index: int):
    return dac.ListItemMeta(
        avatar=dac.Avatar(src=f"https://api.dicebear.com/10.x/lorelei/svg?seed={index}"),
        title=html.A(f"Ant Design 标题 {index + 1}", href="https://ant.design"),
        description="Ant Design 是由蚂蚁集团体验技术部精心设计的企业级设计语言。",
    )


def simple():
    def sized_list(size="default"):
        return dac.List(
            [dac.ListItem([dac.Text("[条目]", mark=True), f" {item}"]) for item in SIMPLE_DATA],
            size=size,
            header=html.Div("页眉"),
            footer=html.Div("页脚"),
            bordered=True,
        )

    return dac.Flex(
        [
            dac.Divider("默认尺寸", titlePlacement="start"),
            sized_list(),
            dac.Divider("小尺寸", titlePlacement="start"),
            sized_list("small"),
            dac.Divider("大尺寸", titlePlacement="start"),
            sized_list("large"),
        ],
        vertical=True,
        gap="small",
        className="w-full",
    )


def basic():
    return dac.List(
        [dac.ListItem(_meta(index)) for index in range(4)],
        itemLayout="horizontal",
    )


def load_more():
    return dac.List(
        [
            dac.ListItem(
                [
                    _meta(index),
                    html.Div("内容"),
                ],
                actions=[html.A("编辑"), html.A("更多")],
            )
            for index in range(3)
        ],
        id="list-load-more",
        itemLayout="horizontal",
        loadMore=dac.Button("加载更多", id="list-load-more-button"),
    )


def vertical():
    return dac.List(
        [
            dac.ListItem(
                [
                    _meta(index),
                    html.P(
                        "我们提供设计原则、实用模式和高质量设计资源，帮助用户高效创建产品原型。",
                        className="m-0",
                    ),
                ],
                actions=[
                    dac.Space([dac.Icon(icon="StarOutlined"), "156"]),
                    dac.Space([dac.Icon(icon="LikeOutlined"), "156"]),
                    dac.Space([dac.Icon(icon="MessageOutlined"), "2"]),
                ],
                extra=dac.Image(
                    width=272,
                    preview=False,
                    src="https://gw.alipayobjects.com/zos/rmsportal/mqaQswcyDLcXyDKnZfES.png",
                    alt="列表插图",
                ),
            )
            for index in range(3)
        ],
        itemLayout="vertical",
        size="large",
        pagination={"pageSize": 3},
        footer=html.Div([html.B("Ant Design"), " 页脚部分"]),
    )


def pagination():
    return dac.Flex(
        [
            dac.Space(
                [
                    html.Span("分页位置："),
                    dac.RadioGroup(
                        id="list-pagination-position",
                        value="bottom",
                        optionType="button",
                        options=["top", "bottom", "both"],
                    ),
                ],
                wrap=True,
            ),
            dac.Space(
                [
                    html.Span("分页对齐："),
                    dac.RadioGroup(
                        id="list-pagination-align",
                        value="center",
                        optionType="button",
                        options=["start", "center", "end"],
                    ),
                ],
                wrap=True,
            ),
            dac.List(
                [dac.ListItem(_meta(index)) for index in range(4)],
                id="list-pagination",
                current=1,
                pageSize=2,
                pagination={"position": "bottom", "align": "center", "total": 4},
            ),
            dac.Prism(
                "current=1\npageSize=2\nn_changes=0",
                id="list-pagination-state",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
        className="w-full",
    )


def grid():
    return dac.List(
        [dac.ListItem(dac.Card(f"卡片内容 {index + 1}", title=f"标题 {index + 1}")) for index in range(4)],
        grid={"gutter": 16, "column": 4},
    )


def responsive_grid():
    return dac.List(
        [dac.ListItem(dac.Card(f"卡片内容 {index + 1}", title=f"标题 {index + 1}")) for index in range(6)],
        grid={"gutter": 16, "xs": 1, "sm": 2, "md": 4, "lg": 4, "xl": 6, "xxl": 3},
    )


def empty():
    return dac.List(
        locale={"emptyText": dac.Empty(description="暂无列表数据", image="simple")},
        bordered=True,
    )


def semantic_style():
    return dac.List(
        [
            dac.ListItem(
                _meta(index),
                actions=[html.A("查看")],
                extra=dac.Tag("活跃", color="success"),
                classNames={"actions": "text-[var(--ant-color-primary)]"},
                styles={"extra": {"marginInlineStart": 16}},
            )
            for index in range(2)
        ],
        bordered=True,
        className="rounded-lg overflow-hidden",
    )


def dash_state():
    return dac.Flex(
        [
            dac.List(
                [
                    dac.ListItem(
                        f"可点击条目 {index + 1}",
                        id={"type": "list-clickable-item", "index": index},
                    )
                    for index in range(3)
                ],
                bordered=True,
            ),
            dac.Prism(
                "尚未点击列表项",
                id="list-click-state",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
    )


LOAD_MORE_CALLBACK = """
@app.callback(
    Output("list-load-more", "children"),
    Input("list-load-more-button", "n_clicks"),
    State("list-load-more", "children"),
    prevent_initial_call=True,
)
def append_list_items(n_clicks, children):
    next_index = len(children)
    return children + [
        dac.ListItem(
            [
                _meta(next_index),
                html.Div("内容"),
            ],
            actions=[html.A("编辑"), html.A("更多")],
        )
    ]
"""

PAGINATION_CALLBACK = """
@app.callback(
    Output("list-pagination", "pagination"),
    Input("list-pagination-position", "value"),
    Input("list-pagination-align", "value"),
)
def update_list_pagination(position, align):
    return {"position": position, "align": align, "total": 4}


@app.callback(
    Output("list-pagination-state", "code"),
    Input("list-pagination", "current"),
    Input("list-pagination", "pageSize"),
    Input("list-pagination", "n_changes"),
)
def show_list_pagination_state(current, page_size, n_changes):
    return f"current={current}\\npageSize={page_size}\\nn_changes={n_changes}"
"""

CLICK_CALLBACK = """
@app.callback(
    Output("list-click-state", "code"),
    Input({"type": "list-clickable-item", "index": ALL}, "n_clicks"),
    prevent_initial_call=True,
)
def show_clicked_list_item(clicks):
    index = max(range(len(clicks)), key=lambda item: clicks[item] or 0)
    return f"条目 {index + 1}：n_clicks={clicks[index] or 0}"
"""

DEMOS = (
    DemoSpec("list-simple", "list", "简单列表", "展示带页眉、页脚、边框和三种尺寸的列表。", simple, wide=True),
    DemoSpec("list-basic", "list", "基础列表", "使用 ListItemMeta 组合头像、标题与描述。", basic, wide=True),
    DemoSpec(
        "list-load-more",
        "list",
        "加载更多",
        "通过 Dash 回调向列表追加条目。",
        load_more,
        python_callback=LOAD_MORE_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec("list-vertical", "list", "竖排列表样式", "竖排布局支持操作区和额外内容。", vertical, wide=True),
    DemoSpec(
        "list-pagination",
        "list",
        "分页设置",
        "控制分页位置、对齐方式并观察分页状态。",
        pagination,
        python_callback=PAGINATION_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec("list-grid", "list", "栅格列表", "通过 grid 配置等宽卡片列表。", grid, wide=True),
    DemoSpec(
        "list-responsive",
        "list",
        "响应式的栅格列表",
        "为不同断点配置列数。",
        responsive_grid,
        wide=True,
    ),
    DemoSpec("list-empty", "list", "空状态", "通过 locale.emptyText 自定义空列表内容。", empty),
    DemoSpec(
        "list-style-class",
        "list",
        "自定义语义结构的样式和类",
        "使用 ListItem 的 classNames 和 styles 调整操作区与额外内容。",
        semantic_style,
        wide=True,
    ),
    DemoSpec(
        "list-dash-state",
        "list",
        "Dash 点击回调",
        "通过 ListItem.n_clicks 区分最近点击的列表项。",
        dash_state,
        python_callback=CLICK_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("list-load-more", "children"),
        Input("list-load-more-button", "n_clicks"),
        State("list-load-more", "children"),
        prevent_initial_call=True,
    )
    def append_list_items(n_clicks, children):
        next_index = len(children)
        return children + [
            dac.ListItem(
                [_meta(next_index), html.Div("内容")],
                actions=[html.A("编辑"), html.A("更多")],
            )
        ]

    @app.callback(
        Output("list-pagination", "pagination"),
        Input("list-pagination-position", "value"),
        Input("list-pagination-align", "value"),
    )
    def update_list_pagination(position, align):
        return {"position": position, "align": align, "total": 4}

    @app.callback(
        Output("list-pagination-state", "code"),
        Input("list-pagination", "current"),
        Input("list-pagination", "pageSize"),
        Input("list-pagination", "n_changes"),
    )
    def show_list_pagination_state(current, page_size, n_changes):
        return f"current={current}\npageSize={page_size}\nn_changes={n_changes}"

    @app.callback(
        Output("list-click-state", "code"),
        Input({"type": "list-clickable-item", "index": ALL}, "n_clicks"),
        prevent_initial_call=True,
    )
    def show_clicked_list_item(clicks):
        index = max(range(len(clicks)), key=lambda item: clicks[item] or 0)
        return f"条目 {index + 1}：n_clicks={clicks[index] or 0}"
