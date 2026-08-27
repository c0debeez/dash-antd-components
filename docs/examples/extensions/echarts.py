from __future__ import annotations

import json

from dash import Input, Output

import dash_antd_components as dac

from ..spec import DemoSpec

MONTHS = ["一月", "二月", "三月", "四月", "五月", "六月"]
SALES = [38, 52, 61, 45, 72, 68]
TARGETS = [42, 48, 58, 54, 66, 70]

MARKET_DATES = [
    "07/01",
    "07/02",
    "07/03",
    "07/05",
    "07/08",
    "07/09",
    "07/10",
    "07/11",
    "07/12",
    "07/15",
    "07/16",
    "07/17",
    "07/18",
    "07/19",
    "07/22",
    "07/23",
    "07/24",
    "07/25",
    "07/26",
    "07/29",
    "07/30",
    "07/31",
]
MARKET_PRICES = [
    5475.09,
    5509.01,
    5537.02,
    5567.19,
    5572.85,
    5576.98,
    5633.91,
    5584.54,
    5615.35,
    5631.22,
    5667.20,
    5588.27,
    5544.59,
    5505.00,
    5564.41,
    5555.74,
    5427.13,
    5399.22,
    5459.10,
    5463.54,
    5436.44,
    5522.30,
]
MARKET_VOLUMES = [
    35.0,
    33.2,
    21.7,
    28.1,
    31.8,
    29.4,
    36.0,
    40.2,
    32.8,
    29.1,
    34.5,
    42.1,
    39.8,
    45.0,
    32.4,
    31.9,
    49.7,
    43.8,
    35.1,
    33.6,
    37.9,
    45.4,
]

SCATTER_DATA = [
    {"name": "Alpha", "value": [12, 28]},
    {"name": "Beta", "value": [19, 43]},
    {"name": "Gamma", "value": [31, 35]},
    {"name": "Delta", "value": [42, 58]},
    {"name": "Epsilon", "value": [53, 47]},
    {"name": "Zeta", "value": [64, 66]},
]


def _bar_options(sales=None):
    return {
        "backgroundColor": "transparent",
        "tooltip": {"trigger": "axis"},
        "legend": {"data": ["销售额", "目标"], "bottom": 0},
        "grid": {"left": 48, "right": 24, "top": 48, "bottom": 72, "containLabel": True},
        "xAxis": {"type": "category", "data": MONTHS},
        "yAxis": {"type": "value", "name": "金额"},
        "series": [
            {"name": "销售额", "type": "bar", "data": sales or SALES, "itemStyle": {"color": "#1677ff"}},
            {"name": "目标", "type": "line", "smooth": True, "data": TARGETS},
        ],
    }


def basic():
    return dac.ECharts(options=_bar_options(), responsive=True, style={"height": 360})


def _bloomberg_options():
    volume_data = [
        {
            "value": volume,
            "itemStyle": {"color": "#00c853" if index == 0 or price >= MARKET_PRICES[index - 1] else "#ff3d57"},
        }
        for index, (price, volume) in enumerate(zip(MARKET_PRICES, MARKET_VOLUMES, strict=True))
    ]
    return {
        "backgroundColor": "#050505",
        "animation": False,
        "textStyle": {"fontFamily": "IBM Plex Mono, Consolas, monospace", "color": "#d9d9d9"},
        "title": {
            "text": "SPX Index",
            "subtext": "S&P 500 · 1M",
            "left": 20,
            "top": 14,
            "textStyle": {"color": "#ffb000", "fontSize": 20, "fontWeight": 700},
            "subtextStyle": {"color": "#8c8c8c", "fontSize": 11},
        },
        "graphic": [
            {
                "type": "group",
                "right": 24,
                "top": 16,
                "children": [
                    {
                        "type": "text",
                        "style": {
                            "text": f"{MARKET_PRICES[-1]:,.2f}",
                            "fill": "#ffb000",
                            "font": "700 24px IBM Plex Mono, Consolas, monospace",
                            "textAlign": "right",
                        },
                    },
                    {
                        "type": "text",
                        "top": 31,
                        "style": {
                            "text": "+85.86  +1.58%",
                            "fill": "#00c853",
                            "font": "600 12px IBM Plex Mono, Consolas, monospace",
                            "textAlign": "right",
                        },
                    },
                ],
            }
        ],
        "axisPointer": {
            "link": [{"xAxisIndex": "all"}],
            "lineStyle": {"color": "#ffb000", "type": "dashed"},
            "label": {"backgroundColor": "#ffb000", "color": "#050505", "fontWeight": 700},
        },
        "tooltip": {
            "trigger": "axis",
            "axisPointer": {"type": "cross"},
            "backgroundColor": "rgba(5, 5, 5, 0.96)",
            "borderColor": "#ffb000",
            "borderWidth": 1,
            "textStyle": {"color": "#f5f5f5", "fontFamily": "IBM Plex Mono, Consolas, monospace"},
        },
        "grid": [
            {"left": 24, "right": 74, "top": 92, "height": "55%", "containLabel": True},
            {"left": 24, "right": 74, "top": "76%", "height": "13%", "containLabel": True},
        ],
        "xAxis": [
            {
                "type": "category",
                "data": MARKET_DATES,
                "boundaryGap": False,
                "axisLine": {"lineStyle": {"color": "#444"}},
                "axisTick": {"show": False},
                "axisLabel": {"show": False},
                "splitLine": {"show": False},
                "axisPointer": {"label": {"show": False}},
            },
            {
                "type": "category",
                "gridIndex": 1,
                "data": MARKET_DATES,
                "boundaryGap": True,
                "axisLine": {"lineStyle": {"color": "#555"}},
                "axisTick": {"show": False},
                "axisLabel": {"color": "#a6a6a6", "fontSize": 10, "interval": 3, "margin": 10},
                "splitLine": {"show": False},
            },
        ],
        "yAxis": [
            {
                "type": "value",
                "scale": True,
                "position": "right",
                "splitNumber": 5,
                "axisLine": {"show": True, "lineStyle": {"color": "#444"}},
                "axisTick": {"show": False},
                "axisLabel": {"color": "#ffb000", "fontSize": 10, "margin": 12},
                "splitLine": {"lineStyle": {"color": "#262626", "type": "dashed"}},
            },
            {
                "type": "value",
                "gridIndex": 1,
                "scale": True,
                "position": "right",
                "splitNumber": 2,
                "axisLine": {"show": True, "lineStyle": {"color": "#444"}},
                "axisTick": {"show": False},
                "axisLabel": {"color": "#8c8c8c", "fontSize": 9, "formatter": "{value}M"},
                "splitLine": {"show": False},
            },
        ],
        "dataZoom": [{"type": "inside", "xAxisIndex": [0, 1], "start": 0, "end": 100}],
        "series": [
            {
                "name": "SPX",
                "type": "line",
                "data": MARKET_PRICES,
                "showSymbol": False,
                "lineStyle": {"color": "#ffb000", "width": 2},
                "itemStyle": {"color": "#ffb000"},
                "areaStyle": {
                    "color": {
                        "type": "linear",
                        "x": 0,
                        "y": 0,
                        "x2": 0,
                        "y2": 1,
                        "colorStops": [
                            {"offset": 0, "color": "rgba(255, 176, 0, 0.28)"},
                            {"offset": 1, "color": "rgba(255, 176, 0, 0.01)"},
                        ],
                    }
                },
                "markLine": {
                    "symbol": "none",
                    "silent": True,
                    "lineStyle": {"color": "#737373", "type": "dotted"},
                    "label": {"color": "#bfbfbf", "formatter": "PREV 5436.44", "position": "insideEndTop"},
                    "data": [{"yAxis": 5436.44}],
                },
            },
            {
                "name": "Volume",
                "type": "bar",
                "xAxisIndex": 1,
                "yAxisIndex": 1,
                "data": volume_data,
                "barWidth": "58%",
            },
        ],
    }


def bloomberg_style():
    return dac.ECharts(options=_bloomberg_options(), responsive=True, style={"height": 520})


def dynamic_options():
    return dac.Flex(
        [
            dac.Button("更新数据", id="echarts-update-trigger", type="primary"),
            dac.ECharts(id="echarts-dynamic", options=_bar_options(), responsive=True, style={"height": 350}),
        ],
        vertical=True,
        gap="medium",
    )


DYNAMIC_CALLBACK = """@app.callback(
    Output("echarts-dynamic", "options"),
    inputs=dict(n_clicks=Input("echarts-update-trigger", "n_clicks")),
    prevent_initial_call=True,
)
def update_echarts(n_clicks):
    offset = (n_clicks % 4) * 6
    return _bar_options([value + offset for value in SALES])
"""


def events():
    return dac.Flex(
        [
            dac.ECharts(
                id="echarts-events",
                options={
                    "backgroundColor": "transparent",
                    "tooltip": {"trigger": "item"},
                    "grid": {"left": 48, "right": 36, "top": 48, "bottom": 72},
                    "toolbox": {
                        "feature": {
                            "brush": {"type": ["rect", "polygon", "clear"]},
                            "dataZoom": {},
                        }
                    },
                    "brush": {"toolbox": ["rect", "polygon", "clear"], "xAxisIndex": "all", "yAxisIndex": "all"},
                    "dataZoom": [{"type": "inside"}, {"type": "slider", "height": 20}],
                    "xAxis": {"type": "value", "name": "横坐标"},
                    "yAxis": {"type": "value", "name": "纵坐标"},
                    "series": [{"name": "样本", "type": "scatter", "symbolSize": 14, "data": SCATTER_DATA}],
                },
                clear_on_unhover=True,
                responsive=True,
                style={"height": 420},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "点击、悬停、画刷选择或缩放图表",
                            id="echarts-events-output",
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


EVENT_CALLBACK = """@app.callback(
    Output("echarts-events-output", "code"),
    inputs=dict(
        click_data=Input("echarts-events", "clickData"),
        hover_data=Input("echarts-events", "hoverData"),
        selected_data=Input("echarts-events", "selectedData"),
        relayout_data=Input("echarts-events", "relayoutData"),
    ),
)
def show_echarts_events(click_data, hover_data, selected_data, relayout_data):
    return json.dumps(
        {
            "clickData": click_data,
            "hoverData": hover_data,
            "selectedData": selected_data,
            "relayoutData": relayout_data,
        },
        ensure_ascii=False,
        indent=2,
    )
"""


def function_props():
    return dac.ECharts(
        options={
            **_bar_options(),
            "tooltip": {
                "trigger": "axis",
                "formatter": {
                    "function": "echarts.axisTooltip",
                    "options": {"unit": "万元"},
                },
            },
        },
        responsive=True,
        style={"height": 360},
    )


ECHARTS_FUNCTIONS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.echarts = dacfuncs.echarts || {};

dacfuncs.echarts.axisTooltip = function (params, ticket, callback, options) {
    if (!Array.isArray(params) || params.length === 0) return "";
    const rows = params.map(function (item) {
        return item.marker + " " + item.seriesName + ": " + item.value + " " + options.unit;
    });
    return [params[0].axisValueLabel].concat(rows).join("<br>");
};
"""


DEMOS = (
    DemoSpec("echarts-basic", "echarts", "基础使用", "使用 options 声明柱形图与折线图。", basic, wide=True),
    DemoSpec(
        "echarts-bloomberg",
        "echarts",
        "彭博终端风格",
        "使用双网格、联动十字轴和成交量配色构建紧凑的金融行情图。",
        bloomberg_style,
        wide=True,
    ),
    DemoSpec(
        "echarts-dynamic",
        "echarts",
        "动态更新",
        "通过 Dash 回调更新 options，ECharts 使用 setOption 平滑合并数据。",
        dynamic_options,
        wide=True,
        python_callback=DYNAMIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "echarts-events",
        "echarts",
        "交互事件",
        "获取点击、悬停、画刷选择、数据缩放和容器尺寸变化事件。点击绘图区空白位置可清空 clickData。",
        events,
        wide=True,
        python_callback=EVENT_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "echarts-function-props",
        "echarts",
        "Function Props",
        "在 options 内使用 dashAntdFunctions 自定义提示框格式。",
        function_props,
        wide=True,
        javascript=ECHARTS_FUNCTIONS,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("echarts-dynamic", "options"),
        Input("echarts-update-trigger", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_echarts(n_clicks):
        offset = (n_clicks % 4) * 6
        return _bar_options([value + offset for value in SALES])

    @app.callback(
        Output("echarts-events-output", "code"),
        inputs={
            "click_data": Input("echarts-events", "clickData"),
            "hover_data": Input("echarts-events", "hoverData"),
            "selected_data": Input("echarts-events", "selectedData"),
            "relayout_data": Input("echarts-events", "relayoutData"),
        },
    )
    def show_echarts_events(click_data, hover_data, selected_data, relayout_data):
        return json.dumps(
            {
                "clickData": click_data,
                "hoverData": hover_data,
                "selectedData": selected_data,
                "relayoutData": relayout_data,
            },
            ensure_ascii=False,
            indent=2,
        )
