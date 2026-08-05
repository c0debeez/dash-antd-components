from __future__ import annotations

import json

from dash import ALL, Input, Output, State, ctx, html, no_update

import dash_antd_components as dac

from ..spec import DemoSpec

HEIGHTS = [150, 50, 90, 70, 110, 150, 130, 80, 50, 90, 100, 150, 60, 50, 80]


def _dynamic_card(key: int, height: int):
    return dac.Card(
        [
            str(key + 1),
            dac.Button(
                id={"type": "masonry-remove-item", "index": key},
                size="small",
                type="text",
                icon=dac.Icon(icon="CloseOutlined"),
                style={
                    "position": "absolute",
                    "insetBlockStart": 8,
                    "insetInlineEnd": 8,
                },
            ),
        ],
        size="small",
        style={"height": height, "position": "relative"},
    )


def _rendered_items(heights=HEIGHTS):
    return [dac.MasonryItem(key=f"item-{index}", data=height) for index, height in enumerate(heights)]


def _dynamic_items():
    return [
        dac.MasonryItem(
            key=index,
            column=index % 4,
            data=height,
            children=_dynamic_card(index, height),
        )
        for index, height in enumerate(HEIGHTS)
    ]


def _item_props(item):
    if hasattr(item, "to_plotly_json"):
        return item.to_plotly_json()["props"]
    if isinstance(item, dict):
        return item.get("props", item)
    return {}


def _item_state(item):
    props = _item_props(item)
    return {key: props[key] for key in ("key", "column", "data", "height") if key in props}


def _next_masonry_column(items, columns=4, gutter=16):
    column_heights = [0] * columns
    for item in items:
        props = _item_props(item)
        column = props.get("column")
        if not isinstance(column, int) or not 0 <= column < columns:
            column = min(range(columns), key=column_heights.__getitem__)
        height = props.get("height", props.get("data", 0))
        if not isinstance(height, (int, float)):
            height = 0
        column_heights[column] += height + (gutter if column_heights[column] else 0)
    return min(range(columns), key=column_heights.__getitem__)


def basic():
    items = _rendered_items()
    items[4] = dac.MasonryItem(
        key="item-4",
        data=HEIGHTS[4],
        children=dac.Card(
            dac.CardMeta(title="I'm Special", description="Let's have a meal"),
            size="small",
            cover=html.Img(
                src="https://images.unsplash.com/photo-1491961865842-98f7befd1a60?w=523&auto=format",
                alt="food",
            ),
        ),
    )
    return dac.Masonry(
        columns=4,
        gutter=16,
        items=items,
        itemRender={"function": "masonry.renderCard"},
    )


def responsive():
    heights = [120, 55, 85, 160, 95, 140, 75, 110, 65, 130, 90, 145, 55, 100, 80]
    return dac.Masonry(
        columns={"xs": 1, "sm": 2, "md": 3, "lg": 4},
        gutter={"xs": 8, "sm": 12, "md": 16},
        items=_rendered_items(heights),
        itemRender={"function": "masonry.renderCard"},
    )


def images():
    image_urls = [
        "https://images.unsplash.com/photo-1510001618818-4b4e3d86bf0f",
        "https://images.unsplash.com/photo-1507513319174-e556268bb244",
        "https://images.unsplash.com/photo-1474181487882-5abf3f0ba6c2",
        "https://images.unsplash.com/photo-1492778297155-7be4c83960c7",
        "https://images.unsplash.com/photo-1508062878650-88b52897f298",
        "https://images.unsplash.com/photo-1506158278516-d720e72406fc",
        "https://images.unsplash.com/photo-1552203274-e3c7bd771d26",
        "https://images.unsplash.com/photo-1528163186890-de9b86b54b51",
        "https://images.unsplash.com/photo-1727423304224-6d2fd99b864c",
        "https://images.unsplash.com/photo-1675090391405-432434e23595",
        "https://images.unsplash.com/photo-1554196967-97a8602084d9",
        "https://images.unsplash.com/photo-1491961865842-98f7befd1a60",
        "https://images.unsplash.com/photo-1721728613411-d56d2ddda959",
        "https://images.unsplash.com/photo-1731901245099-20ac7f85dbaa",
        "https://images.unsplash.com/photo-1617694455303-59af55af7e58",
        "https://images.unsplash.com/photo-1709198165282-1dab551df890",
    ]
    return dac.Masonry(
        columns=4,
        gutter=16,
        items=[dac.MasonryItem(key=f"item-{index}", data=url) for index, url in enumerate(image_urls)],
        itemRender={"function": "masonry.renderImage"},
    )


def dynamic():
    return dac.Flex(
        [
            dac.Masonry(
                id="masonry-dynamic",
                columns=4,
                gutter=16,
                items=_dynamic_items(),
            ),
            dac.Button("添加项目", id="masonry-add-item", block=True),
            dac.Prism(id="masonry-items-output", className="whitespace-pre-wrap", language="json", theme="system"),
        ],
        vertical=True,
        gap=16,
    )


def semantic_style():
    items = _rendered_items([120, 80, 100, 60, 140, 90, 110, 70])
    class_names = {
        "root": "h-[260px] rounded-lg border border-solid border-[#d9d9d9] bg-[#fafafa] p-4 dark:bg-[#1f1f1f]",
        "item": "scale-[.98] overflow-hidden rounded-xl border border-solid border-[#ccc] transition-transform",
    }
    return dac.Flex(
        [
            html.Div(
                [
                    dac.Title("classNames 和 styles 对象", level=4),
                    dac.Masonry(
                        columns=4,
                        gutter=16,
                        items=items,
                        itemRender={"function": "masonry.renderCard"},
                        classNames=class_names,
                        styles={
                            "root": {
                                "borderRadius": 12,
                                "padding": 20,
                                "height": 260,
                                "backgroundColor": "rgba(250,250,250,0.5)",
                            },
                            "item": {
                                "transform": "scale(0.98)",
                                "transition": "transform 0.2s ease",
                                "border": "1px solid #ccc",
                            },
                        },
                    ),
                ]
            ),
            dac.Divider(),
            html.Div(
                [
                    dac.Title("classNames 和 styles 函数", level=4),
                    dac.Masonry(
                        columns=3,
                        gutter=12,
                        items=items[:6],
                        itemRender={"function": "masonry.renderCard"},
                        classNames=class_names,
                        styles={"function": "masonry.semanticStyles"},
                    ),
                ]
            ),
        ],
        vertical=True,
        gap=24,
    )


MASONRY_CARD_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
var dac = window.dash_antd_components;
dacfuncs.masonry = dacfuncs.masonry || {};
dacfuncs.masonry.renderCard = function ({ data, index }) {
    return React.createElement(dac.Card, { size: "small", style: { height: data } }, index + 1);
};"""


MASONRY_IMAGE_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.masonry = dacfuncs.masonry || {};
dacfuncs.masonry.renderImage = function ({ data }) {
    return React.createElement("img", {
        src: `${data}?w=523&auto=format`, alt: "sample", style: { width: "100%" }
    });
};"""


MASONRY_SEMANTIC_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
var dac = window.dash_antd_components;
dacfuncs.masonry = dacfuncs.masonry || {};
dacfuncs.masonry.renderCard = function ({ data, index }) {
    return React.createElement(dac.Card, { size: "small", style: { height: data } }, index + 1);
};
dacfuncs.masonry.semanticStyles = function (info) {
    return {
        root: {
            border: info.props.columns > 2 ? "2px solid #1890ff" : "2px solid #52c41a",
            padding: 20,
            height: 280,
            backgroundColor: "rgba(240,248,255,.6)"
        },
        item: { boxShadow: "0 2px 8px rgba(0,0,0,.1)", border: "1px solid #1890ff" }
    };
};"""


DYNAMIC_CALLBACK = """
def _next_masonry_column(items, columns=4, gutter=16):
    column_heights = [0] * columns
    for item in items:
        props = _item_props(item)
        column = props.get("column")
        if not isinstance(column, int) or not 0 <= column < columns:
            column = min(range(columns), key=column_heights.__getitem__)
        height = props.get("height", props.get("data", 0))
        if not isinstance(height, (int, float)):
            height = 0
        column_heights[column] += height + (gutter if column_heights[column] else 0)
    return min(range(columns), key=column_heights.__getitem__)


@app.callback(
    Output("masonry-dynamic", "items"),
    Input("masonry-add-item", "n_clicks"),
    Input({"type": "masonry-remove-item", "index": ALL}, "n_clicks"),
    State("masonry-dynamic", "items"),
    prevent_initial_call=True,
)
def update_masonry_items(_, _remove_clicks, items):
    items = items or []

    if ctx.triggered_id == "masonry-add-item":
        key = max((_item_props(item)["key"] for item in items), default=-1) + 1
        height = 50 + (key * 37) % 100
        column = _next_masonry_column(items)
        return [
            *items,
            dac.MasonryItem(
                key=key,
                column=column,
                data=height,
                children=_dynamic_card(key, height),
            ),
        ]

    triggered_id = ctx.triggered_id
    if (
        isinstance(triggered_id, dict)
        and triggered_id.get("type") == "masonry-remove-item"
    ):
        remove_key = triggered_id["index"]
        return [item for item in items if _item_props(item)["key"] != remove_key]

    return no_update


@app.callback(
    Output("masonry-items-output", "code"),
    Input("masonry-dynamic", "items"),
)
def show_masonry_items(items):
    return json.dumps(
        {"items": [_item_state(item) for item in (items or [])]},
        ensure_ascii=False,
        indent=2,
    )
"""


DEMOS = (
    DemoSpec(
        "masonry-basic",
        "masonry",
        "基础用法",
        "通过 columns 设置列数，gutter 设置间距",
        basic,
        javascript=MASONRY_CARD_JS,
        wide=True,
    ),
    DemoSpec(
        "masonry-responsive",
        "masonry",
        "响应式",
        "按断点设置列数和间距",
        responsive,
        javascript=MASONRY_CARD_JS,
        wide=True,
    ),
    DemoSpec(
        "masonry-image",
        "masonry",
        "图片",
        "图片加载后动态调整项目位置",
        images,
        javascript=MASONRY_IMAGE_JS,
        wide=True,
    ),
    DemoSpec(
        "masonry-dynamic",
        "masonry",
        "动态更新",
        "通过 Dash 回调增删项目，并同步显示更新后的 items",
        dynamic,
        python_callback=DYNAMIC_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "masonry-style-class",
        "masonry",
        "自定义语义结构的样式和类",
        "classNames 和 styles 支持对象及命名函数引用",
        semantic_style,
        javascript=MASONRY_SEMANTIC_JS,
        wide=True,
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("masonry-dynamic", "items"),
        Input("masonry-add-item", "n_clicks"),
        Input({"type": "masonry-remove-item", "index": ALL}, "n_clicks"),
        State("masonry-dynamic", "items"),
        prevent_initial_call=True,
    )
    def update_masonry_items(_, _remove_clicks, items):
        items = items or []

        if ctx.triggered_id == "masonry-add-item":
            key = max((_item_props(item)["key"] for item in items), default=-1) + 1
            height = 50 + (key * 37) % 100
            column = _next_masonry_column(items)
            return [
                *items,
                dac.MasonryItem(
                    key=key,
                    column=column,
                    data=height,
                    children=_dynamic_card(key, height),
                ),
            ]

        triggered_id = ctx.triggered_id
        if isinstance(triggered_id, dict) and triggered_id.get("type") == "masonry-remove-item":
            remove_key = triggered_id["index"]
            return [item for item in items if _item_props(item)["key"] != remove_key]

        return no_update

    @app.callback(
        Output("masonry-items-output", "code"),
        Input("masonry-dynamic", "items"),
    )
    def show_masonry_items(items):
        return json.dumps(
            {"items": [_item_state(item) for item in (items or [])]},
            ensure_ascii=False,
            indent=2,
        )
