from __future__ import annotations

from typing import cast

from dash import dcc, html

import dash_antd_components as dac
from dash_antd_components.Masonry import MasonryItemType

from ...spec import DemoSpec

HEIGHTS = [150, 50, 90, 70, 110, 150, 130, 80, 50, 90, 100, 150, 60, 50, 80]
COLUMNS = 4
GUTTER = 16
MAX_ITEMS = 25
LIMIT_MESSAGE = "已超过最大数量限制，最多只能添加 25 个项目。"


def dynamic_card(key: int, height: int):
    return dac.Card(
        [
            str(key + 1),
            dac.Button(
                id={"type": "masonry-remove-item", "index": key},
                size="small",
                type="text",
                icon=dac.Icon(icon="close-outlined"),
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


def rendered_items(heights=HEIGHTS) -> list[MasonryItemType]:
    return cast(
        list[MasonryItemType],
        [{"key": f"item-{index}", "data": height} for index, height in enumerate(heights)],
    )


def dynamic_item_data():
    return [
        {
            "key": index,
            "column": index % COLUMNS,
            "height": height,
        }
        for index, height in enumerate(HEIGHTS)
    ]


def render_dynamic_items(item_data) -> list[MasonryItemType]:
    return cast(
        list[MasonryItemType],
        [
            {
                **item,
                "data": item["height"],
                "children": dynamic_card(item["key"], item["height"]),
            }
            for item in item_data or []
        ],
    )


def next_masonry_column(items, columns=COLUMNS, gutter=GUTTER):
    column_heights: list[float] = [0.0] * columns
    for item in items:
        column = item.get("column")
        if not isinstance(column, int) or not 0 <= column < columns:
            column = min(range(columns), key=column_heights.__getitem__)
        height = item.get("height", item.get("data", 0))
        if not isinstance(height, (int, float)):
            height = 0
        column_heights[column] += height + (gutter if column_heights[column] else 0)
    return min(range(columns), key=column_heights.__getitem__)


def basic():
    items = rendered_items()
    items[4] = {
        "key": "item-4",
        "data": HEIGHTS[4],
        "children": dac.Card(
            dac.CardMeta(title="I'm Special", description="Let's have a meal"),
            size="small",
            cover=html.Img(
                src="https://images.unsplash.com/photo-1491961865842-98f7befd1a60?w=523&auto=format",
                alt="food",
            ),
        ),
    }
    return dac.Masonry(
        columns=COLUMNS,
        gutter=GUTTER,
        items=items,
        itemRender={"function": "masonry.renderCard"},
    )


def responsive():
    heights = [120, 55, 85, 160, 95, 140, 75, 110, 65, 130, 90, 145, 55, 100, 80]
    return dac.Masonry(
        columns={"xs": 1, "sm": 2, "md": 3, "lg": 4},
        gutter={"xs": 8, "sm": 12, "md": 16},
        items=rendered_items(heights),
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
        columns=COLUMNS,
        gutter=GUTTER,
        items=[{"key": f"item-{index}", "data": url} for index, url in enumerate(image_urls)],
        itemRender={"function": "masonry.renderImage"},
    )


def dynamic():
    item_data = dynamic_item_data()
    return dac.Flex(
        [
            dcc.Store(
                id="masonry-dynamic-store",
                data=item_data,
                storage_type="session",
            ),
            dac.Masonry(
                id="masonry-dynamic",
                columns=COLUMNS,
                gutter=GUTTER,
                items=render_dynamic_items(item_data),
                style={"minHeight": 448},
            ),
            dac.Button("添加项目", id="masonry-add-item", block=True),
            dac.Fragment(id="masonry-dynamic-message"),
        ],
        vertical=True,
        gap=16,
    )


def semantic_style():
    items = rendered_items([120, 80, 100, 60, 140, 90, 110, 70])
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
                        columns=COLUMNS,
                        gutter=GUTTER,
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


MASONRY_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.masonry = dacfuncs.masonry || {};
dacfuncs.masonry.renderCard = function ({ data, index }) {
    var dac = window.dash_antd_components;
    return React.createElement(dac.Card, { size: "small", style: { height: data } }, index + 1);
};
dacfuncs.masonry.renderImage = function ({ data }) {
    return React.createElement("img", {
        src: `${data}?w=523&auto=format`, alt: "sample", style: { width: "100%" }
    });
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
def next_masonry_column(items, columns=COLUMNS, gutter=GUTTER):
    column_heights = [0] * columns
    for item in items:
        column = item.get("column")
        if not isinstance(column, int) or not 0 <= column < columns:
            column = min(range(columns), key=column_heights.__getitem__)
        height = item.get("height", item.get("data", 0))
        if not isinstance(height, (int, float)):
            height = 0
        column_heights[column] += height + (gutter if column_heights[column] else 0)
    return min(range(columns), key=column_heights.__getitem__)


def persist_masonry_columns(items, layout_items):
    columns = {item["key"]: item["column"] for item in layout_items or []}
    changed = False
    updated_items = []
    for item in items or []:
        column = columns.get(item.get("key"))
        if column is None or item.get("column") == column:
            updated_items.append(item)
            continue
        updated_items.append({**item, "column": column})
        changed = True
    return updated_items, changed


def add_dynamic_item(item_data):
    if len(item_data) >= MAX_ITEMS:
        return item_data, False

    key = max((item["key"] for item in item_data), default=-1) + 1
    height = 50 + (key * 37) % 100
    column = next_masonry_column(item_data)
    return [
        *item_data,
        {
            "key": key,
            "column": column,
            "height": height,
        },
    ], True


@app.callback(
    Output("masonry-dynamic-store", "data"),
    Output("masonry-dynamic-message", "children"),
    Input("masonry-add-item", "n_clicks"),
    Input({"type": "masonry-remove-item", "index": ALL}, "n_clicks"),
    Input("masonry-dynamic", "layoutData"),
    State("masonry-dynamic-store", "data"),
    State("usage-preferences", "data"),
    prevent_initial_call=True,
)
def update_masonry_items(add_clicks, remove_clicks, layout_items, item_data, preferences):
    item_data = item_data or []

    if ctx.triggered_id == "masonry-dynamic":
        updated_items, changed = persist_masonry_columns(item_data, layout_items)
        return (updated_items if changed else no_update), no_update

    if ctx.triggered_id == "masonry-add-item":
        updated_items, added = add_dynamic_item(item_data)
        if not added:
            return no_update, dac.Message(
                localize_component(LIMIT_MESSAGE, normalize_locale(preferences)),
                type="warning",
                key=f"masonry-limit-{add_clicks}",
            )
        return updated_items, no_update

    triggered_id = ctx.triggered_id
    if (
        isinstance(triggered_id, dict)
        and triggered_id.get("type") == "masonry-remove-item"
    ):
        remove_key = triggered_id["index"]
        return [item for item in item_data if item["key"] != remove_key], no_update

    return no_update, no_update


@app.callback(
    Output("masonry-dynamic", "items"),
    Input("masonry-dynamic-store", "data"),
)
def render_masonry_items(item_data):
    return render_dynamic_items(item_data)


"""

DEMOS = (
    DemoSpec(
        "masonry-basic",
        "masonry",
        "基础用法",
        "通过 columns 设置列数，gutter 设置间距",
        basic,
        javascript=MASONRY_JS,
        wide=True,
    ),
    DemoSpec(
        "masonry-responsive",
        "masonry",
        "响应式",
        "按断点设置列数和间距",
        responsive,
        javascript=MASONRY_JS,
        wide=True,
    ),
    DemoSpec(
        "masonry-image",
        "masonry",
        "图片",
        "图片加载后动态调整项目位置",
        images,
        javascript=MASONRY_JS,
        wide=True,
    ),
    DemoSpec(
        "masonry-dynamic",
        "masonry",
        "动态更新",
        "通过 Dash 回调增删项目，并持久化项目和列位置",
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
        javascript=MASONRY_JS,
        wide=True,
    ),
)
