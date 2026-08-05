from __future__ import annotations

import json
import math

from dash import Input, Output, State, dcc

import dash_antd_components as dac

from ..spec import DemoSpec

SALES_DATA = [
    {"category": "Jan", "value": 38},
    {"category": "Feb", "value": 52},
    {"category": "Mar", "value": 61},
    {"category": "Apr", "value": 45},
    {"category": "May", "value": 72},
]

SCATTER_DATA = [
    {"name": "Alpha", "x": 12, "y": 28, "group": "A"},
    {"name": "Beta", "x": 19, "y": 43, "group": "A"},
    {"name": "Gamma", "x": 31, "y": 35, "group": "B"},
    {"name": "Delta", "x": 42, "y": 58, "group": "B"},
    {"name": "Epsilon", "x": 53, "y": 47, "group": "C"},
]

LINKED_DATA = [
    {"category": "Jan", "sales": 38, "target": 42, "profit": 12},
    {"category": "Feb", "sales": 52, "target": 48, "profit": 18},
    {"category": "Mar", "sales": 61, "target": 58, "profit": 23},
    {"category": "Apr", "sales": 45, "target": 54, "profit": 15},
    {"category": "May", "sales": 72, "target": 66, "profit": 29},
]

HISTOGRAM_DATA = [
    {"value": value}
    for value in [
        12,
        15,
        17,
        18,
        18,
        19,
        21,
        22,
        22,
        23,
        24,
        25,
        25,
        26,
        27,
        28,
        29,
        30,
        31,
        31,
        32,
        33,
        34,
        35,
        36,
        38,
        39,
        41,
        43,
        46,
    ]
]

PIE_DATA = [
    {"category": "Direct", "value": 27},
    {"category": "Search", "value": 25},
    {"category": "Referral", "value": 18},
    {"category": "Social", "value": 15},
    {"category": "Other", "value": 15},
]

TREE_MAP_DATA = {
    "name": "Products",
    "children": [
        {
            "name": "Hardware",
            "children": [
                {"name": "Laptop", "value": 180},
                {"name": "Phone", "value": 150},
                {"name": "Tablet", "value": 70},
            ],
        },
        {
            "name": "Software",
            "children": [
                {"name": "SaaS", "value": 160},
                {"name": "Desktop", "value": 90},
            ],
        },
        {
            "name": "Services",
            "children": [
                {"name": "Support", "value": 110},
                {"name": "Training", "value": 65},
            ],
        },
    ],
}

MIRROR_DATA = [
    {"age": "0–17", "value": -18, "group": "Male"},
    {"age": "0–17", "value": 17, "group": "Female"},
    {"age": "18–34", "value": -32, "group": "Male"},
    {"age": "18–34", "value": 30, "group": "Female"},
    {"age": "35–54", "value": -28, "group": "Male"},
    {"age": "35–54", "value": 29, "group": "Female"},
    {"age": "55+", "value": -14, "group": "Male"},
    {"age": "55+", "value": 16, "group": "Female"},
]

STOCK_DATA = [
    {"date": "Mon", "open": 102, "high": 109, "low": 99, "close": 107, "trend": "Up"},
    {"date": "Tue", "open": 107, "high": 111, "low": 103, "close": 105, "trend": "Down"},
    {"date": "Wed", "open": 105, "high": 114, "low": 104, "close": 112, "trend": "Up"},
    {"date": "Thu", "open": 112, "high": 116, "low": 106, "close": 108, "trend": "Down"},
    {"date": "Fri", "open": 108, "high": 119, "low": 107, "close": 117, "trend": "Up"},
]

LINK_NODES = [
    {"name": "Dash", "x": 0, "y": 2, "group": "Framework"},
    {"name": "React", "x": 1, "y": 3, "group": "Framework"},
    {"name": "Ant Design", "x": 2, "y": 2, "group": "Design"},
    {"name": "G2", "x": 3, "y": 3, "group": "Visualization"},
    {"name": "Python", "x": 4, "y": 2, "group": "Language"},
]

LINK_EDGES = [
    {"link": "Dash–React", "x": 0, "y": 2, "group": "Runtime"},
    {"link": "Dash–React", "x": 1, "y": 3, "group": "Runtime"},
    {"link": "React–Ant Design", "x": 1, "y": 3, "group": "UI"},
    {"link": "React–Ant Design", "x": 2, "y": 2, "group": "UI"},
    {"link": "Ant Design–G2", "x": 2, "y": 2, "group": "Chart"},
    {"link": "Ant Design–G2", "x": 3, "y": 3, "group": "Chart"},
    {"link": "G2–Python", "x": 3, "y": 3, "group": "Binding"},
    {"link": "G2–Python", "x": 4, "y": 2, "group": "Binding"},
    {"link": "Dash–Python", "x": 0, "y": 2, "group": "Binding"},
    {"link": "Dash–Python", "x": 4, "y": 2, "group": "Binding"},
]

BOX_DATA = [
    {"group": group, "value": center + offset}
    for group, center in (("A", 24), ("B", 32), ("C", 28))
    for offset in (-9, -6, -4, -3, -1, 0, 1, 2, 4, 6, 9)
]

WORD_CLOUD_DATA = [
    {"word": word, "count": count}
    for word, count in (
        ("Dash", 120),
        ("G2", 112),
        ("AntV", 104),
        ("React", 96),
        ("Python", 90),
        ("Chart", 84),
        ("Data", 78),
        ("Visual", 72),
        ("Design", 66),
        ("Insight", 58),
        ("Analytics", 52),
        ("Component", 46),
    )
]

SUNBURST_INNER_DATA = [
    {"category": "Product", "value": 55},
    {"category": "Market", "value": 30},
    {"category": "Service", "value": 15},
]

SUNBURST_OUTER_DATA = [
    {"category": "Web", "parent": "Product", "value": 30},
    {"category": "Mobile", "parent": "Product", "value": 25},
    {"category": "Domestic", "parent": "Market", "value": 18},
    {"category": "Global", "parent": "Market", "value": 12},
    {"category": "Support", "parent": "Service", "value": 9},
    {"category": "Training", "parent": "Service", "value": 6},
]

FUNNEL_DATA = [
    {"stage": "Visit", "value": 5000},
    {"stage": "Register", "value": 3200},
    {"stage": "Activate", "value": 2100},
    {"stage": "Purchase", "value": 900},
]

BULLET_DATA = [
    {"metric": "Revenue", "range": 100, "actual": 78, "target": 85},
    {"metric": "Retention", "range": 100, "actual": 88, "target": 82},
    {"metric": "Quality", "range": 100, "actual": 72, "target": 90},
]

VIOLIN_DATA = [
    {"group": group, "value": center + ((index * 7) % 19) - 9 + (index % 3) * 0.4}
    for group, center in (("A", 24), ("B", 32), ("C", 28))
    for index in range(36)
]

HEATMAP_DATA = [
    {"weekday": weekday, "period": period, "value": (day_index * 17 + period_index * 23 + 19) % 100}
    for day_index, weekday in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"))
    for period_index, period in enumerate(("Morning", "Noon", "Evening", "Night"))
]

VENN_DATA = [
    {"sets": ["Dash"], "size": 28, "label": "Dash"},
    {"sets": ["React"], "size": 24, "label": "React"},
    {"sets": ["G2"], "size": 20, "label": "G2"},
    {"sets": ["Dash", "React"], "size": 10, "label": "UI"},
    {"sets": ["React", "G2"], "size": 8, "label": "Visual"},
    {"sets": ["Dash", "G2"], "size": 6, "label": "Data"},
    {"sets": ["Dash", "React", "G2"], "size": 3, "label": "App"},
]

SPARKLINE_DATA = [
    264,
    417,
    438,
    887,
    309,
    397,
    550,
    575,
    563,
    430,
    525,
    592,
    492,
    467,
    513,
    546,
    983,
    340,
    539,
    243,
    226,
    192,
]

HELIX_DATA = [
    {
        "time": f"{hour}h",
        "group": group,
        "logFPKM": round(
            2.15 + 0.32 * math.sin((hour + (0 if group == "WT" else 5)) / 9) + (0 if group == "WT" else 0.24),
            15,
        ),
    }
    for hour in range(72)
    for group in ("WT", "KO")
]

CHART_GALLERY_GROUPS = {
    "basic": {
        "label": "基础趋势",
        "charts": (
            ("bar", "条形图"),
            ("line", "折线图"),
            ("scatter", "散点图"),
            ("area", "面积图"),
            ("histogram", "直方图"),
        ),
    },
    "comparison": {
        "label": "对比构成",
        "charts": (
            ("treemap", "色块图"),
            ("pie", "饼图"),
            ("rose", "玫瑰图"),
            ("mirror", "镜像图"),
            ("stock", "股票图"),
        ),
    },
    "statistics": {
        "label": "统计分布",
        "charts": (
            ("boxplot", "箱线图"),
            ("violin", "小提琴图"),
            ("heatmap", "热力图"),
        ),
    },
    "relation": {
        "label": "关系层级",
        "charts": (
            ("link", "连接图"),
            ("word-cloud", "词云图"),
            ("sunburst", "旭日图"),
            ("venn", "韦恩图"),
        ),
    },
    "special": {
        "label": "特殊图表",
        "charts": (
            ("funnel", "漏斗图"),
            ("bullet", "子弹图"),
            ("sparkline", "迷你图"),
            ("helix", "螺旋图"),
        ),
    },
}

CHART_GALLERY_LABELS_EN = {
    "基础趋势": "Basic Trends",
    "条形图": "Bar",
    "折线图": "Line",
    "散点图": "Scatter",
    "面积图": "Area",
    "直方图": "Histogram",
    "对比构成": "Comparison",
    "色块图": "Treemap",
    "饼图": "Pie",
    "玫瑰图": "Rose",
    "镜像图": "Mirror",
    "股票图": "Stock",
    "统计分布": "Statistics",
    "箱线图": "Boxplot",
    "小提琴图": "Violin",
    "热力图": "Heatmap",
    "关系层级": "Relations",
    "连接图": "Link",
    "词云图": "Word Cloud",
    "旭日图": "Sunburst",
    "韦恩图": "Venn",
    "特殊图表": "Special Charts",
    "漏斗图": "Funnel",
    "子弹图": "Bullet",
    "迷你图": "Sparkline",
    "螺旋图": "Helix",
}


def _gallery_options(group_key, preferences=None):
    group = CHART_GALLERY_GROUPS.get(group_key, CHART_GALLERY_GROUPS["basic"])
    english = isinstance(preferences, dict) and preferences.get("locale") == "en-us"
    options = [
        {"label": CHART_GALLERY_LABELS_EN.get(label, label) if english else label, "value": key} for key, label in group["charts"]
    ]
    return options


CHART_GALLERY_FIGURES = {
    "bar": {
        "type": "interval",
        "data": SALES_DATA,
        "encode": {"x": "category", "y": "value", "color": "category"},
        "coordinate": {"transform": [{"type": "transpose"}]},
        "axis": {"y": {"title": "Sales"}},
    },
    "line": {
        "type": "line",
        "data": SALES_DATA,
        "encode": {"x": "category", "y": "value", "shape": "smooth"},
        "style": {"lineWidth": 3},
    },
    "scatter": {
        "type": "point",
        "data": SCATTER_DATA,
        "encode": {"x": "x", "y": "y", "color": "group", "size": 8},
        "style": {"fillOpacity": 0.8},
    },
    "area": {
        "type": "view",
        "data": SALES_DATA,
        "children": [
            {
                "type": "area",
                "encode": {"x": "category", "y": "value"},
                "style": {"fill": "#1677ff", "fillOpacity": 0.28},
            },
            {
                "type": "line",
                "encode": {"x": "category", "y": "value"},
                "style": {"stroke": "#1677ff", "lineWidth": 3},
            },
        ],
    },
    "histogram": {
        "type": "rect",
        "data": HISTOGRAM_DATA,
        "encode": {"x": "value", "y": "count"},
        "transform": [{"type": "binX", "y": "count", "thresholds": 10}],
        "style": {"fill": "#5b8ff9", "fillOpacity": 0.85},
    },
    "treemap": {
        "type": "treemap",
        "data": {"value": TREE_MAP_DATA},
        "encode": {"value": "value"},
        "layout": {"tile": "treemapSquarify", "paddingInner": 3},
        "style": {"stroke": "#ffffff", "lineWidth": 1},
        "legend": False,
    },
    "pie": {
        "type": "interval",
        "data": PIE_DATA,
        "encode": {"y": "value", "color": "category"},
        "transform": [{"type": "stackY"}],
        "coordinate": {"type": "theta", "outerRadius": 0.82},
        "labels": [{"text": "category", "position": "outside", "connector": True}],
    },
    "rose": {
        "type": "interval",
        "data": PIE_DATA,
        "encode": {"x": "category", "y": "value", "color": "category"},
        "coordinate": {"type": "polar", "innerRadius": 0.12},
        "style": {"stroke": "#ffffff", "lineWidth": 1},
    },
    "mirror": {
        "type": "interval",
        "data": MIRROR_DATA,
        "encode": {"x": "age", "y": "value", "color": "group"},
        "coordinate": {"transform": [{"type": "transpose"}]},
        "transform": [{"type": "stackY"}],
        "scale": {"color": {"range": ["#5b8ff9", "#f6bd16"]}},
    },
    "stock": {
        "type": "view",
        "data": STOCK_DATA,
        "scale": {"color": {"domain": ["Down", "Up"], "range": ["#52c41a", "#f5222d"]}},
        "children": [
            {
                "type": "link",
                "encode": {"x": "date", "y": "low", "y1": "high", "color": "trend"},
            },
            {
                "type": "interval",
                "encode": {"x": "date", "y": "open", "y1": "close", "color": "trend"},
                "style": {"fillOpacity": 0.9},
            },
        ],
    },
    "link": {
        "type": "view",
        "axis": False,
        "legend": False,
        "children": [
            {
                "type": "line",
                "data": LINK_EDGES,
                "encode": {"x": "x", "y": "y", "series": "link", "color": "group", "shape": "smooth"},
                "style": {"strokeOpacity": 0.55, "lineWidth": 2},
            },
            {
                "type": "point",
                "data": LINK_NODES,
                "encode": {"x": "x", "y": "y", "color": "group", "size": 10},
            },
        ],
    },
    "boxplot": {
        "type": "boxplot",
        "data": BOX_DATA,
        "encode": {"x": "group", "y": "value", "color": "group"},
    },
    "word-cloud": {
        "type": "wordCloud",
        "data": WORD_CLOUD_DATA,
        "encode": {
            "text": "word",
            "color": "word",
            "fontSize": {"field": "count", "range": [14, 56]},
        },
        "layout": {"spiral": "archimedean", "padding": 3},
        "style": {"fontFamily": "Arial, sans-serif", "fontWeight": 600},
    },
    "sunburst": {
        "type": "spaceLayer",
        "children": [
            {
                "type": "interval",
                "data": SUNBURST_INNER_DATA,
                "encode": {"y": "value", "color": "category"},
                "transform": [{"type": "stackY"}],
                "coordinate": {"type": "theta", "innerRadius": 0.18, "outerRadius": 0.5},
                "style": {"stroke": "#ffffff", "lineWidth": 2},
            },
            {
                "type": "interval",
                "data": SUNBURST_OUTER_DATA,
                "encode": {"y": "value", "color": "parent"},
                "transform": [{"type": "stackY"}],
                "coordinate": {"type": "theta", "innerRadius": 0.52, "outerRadius": 0.88},
                "style": {"stroke": "#ffffff", "lineWidth": 2, "fillOpacity": 0.72},
            },
        ],
    },
    "funnel": {
        "type": "interval",
        "data": FUNNEL_DATA,
        "encode": {"x": "stage", "y": "value", "color": "stage", "shape": "funnel"},
        "coordinate": {"transform": [{"type": "transpose"}]},
        "transform": [{"type": "symmetryY"}],
        "axis": False,
        "labels": [
            {
                "text": "stage",
                "position": "inside",
                "transform": [{"type": "contrastReverse"}],
            }
        ],
        "legend": False,
    },
    "bullet": {
        "type": "view",
        "coordinate": {"transform": [{"type": "transpose"}]},
        "children": [
            {
                "type": "interval",
                "data": BULLET_DATA,
                "encode": {"x": "metric", "y": "range"},
                "style": {"fill": "#d9d9d9", "maxWidth": 30},
            },
            {
                "type": "interval",
                "data": BULLET_DATA,
                "encode": {"x": "metric", "y": "actual"},
                "style": {"fill": "#5b8ff9", "maxWidth": 18},
            },
            {
                "type": "point",
                "data": BULLET_DATA,
                "encode": {"x": "metric", "y": "target", "shape": "line", "size": 8},
                "style": {"stroke": "#262626", "lineWidth": 3},
            },
        ],
    },
    "sparkline": {
        "type": "line",
        "width": 480,
        "height": 80,
        "data": SPARKLINE_DATA,
        "encode": {
            "x": {"function": "chart.sparklineX"},
            "y": {"function": "chart.sparklineY"},
            "shape": "smooth",
        },
        "animate": {"enter": {"type": "fadeIn"}},
        "axis": False,
        "labels": [
            {
                "selector": "last",
                "text": {"function": "chart.sparklineY"},
                "textAlign": "right",
                "textBaseline": "bottom",
                "dx": -10,
                "dy": -10,
                "connector": True,
                "fontSize": 10,
            }
        ],
        "interaction": {"tooltip": {"render": {"function": "chart.sparklineTooltip"}}},
    },
    "violin": {
        "type": "view",
        "data": VIOLIN_DATA,
        "children": [
            {
                "type": "density",
                "data": {"transform": [{"type": "kde", "field": "value", "groupBy": ["group"]}]},
                "encode": {
                    "x": "group",
                    "y": "value",
                    "series": "group",
                    "color": "group",
                    "size": "size",
                },
                "style": {"fillOpacity": 0.35},
                "tooltip": False,
            },
            {
                "type": "boxplot",
                "encode": {"x": "group", "y": "value", "color": "group", "shape": "violin"},
                "style": {"opacity": 0.55, "strokeOpacity": 0.7, "point": False},
            },
        ],
    },
    "heatmap": {
        "type": "cell",
        "data": HEATMAP_DATA,
        "encode": {"x": "weekday", "y": "period", "color": "value"},
        "scale": {"color": {"type": "sequential", "palette": "ylOrRd"}},
        "style": {"inset": 2, "radius": 3},
        "legend": False,
    },
    "venn": {
        "type": "path",
        "data": {"type": "inline", "value": VENN_DATA, "transform": [{"type": "venn"}]},
        "encode": {"d": "path", "color": "key"},
        "labels": [{"text": "label", "position": "inside"}],
        "style": {"fillOpacity": 0.62, "stroke": "#ffffff", "lineWidth": 2},
    },
    "helix": {
        "type": "interval",
        "autoFit": True,
        "height": 600,
        "padding": 50,
        "data": HELIX_DATA,
        "encode": {"x": "time", "y": "group", "color": "logFPKM"},
        "scale": {"color": {"type": "linear", "range": ["#fff", "#ec4839"]}},
        "coordinate": {
            "type": "helix",
            "startAngle": 0.6283185307179586,
            "endAngle": 20.420352248333657,
            "innerRadius": 0.1,
        },
        "animate": {"enter": {"type": "fadeIn", "duration": 1000}},
        "tooltip": {
            "title": "time",
            "items": [
                {"field": "group", "name": "组别"},
                {
                    "field": "logFPKM",
                    "name": "log(FPKM)",
                    "valueFormatter": {"function": "chart.twoDecimals"},
                },
            ],
        },
    },
}

CHART_GALLERY_FUNCTIONS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.chart = dacfuncs.chart || {};

dacfuncs.chart.sparklineX = function (_, index) {
    return index;
};

dacfuncs.chart.sparklineY = function (value) {
    return value;
};

dacfuncs.chart.sparklineTooltip = function (_, payload) {
    return payload.items[0].value;
};

dacfuncs.chart.twoDecimals = function (value) {
    return Number(value).toFixed(2);
};
"""


def basic():
    return dac.Chart(
        id="chart-basic-target",
        figure={
            "type": "interval",
            "data": SALES_DATA,
            "encode": {"x": "category", "y": "value", "color": "category"},
            "axis": {"y": {"title": "Sales"}},
        },
        style={"height": 360},
    )


def chart_gallery():
    initial_group = CHART_GALLERY_GROUPS["basic"]
    return dac.Flex(
        [
            dac.Segmented(
                id="chart-gallery-group",
                value="basic",
                options=[{"label": group["label"], "value": key} for key, group in CHART_GALLERY_GROUPS.items()],
                block=True,
            ),
            dac.RadioGroup(
                id="chart-gallery-type",
                value="bar",
                options=[{"label": label, "value": key} for key, label in initial_group["charts"]],
                optionType="button",
                buttonStyle="solid",
                size="small",
            ),
            dac.Chart(
                id="chart-gallery-target",
                figure=CHART_GALLERY_FIGURES["bar"],
            ),
        ],
        vertical=True,
        gap="medium",
    )


GALLERY_CALLBACK = """@app.callback(
    Output("chart-gallery-type", "options"),
    Output("chart-gallery-type", "value"),
    Input("chart-gallery-group", "value"),
    State("usage-preferences", "data"),
)
def switch_chart_group(group_key, preferences):
    options = _gallery_options(group_key, preferences)
    return options, options[0]["value"]


@app.callback(
    Output("chart-gallery-target", "figure"),
    Input("chart-gallery-type", "value"),
)
def switch_chart_type(chart_type):
    return CHART_GALLERY_FIGURES.get(chart_type, CHART_GALLERY_FIGURES["bar"])
"""


def dynamic_figure():
    return dac.Flex(
        [
            dac.Button("更新数据", id="chart-update-trigger", type="primary"),
            dac.Chart(
                id="chart-dynamic",
                figure={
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
    Output("chart-dynamic", "figure"),
    Input("chart-update-trigger", "n_clicks"),
    prevent_initial_call=True,
)
def update_chart(n_clicks):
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
            dac.Chart(
                id="chart-realtime",
                figure=_realtime_figure(0),
                responsive=True,
                style={"height": 320},
            ),
            dcc.Interval(id="chart-realtime-timer", interval=1000),
        ],
        vertical=True,
        gap="medium",
    )


def _realtime_figure(n_intervals):
    current = int(n_intervals or 0)
    return {
        "type": "area",
        "data": [
            {
                "time": slot,
                "load": round(
                    52
                    + 18 * math.sin((current + slot) / 4.5)
                    + 8 * math.sin((current + slot) / 1.8),
                    1,
                ),
            }
            for slot in range(30)
        ],
        "encode": {"x": "time", "y": "load", "shape": "smooth"},
        "scale": {"y": {"domain": [0, 100]}},
        "axis": {
            "x": {"title": False},
            "y": {"title": "负载 (%)"},
        },
        "style": {"fill": "#1677ff", "fillOpacity": 0.3},
        "animate": {"update": {"duration": 800, "easing": "linear"}},
    }


REALTIME_CALLBACK = """@app.callback(
    Output("chart-realtime", "figure"),
    Input("chart-realtime-timer", "n_intervals"),
)
def update_realtime_chart(n_intervals):
    return _realtime_figure(n_intervals)
"""


def events():
    return dac.Flex(
        [
            dac.Chart(
                id="chart-events",
                figure={
                    "type": "point",
                    "data": SCATTER_DATA,
                    "encode": {"x": "x", "y": "y", "color": "group", "shape": "point"},
                    "style": {"r": 8, "cursor": "pointer"},
                    "interaction": {"elementSelect": {"single": True}},
                },
                clear_on_unhover=True,
                style={"height": 360},
            ),
            dac.Prism("与数据点交互", id="chart-events-output", language="json", theme="system"),
        ],
        vertical=True,
        gap="medium",
    )


EVENT_CALLBACK = """@app.callback(
    Output("chart-events-output", "code"),
    Input("chart-events", "clickData"),
    Input("chart-events", "hoverData"),
    Input("chart-events", "selectedData"),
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


def _linked_detail_figure(datum=None):
    return {
        "type": "interval",
        "data": (
            [
                {"metric": "Sales", "value": datum["sales"]},
                {"metric": "Target", "value": datum["target"]},
                {"metric": "Profit", "value": datum["profit"]},
            ]
            if datum
            else []
        ),
        "encode": {"x": "metric", "y": "value", "color": "metric"},
        "scale": {"y": {"domainMin": 0}},
        "axis": {"y": {"title": "Value"}},
    }


def linked_charts():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Chart(
                        id="chart-linked-source",
                        figure={
                            "type": "interval",
                            "data": LINKED_DATA,
                            "encode": {"x": "category", "y": "sales", "color": "category"},
                            "scale": {"y": {"domainMin": 0}},
                            "axis": {"y": {"title": "Sales"}},
                            "interaction": {"elementSelect": {"single": True}},
                        },
                        style={"height": 320, "flex": "1 1 360px", "minWidth": 0},
                    ),
                    dac.Chart(
                        id="chart-linked-detail",
                        figure=_linked_detail_figure(),
                        style={"height": 320, "flex": "1 1 360px", "minWidth": 0},
                    ),
                ],
                gap="large",
                wrap=True,
            ),
            dac.Prism(
                json.dumps({"clickData": None}, ensure_ascii=False, indent=2),
                id="chart-linked-output",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
    )


LINKED_CALLBACK = '''app.clientside_callback(
    """
    function (clickData) {
        const datum = clickData && clickData.data;
        return [
            {
                type: "interval",
                data: datum ? [
                    {metric: "Sales", value: datum.sales},
                    {metric: "Target", value: datum.target},
                    {metric: "Profit", value: datum.profit},
                ] : [],
                encode: {x: "metric", y: "value", color: "metric"},
                scale: {y: {domainMin: 0}},
                axis: {y: {title: "Value"}},
            },
            JSON.stringify({clickData}, null, 2),
        ];
    }
    """,
    Output("chart-linked-detail", "figure"),
    Output("chart-linked-output", "code"),
    Input("chart-linked-source", "clickData"),
    prevent_initial_call=True,
)
'''


def brush_selection():
    return dac.Flex(
        [
            dac.Chart(
                id="chart-brush",
                figure={
                    "type": "point",
                    "data": SCATTER_DATA,
                    "encode": {"x": "x", "y": "y", "color": "group"},
                    "interaction": {"brushHighlight": True},
                },
                style={"height": 360},
            ),
            dac.Prism("在绘图区拖拽", id="chart-brush-output", language="json", theme="system"),
        ],
        vertical=True,
        gap="medium",
    )


BRUSH_CALLBACK = """@app.callback(
    Output("chart-brush-output", "code"),
    Input("chart-brush", "selectedData"),
)
def show_brush_selection(selected_data):
    return json.dumps(selected_data, ensure_ascii=False, indent=2)
"""


def function_props():
    return dac.Chart(
        figure={
            "type": "interval",
            "data": SALES_DATA,
            "encode": {"x": "category", "y": "value"},
            "tooltip": {
                "items": [
                    {
                        "field": "value",
                        "name": "Sales",
                        "valueFormatter": {
                            "function": "chart.formatCurrency",
                            "options": {"currency": "USD"},
                        },
                    }
                ]
            },
        },
        style={"height": 340},
    )


CHART_FUNCTIONS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.chart = dacfuncs.chart || {};

dacfuncs.chart.formatCurrency = function (value, options) {
    return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: options.currency,
        maximumFractionDigits: 0,
    }).format(value);
};
"""


DEMOS = (
    DemoSpec("chart-basic", "chart", "基础使用", "使用 G2 Spec 声明柱状图。", basic, wide=True),
    DemoSpec(
        "chart-gallery",
        "chart",
        "图表类型画廊",
        "按类别和图表类型切换 21 个 G2 v5 声明式图表示例。",
        chart_gallery,
        wide=True,
        python_callback=GALLERY_CALLBACK,
        javascript=CHART_GALLERY_FUNCTIONS,
        source="dash",
    ),
    DemoSpec(
        "chart-dynamic",
        "chart",
        "响应式与动态更新",
        "通过 Dash 回调替换 figure，并让图表跟随容器尺寸。",
        dynamic_figure,
        wide=True,
        python_callback=DYNAMIC_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "chart-realtime",
        "chart",
        "实时图表更新",
        "使用普通 Dash 回调更新平滑面积图，并通过 G2 增量更新呈现连续过渡。",
        realtime_update,
        wide=True,
        python_callback=REALTIME_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "chart-events",
        "chart",
        "图表交互事件",
        "将点击、悬停和元素选择事件转换为 Dash 属性。",
        events,
        wide=True,
        python_callback=EVENT_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "chart-linked",
        "chart",
        "图表联动",
        "使用 clickData 联动图表，点击绘图区空白位置取消选择。",
        linked_charts,
        wide=True,
        python_callback=LINKED_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "chart-brush",
        "chart",
        "画刷选择",
        "在 figure 中启用 G2 画刷交互，并通过 selectedData 获取选择范围。",
        brush_selection,
        wide=True,
        python_callback=BRUSH_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "chart-function-props",
        "chart",
        "Function Props",
        "在 G2 Spec 内使用 dashAntdFunctions 格式化提示内容。",
        function_props,
        wide=True,
        javascript=CHART_FUNCTIONS,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("chart-gallery-type", "options"),
        Output("chart-gallery-type", "value"),
        Input("chart-gallery-group", "value"),
        State("usage-preferences", "data"),
    )
    def switch_chart_group(group_key, preferences):
        options = _gallery_options(group_key, preferences)
        return options, options[0]["value"]

    @app.callback(Output("chart-gallery-target", "figure"), Input("chart-gallery-type", "value"))
    def switch_chart_type(chart_type):
        return CHART_GALLERY_FIGURES.get(chart_type, CHART_GALLERY_FIGURES["bar"])

    @app.callback(
        Output("chart-dynamic", "figure"),
        Input("chart-update-trigger", "n_clicks"),
        prevent_initial_call=True,
    )
    def update_chart(n_clicks):
        factor = 1 + (n_clicks % 3) * 0.2
        return {
            "type": "line",
            "data": [{**item, "value": round(item["value"] * factor, 1)} for item in SALES_DATA],
            "encode": {"x": "category", "y": "value"},
            "scale": {"y": {"domainMin": 0}},
            "style": {"lineWidth": 3},
        }

    @app.callback(Output("chart-realtime", "figure"), Input("chart-realtime-timer", "n_intervals"))
    def update_realtime_chart(n_intervals):
        return _realtime_figure(n_intervals)

    @app.callback(
        Output("chart-events-output", "code"),
        Input("chart-events", "clickData"),
        Input("chart-events", "hoverData"),
        Input("chart-events", "selectedData"),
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
            return [
                {
                    type: "interval",
                    data: datum ? [
                        {metric: "Sales", value: datum.sales},
                        {metric: "Target", value: datum.target},
                        {metric: "Profit", value: datum.profit},
                    ] : [],
                    encode: {x: "metric", y: "value", color: "metric"},
                    scale: {y: {domainMin: 0}},
                    axis: {y: {title: "Value"}},
                },
                JSON.stringify({clickData}, null, 2),
            ];
        }
        """,
        Output("chart-linked-detail", "figure"),
        Output("chart-linked-output", "code"),
        Input("chart-linked-source", "clickData"),
        prevent_initial_call=True,
    )

    app.callback(Output("chart-brush-output", "code"), Input("chart-brush", "selectedData"))(
        lambda selected_data: json.dumps(selected_data, ensure_ascii=False, indent=2)
    )
