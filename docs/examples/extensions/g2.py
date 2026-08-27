from __future__ import annotations

import json
import math

from dash import Input, Output, Patch, dcc

import dash_antd_components as dac

from ..spec import DemoSpec

SALES_DATA = [
    {"category": "Jan", "value": 38},
    {"category": "Feb", "value": 52},
    {"category": "Mar", "value": 61},
    {"category": "Apr", "value": 45},
    {"category": "May", "value": 72},
]


def _normal_density(value, mean=0, standard_deviation=1):
    return 1 / (standard_deviation * math.sqrt(2 * math.pi)) * math.exp(-((value - mean) ** 2) / (2 * standard_deviation**2))


NORMAL_DISTRIBUTION_DATA = [
    {
        "value": round((position - 50) / 20, 2),
        "position": position,
        "density": round(_normal_density((position - 50) / 20), 5),
    }
    for position in range(101)
]

SALARY_VALUE = 0.85
SALARY_MARKER = [
    {
        "position": round(20 * SALARY_VALUE + 50),
        "density": round(_normal_density(SALARY_VALUE), 5),
        "label": "薪资位置",
    }
]

SCATTER_DATA = [
    {"name": "Alpha", "x": 12, "y": 28, "group": "A"},
    {"name": "Beta", "x": 19, "y": 43, "group": "A"},
    {"name": "Gamma", "x": 31, "y": 35, "group": "B"},
    {"name": "Delta", "x": 42, "y": 58, "group": "B"},
    {"name": "Epsilon", "x": 53, "y": 47, "group": "C"},
]

LINKED_DATA = [
    {
        "category": "Jan",
        "sales": 38,
        "trend": [
            {"week": "第 1 周", "sales": 7},
            {"week": "第 2 周", "sales": 9},
            {"week": "第 3 周", "sales": 10},
            {"week": "第 4 周", "sales": 12},
        ],
    },
    {
        "category": "Feb",
        "sales": 52,
        "trend": [
            {"week": "第 1 周", "sales": 11},
            {"week": "第 2 周", "sales": 12},
            {"week": "第 3 周", "sales": 13},
            {"week": "第 4 周", "sales": 16},
        ],
    },
    {
        "category": "Mar",
        "sales": 61,
        "trend": [
            {"week": "第 1 周", "sales": 13},
            {"week": "第 2 周", "sales": 14},
            {"week": "第 3 周", "sales": 16},
            {"week": "第 4 周", "sales": 18},
        ],
    },
    {
        "category": "Apr",
        "sales": 45,
        "trend": [
            {"week": "第 1 周", "sales": 12},
            {"week": "第 2 周", "sales": 10},
            {"week": "第 3 周", "sales": 11},
            {"week": "第 4 周", "sales": 12},
        ],
    },
    {
        "category": "May",
        "sales": 72,
        "trend": [
            {"week": "第 1 周", "sales": 14},
            {"week": "第 2 周", "sales": 17},
            {"week": "第 3 周", "sales": 19},
            {"week": "第 4 周", "sales": 22},
        ],
    },
]


def basic():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "basic"},
        options={
            "type": "interval",
            "data": SALES_DATA,
            "encode": {"x": "category", "y": "value", "color": "category"},
            "axis": {"y": {"title": "Sales"}},
        },
        style={"height": 360},
    )


def big_data_display():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "normal"},
        options={
            "type": "view",
            "data": NORMAL_DISTRIBUTION_DATA,
            "scale": {
                "x": {"domain": [0, 100]},
                "y": {"domainMin": 0},
            },
            "axis": {
                "x": {"title": "映射位置"},
                "y": {"title": "概率密度"},
            },
            "children": [
                {
                    "type": "area",
                    "encode": {"x": "position", "y": "density", "shape": "smooth"},
                    "style": {"fill": "#722ed1", "fillOpacity": 0.22},
                    "animate": {"enter": {"type": "waveIn", "duration": 1000}},
                    "tooltip": {
                        "title": False,
                        "items": [
                            {"field": "value", "name": "输入值"},
                            {"field": "position", "name": "映射位置"},
                            {"field": "density", "name": "概率密度"},
                        ],
                    },
                },
                {
                    "type": "line",
                    "encode": {"x": "position", "y": "density", "shape": "smooth"},
                    "style": {"stroke": "#1677ff", "lineWidth": 3},
                    "animate": {"enter": {"type": "waveIn", "duration": 1000}},
                    "tooltip": False,
                },
                {
                    "type": "lineX",
                    "data": SALARY_MARKER,
                    "encode": {"x": "position"},
                    "style": {"stroke": "#fa8c16", "lineDash": [4, 4], "lineWidth": 2},
                    "tooltip": False,
                },
                {
                    "type": "point",
                    "data": SALARY_MARKER,
                    "encode": {"x": "position", "y": "density", "size": 8},
                    "style": {"fill": "#fa8c16", "stroke": "#ffffff", "lineWidth": 2},
                    "labels": [
                        {
                            "text": "label",
                            "position": "right",
                            "dx": 8,
                            "dy": -12,
                            "textAlign": "left",
                            "fontWeight": 600,
                        }
                    ],
                    "tooltip": {
                        "title": False,
                        "items": [
                            {"field": "label", "name": "标注"},
                            {"field": "position", "name": "映射位置"},
                            {"field": "density", "name": "概率密度"},
                        ],
                    },
                },
            ],
        },
        responsive=True,
        style={"height": 280, "width": "100%", "maxWidth": 720, "margin": "0 auto"},
    )


def dynamic_figure():
    return dac.Flex(
        [
            dac.Button("更新数据", id="g2-update-trigger", type="primary"),
            dac.G2(
                id={"type": "g2-theme-chart", "index": "dynamic"},
                options={
                    "type": "line",
                    "data": SALES_DATA,
                    "encode": {"x": "category", "y": "value"},
                    "scale": {"y": {"domainMin": 0}},
                },
                responsive=True,
                style={"height": 320},
            ),
        ],
        vertical=True,
        gap="medium",
    )


DYNAMIC_CALLBACK = """@app.callback(
    Output({"type": "g2-theme-chart", "index": "dynamic"}, "options"),
    Input("g2-update-trigger", "n_clicks"),
    prevent_initial_call=True,
)
def update_g2(n_clicks):
    factor = 1 + (n_clicks % 3) * 0.2
    return {
        "type": "line",
        "data": [
            {**item, "value": round(item["value"] * factor, 1)}
            for item in SALES_DATA
        ],
        "encode": {"x": "category", "y": "value"},
        "scale": {"y": {"domainMin": 0}},
        "style": {"lineWidth": 3},
    }
"""


def realtime_update():
    return dac.Flex(
        [
            dac.G2(
                id={"type": "g2-theme-chart", "index": "realtime"},
                options=_realtime_options(0),
                responsive=True,
                style={"height": 320},
            ),
            dcc.Interval(id="g2-realtime-timer", interval=1000),
        ],
        vertical=True,
        gap="medium",
    )


def _realtime_data(n_intervals):
    current = int(n_intervals or 0)
    return [
        {
            "position": slot,
            "load": round(
                52 + 18 * math.sin((current + slot) / 4.5) + 8 * math.sin((current + slot) / 1.8),
                1,
            ),
        }
        for slot in range(12)
    ]


def _realtime_options(n_intervals):
    return {
        "type": "line",
        "data": _realtime_data(n_intervals),
        "encode": {
            "x": "position",
            "y": "load",
            "key": "realtime-load",
            "shape": "smooth",
            "updateDuration": 1000,
            "updateEasing": "linear",
        },
        "scale": {
            "x": {"domain": [0, 11], "nice": False},
            "y": {"domain": [0, 100], "nice": False},
        },
        "axis": {
            "x": {"title": "采样位置"},
            "y": {"title": "负载 (%)"},
        },
        "style": {"stroke": "#1677ff", "lineWidth": 3},
    }


REALTIME_CALLBACK = """from dash import Patch


@app.callback(
    Output({"type": "g2-theme-chart", "index": "realtime"}, "options"),
    Input("g2-realtime-timer", "n_intervals"),
)
def update_realtime_chart(n_intervals):
    patched_options = Patch()
    patched_options["data"] = _realtime_data(n_intervals)
    return patched_options
"""


def events():
    return dac.Flex(
        [
            dac.G2(
                id={"type": "g2-theme-chart", "index": "events"},
                options={
                    "type": "point",
                    "data": SCATTER_DATA,
                    "encode": {"x": "x", "y": "y", "color": "group", "shape": "point"},
                    "style": {"r": 8, "cursor": "pointer"},
                    "interaction": {
                        "elementSelect": {"single": True},
                        "brushHighlight": True,
                    },
                },
                clear_on_unhover=True,
                style={"height": 360},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "点击、悬停或拖拽选择数据点", id="g2-events-output", language="json", theme="system"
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


EVENT_CALLBACK = """@app.callback(
    Output("g2-events-output", "code"),
    Input({"type": "g2-theme-chart", "index": "events"}, "clickData"),
    Input({"type": "g2-theme-chart", "index": "events"}, "hoverData"),
    Input({"type": "g2-theme-chart", "index": "events"}, "selectedData"),
)
def show_chart_events(click_data, hover_data, selected_data):
    return json.dumps(
        {
            "clickData": click_data,
            "hoverData": hover_data,
            "selectedData": selected_data,
        },
        ensure_ascii=False,
        indent=2,
    )
"""


def _linked_detail_options(datum=None):
    return {
        "type": "area",
        "data": datum.get("trend", []) if datum else [],
        "encode": {"x": "week", "y": "sales", "shape": "smooth"},
        "scale": {"y": {"domainMin": 0}},
        "axis": {
            "x": {"title": "周次"},
            "y": {"title": "销售额"},
        },
        "style": {"fill": "#36cfc9", "fillOpacity": 0.35, "lineWidth": 3},
    }


def linked_charts():
    return dac.Flex(
        [
            dac.G2(
                id={"type": "g2-theme-chart", "index": "linked-source"},
                options={
                    "type": "interval",
                    "data": LINKED_DATA,
                    "encode": {"x": "category", "y": "sales", "color": "category"},
                    "scale": {"y": {"domainMin": 0}},
                    "axis": {"y": {"title": "月销售额"}},
                    "interaction": {"elementSelect": {"single": True}},
                },
                style={"height": 320, "flex": "1 1 360px", "minWidth": 0},
            ),
            dac.G2(
                id={"type": "g2-theme-chart", "index": "linked-detail"},
                options=_linked_detail_options(LINKED_DATA[0]),
                style={"height": 320, "flex": "1 1 360px", "minWidth": 0},
            ),
        ],
        gap="large",
        wrap=True,
    )


LINKED_CALLBACK = '''app.clientside_callback(
    """
    function (clickData) {
        const datum = clickData && clickData.data;
        return {
            type: "area",
            data: datum && Array.isArray(datum.trend) ? datum.trend : [],
            encode: {x: "week", y: "sales", shape: "smooth"},
            scale: {y: {domainMin: 0}},
            axis: {
                x: {title: "周次"},
                y: {title: "销售额"},
            },
            style: {fill: "#36cfc9", fillOpacity: 0.35, lineWidth: 3},
        };
    }
    """,
    Output({"type": "g2-theme-chart", "index": "linked-detail"}, "options"),
    Input({"type": "g2-theme-chart", "index": "linked-source"}, "clickData"),
    prevent_initial_call=True,
)
'''


def function_props():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "function-props"},
        options={
            "type": "interval",
            "data": SALES_DATA,
            "encode": {"x": "category", "y": "value"},
            "tooltip": {
                "items": [
                    {
                        "field": "value",
                        "name": "Sales",
                        "valueFormatter": {
                            "function": "g2.formatCurrency",
                            "options": {"currency": "USD"},
                        },
                    }
                ]
            },
        },
        style={"height": 340},
    )


G2_FUNCTIONS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.g2 = dacfuncs.g2 || {};

dacfuncs.g2.formatCurrency = function (value, options) {
    return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: options.currency,
        maximumFractionDigits: 0,
    }).format(value);
};
"""

DEMOS = (
    DemoSpec(
        "g2-basic",
        "g2",
        "基础使用",
        "使用 G2 Spec 声明柱状图。",
        basic,
        wide=True,
        source="dash",
    ),
    DemoSpec(
        "g2-big-data-display",
        "g2",
        "正态分布",
        "展示正态分布面积曲线与薪资位置标注。",
        big_data_display,
        wide=True,
    ),
    DemoSpec(
        "g2-dynamic",
        "g2",
        "响应式与动态更新",
        "通过 Dash 回调替换 options，并让图表跟随容器尺寸。",
        dynamic_figure,
        wide=True,
        python_callback=DYNAMIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "g2-realtime",
        "g2",
        "实时图表更新",
        "使用 Dash Patch 仅更新 options.data，在固定 X、Y 轴范围内平滑更新折线。",
        realtime_update,
        wide=True,
        python_callback=REALTIME_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "g2-events",
        "g2",
        "图表交互事件与画刷选择",
        "在同一散点图中获取点击、悬停、单点选择和画刷选择事件。",
        events,
        wide=True,
        python_callback=EVENT_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "g2-linked",
        "g2",
        "图表联动",
        "使用 clickData 将月销售柱图联动为周销售面积图，并在浏览器控制台输出事件 JSON。",
        linked_charts,
        wide=True,
        python_callback=LINKED_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "g2-function-props",
        "g2",
        "Function Props",
        "在 G2 Spec 内使用 dashAntdFunctions 格式化提示内容。",
        function_props,
        wide=True,
        javascript=G2_FUNCTIONS,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output({"type": "g2-theme-chart", "index": "dynamic"}, "options"),
        Input("g2-update-trigger", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_g2(n_clicks):
        factor = 1 + (n_clicks % 3) * 0.2
        return {
            "type": "line",
            "data": [{**item, "value": round(item["value"] * factor, 1)} for item in SALES_DATA],
            "encode": {"x": "category", "y": "value"},
            "scale": {"y": {"domainMin": 0}},
            "style": {"lineWidth": 3},
        }

    @app.callback(
        Output({"type": "g2-theme-chart", "index": "realtime"}, "options"),
        Input("g2-realtime-timer", "n_intervals"),
    )
    def update_realtime_chart(n_intervals):
        patched_options = Patch()
        patched_options["data"] = _realtime_data(n_intervals)
        return patched_options

    @app.callback(
        Output("g2-events-output", "code"),
        inputs={
            "click_data": Input({"type": "g2-theme-chart", "index": "events"}, "clickData"),
            "hover_data": Input({"type": "g2-theme-chart", "index": "events"}, "hoverData"),
            "selected_data": Input({"type": "g2-theme-chart", "index": "events"}, "selectedData"),
        },
    )
    def show_chart_events(click_data, hover_data, selected_data):
        return json.dumps(
            {"clickData": click_data, "hoverData": hover_data, "selectedData": selected_data},
            ensure_ascii=False,
            indent=2,
        )

    app.clientside_callback(
        """
        function (clickData) {
            const datum = clickData && clickData.data;
            return {
                type: "area",
                data: datum && Array.isArray(datum.trend) ? datum.trend : [],
                encode: {x: "week", y: "sales", shape: "smooth"},
                scale: {y: {domainMin: 0}},
                axis: {
                    x: {title: "周次"},
                    y: {title: "销售额"},
                },
                style: {fill: "#36cfc9", fillOpacity: 0.35, lineWidth: 3},
            };
        }
        """,
        Output({"type": "g2-theme-chart", "index": "linked-detail"}, "options"),
        Input({"type": "g2-theme-chart", "index": "linked-source"}, "clickData"),
        prevent_initial_call=True,
    )
