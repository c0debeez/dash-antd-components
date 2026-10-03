from __future__ import annotations

from typing import cast

from dash import dcc, html

import dash_antd_components as dac
from dash_antd_components.Chart import ChartSpecType
from dash_antd_components.Sheet import SheetCustomTreeNodeType, SheetDataConfigType, SheetOptionsType

from ...spec import DemoSpec
from .population import POPULATION_ANALYSIS_JS, POPULATION_CALLBACK, population_config

SALES_DATA = [
    {"province": "浙江", "city": "杭州", "category": "家具", "type": "桌子", "sales": 7789, "profit": 2367},
    {"province": "浙江", "city": "杭州", "category": "办公用品", "type": "纸张", "sales": 3877, "profit": 1120},
    {"province": "浙江", "city": "宁波", "category": "家具", "type": "椅子", "sales": 8244, "profit": 2590},
    {"province": "浙江", "city": "宁波", "category": "办公用品", "type": "笔", "sales": 2988, "profit": 690},
    {"province": "四川", "city": "成都", "category": "家具", "type": "桌子", "sales": 6250, "profit": 1730},
    {"province": "四川", "city": "成都", "category": "办公用品", "type": "纸张", "sales": 4521, "profit": 1300},
    {"province": "四川", "city": "绵阳", "category": "家具", "type": "椅子", "sales": 5420, "profit": 1488},
    {"province": "四川", "city": "绵阳", "category": "办公用品", "type": "笔", "sales": 2190, "profit": 510},
]

META = [
    {"field": "province", "name": "省份"},
    {"field": "city", "name": "城市"},
    {"field": "category", "name": "品类"},
    {"field": "type", "name": "子类别"},
    {"field": "sales", "name": "销售额"},
    {"field": "profit", "name": "利润"},
]


def kpi_records(type_, sub_type, current, target, progress, expected, trends):
    common = {"type": type_}
    if sub_type is not None:
        common["subType"] = sub_type
    return [
        {**common, "name": "当前值", "value": current, "isExtra": True},
        {**common, "name": "财年目标", "value": target, "isExtra": True},
        {
            **common,
            "name": "财年目标完成度",
            "value": progress,
            "expectedValue": expected,
            "isExtra": True,
            "isProgress": True,
        },
        *[
            {**common, "name": name, "value": value, "compare": compare}
            for name, value, compare in zip(
                ("2021-01-01", "2020-01-01", "2019-01-01", "2018-01-01"),
                trends[::2],
                trends[1::2],
                strict=True,
            )
        ],
    ]


KPI_STRATEGY_DATA = [
    item
    for row in [
        ("合格投资者", "低活", 3000, 4000, 0.75, 0.8, (33, "-10%", 77, "30%", 1123, "-10%", 345, "30%")),
        ("合格投资者", "高活", 1000, 4000, 0.25, 0.8, (9999, "220%", 22, "-30%", 3333, "-12.5%", 12.5, "30%")),
        ("合格投资者", "流失", 1000, 1000, 1, 0.3, (9, "-40%", 66, "30%", 888, "-22.5%", 1111, "30%")),
        ("交易用户数", "低活", 500, 1000, 0.5, 0.3, (222, "-34.3%", 99, "30%", 26, "-21%", 47, "32.1%")),
        ("交易用户数", "高活", 900, 1000, 0.9, 0.85, (666, "-22%", 12.5, "57%", 36.3, "-20%", 345, "30%")),
        ("交易用户数", "流失", 900, 1000, 0.9, 0.85, (556, "-20%", 345, "30%", 12, "-20%", 345, "30%")),
        ("存量用户数", "低活", 2200, 3200, 0.68, 0.8, (59.2, "-20%", 345, "30%", 33, "-20%", 345, "30%")),
        ("存量用户数", "高活", 2200, 3200, 0.68, 0.8, (66.2, "-20%", 345, "30%", 1234, "-20%", 345, "30%")),
        ("存量用户数", "流失", 100, 200, 0.5, 0.2, (124, "20%", 23.5, "28%", 11, "-12.3%", 222, "30%")),
        ("合格投资者", None, 3000, 4000, 0.75, 0.8, (10041, "-10%", 165, "-10%", 5344, "-10%", 1468.5, "-10%")),
        ("交易用户数", None, 500, 1000, 0.75, 0.8, (1444, "-10%", 456.5, "-10%", 74.3, "-10%", 737, "-10%")),
        ("存量用户数", None, 100, 200, 0.75, 0.8, (249.4, "-10%", 713.6, "-10%", 1278, "-10%", 912, "-10%")),
    ]
    for item in kpi_records(*row)
]


def build_mini_chart(kind, x_field, points):
    return {
        "values": {
            "type": kind,
            "data": [{x_field: label, "value": value} for label, value in points],
            "encode": {"x": x_field, "y": "value"},
        }
    }


MINI_CHART_DATA = [
    {
        "measure-a": {"originalValues": [[3877, 4324, 0.42]], "values": [[3877, 4324, "42%"]]},
        "measure-b": {"originalValues": [[377, 324, -0.02]], "values": [[377, 324, "-0.02"]]},
        "measure-c": {"originalValues": [[377, 0, None]], "values": [[377, 0, None]]},
        "measure-d": {"originalValues": [[377, 324, 0.02]], "values": [[377, 324, "0.02"]]},
        "measure-e": {"originalValues": [[377, 324, 0.02]], "values": [[377, 324, "0.02"]]},
        "measure-f": {"originalValues": [[377, 324, 0.02]], "values": [[377, 324, "0.02"]]},
        "date": "2021",
    },
    {
        "measure-a": {
            "originalValues": {"measure": 0.75, "target": 0.8},
            "values": {"measure": "0.00251", "target": "0.76"},
        },
        "measure-b": {
            "originalValues": {"measure": 0.25, "target": 0.8},
            "values": {"measure": "0.25", "target": "0.8"},
        },
        "measure-c": {
            "originalValues": {"measure": 1, "target": 0.3},
            "values": {"measure": "1", "target": "0.3"},
        },
        "measure-d": {
            "originalValues": {"measure": 0.5, "target": 0.3},
            "values": {"measure": "0.5", "target": "0.3"},
        },
        "measure-e": {
            "originalValues": {"measure": 0.68, "target": 0.8},
            "values": {"measure": "0.68", "target": "0.8"},
        },
        "measure-f": {
            "originalValues": {"measure": 0.25, "target": 0.9},
            "values": {"measure": "0.25", "target": "0.9"},
        },
        "date": "2021年完成度",
    },
    {
        "custom-node-1": build_mini_chart("line", "year", (("2018", -1), ("2019", 1), ("2020", 2), ("2021", -100), ("2022", 2))),
        "measure-a": build_mini_chart(
            "line", "year", (("2018", 100), ("2019", 100), ("2020", 100), ("2021", 100), ("2022", 100))
        ),
        "measure-b": build_mini_chart(
            "bar",
            "year",
            (("2017", -368), ("2018", 368), ("2019", 368), ("2020", 368), ("2021", 368), ("2022", 368)),
        ),
        "measure-c": build_mini_chart(
            "line",
            "date",
            (
                ("2022-06-30", 0),
                ("2022-07-01", 0),
                ("2022-07-02", 8),
                ("2022-07-03", 8),
                ("2022-07-04", 8),
                ("2022-07-05", 8),
                ("2022-07-06", 0),
            ),
        ),
        "measure-d": build_mini_chart("line", "year", (("2018", 0), ("2019", 0), ("2020", 0), ("2021", 0), ("2022", 0))),
        "measure-e": build_mini_chart("bar", "year", (("2018", -5), ("2019", -10), ("2020", -5), ("2021", -10))),
        "date": "趋势",
    },
    {
        "measure-a": {"originalValues": [[377, "", 0.02]], "values": [[377, "", "0.02"]]},
        "measure-b": {"originalValues": [[377, 324, 0.02]], "values": [[377, 324, "0.02"]]},
        "measure-c": {"originalValues": [[None, 324, 0.02]], "values": [[None, 324, "0.02"]]},
        "measure-d": {"originalValues": [[377, 324, 0.02]], "values": [[377, 324, "0.02"]]},
        "measure-f": {"originalValues": [[377, 324, 0.02]], "values": [[377, 324, "0.02"]]},
        "date": "2022",
    },
]

MINI_CHART_TREE = [
    {
        "key": "custom-node-1",
        "title": "人员信息",
        "description": "人员信息描述",
        "children": [
            {
                "key": "measure-a",
                "title": "人效",
                "description": "人效描述",
                "children": [
                    {"key": "measure-b", "title": "在职人数", "children": [], "description": "在职人数描述"},
                    {"key": "custom-node-2", "title": "在岗人数", "description": "在岗人数描述", "children": []},
                    {"key": "measure-c", "title": "在岗率", "description": "在岗率描述", "children": []},
                ],
            },
            {"key": "custom-node-5", "title": "其他", "description": "其他描述", "children": []},
        ],
    },
    {
        "key": "measure-e",
        "title": "供给",
        "description": "供给描述",
        "children": [
            {"key": "custom-node-3", "title": "活动供给", "description": "活动供给描述", "children": []},
            {
                "key": "custom-node-4",
                "title": "开放平台",
                "description": "开放平台描述",
                "children": [{"key": "measure-f", "title": "对外开放平台", "description": "对外开放平台描述", "children": []}],
                "collapsed": True,
            },
        ],
    },
]


def process_mini_chart_tree(children) -> list[SheetCustomTreeNodeType]:
    return cast(
        list[SheetCustomTreeNodeType],
        [
            {
                **item,
                "field": item["key"],
                "children": process_mini_chart_tree(item["children"]),
            }
            for item in children
        ],
    )


def pivot_data(values=("sales", "profit")) -> SheetDataConfigType:
    return {
        "fields": {
            "rows": ["province", "city"],
            "columns": ["category", "type"],
            "values": list(values),
            "valueInCols": True,
        },
        "meta": META,
        "data": SALES_DATA,
    }


def basic():
    return dac.Sheet(
        dataCfg=pivot_data(),
        options={"hierarchyType": "grid", "frozen": {"rowHeader": True}},
        style={"height": 420},
    )


def table():
    return dac.Sheet(
        dataCfg={
            "fields": {"columns": ["province", "city", "category", "type", "sales", "profit"]},
            "meta": META,
            "data": SALES_DATA,
        },
        sheetType="table",
        options={"seriesNumber": {"enable": True}, "frozen": {"colCount": 2}},
        style={"height": 400},
    )


def dynamic():
    return dac.Flex(
        [
            dac.Segmented(
                id="sheet-metric-control",
                options=[{"label": "销售额与利润", "value": "all"}, {"label": "仅销售额", "value": "sales"}],
                value="all",
                style={"width": "fit-content"},
            ),
            dac.Sheet(id="sheet-dynamic", dataCfg=pivot_data(), style={"height": 400}),
        ],
        vertical=True,
        gap="middle",
    )


def switcher():
    return dac.Flex(
        [
            dac.SheetSwitcher(
                id="sheet-switcher-control",
                rows={"items": [{"id": "province"}, {"id": "city"}]},
                columns={"items": [{"id": "type"}]},
                values={
                    "selectable": True,
                    "items": [{"id": "sales"}, {"id": "profit"}],
                },
            ),
            dac.Sheet(
                id="sheet-switcher-sheet",
                dataCfg={
                    "fields": {
                        "rows": ["province", "city"],
                        "columns": ["type"],
                        "values": ["sales", "profit"],
                    },
                    "meta": META,
                    "data": SALES_DATA,
                },
                style={"height": 420},
            ),
        ],
        vertical=True,
        gap="middle",
    )


def theme():
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Segmented(
                        id="sheet-theme-control",
                        options=[
                            {"label": "默认", "value": "default"},
                            {"label": "多彩蓝", "value": "colorful"},
                            {"label": "简约灰", "value": "gray"},
                            {"label": "暗黑", "value": "dark"},
                            {"label": "自定义", "value": "custom"},
                        ],
                        value="default",
                    ),
                    dac.ColorPicker(
                        id="sheet-theme-color",
                        value="#1677ff",
                        size="small",
                        completeValue="#1677ff",
                        valueUpdateMode="changeComplete",
                        disabledAlpha=True,
                        disabled=True,
                    ),
                ],
                gap="middle",
                wrap=True,
                align="center",
            ),
            dac.Sheet(
                id="sheet-theme-preview",
                dataCfg=pivot_data(),
                options={"hierarchyType": "grid", "frozen": {"rowHeader": True}},
                style={"height": 420},
            ),
        ],
        vertical=True,
        gap="middle",
    )


def export():
    return dac.Sheet(
        dac.Space(
            [
                dac.SheetExport(dac.Button("自定义导出按钮")),
                dac.SheetExport(fileName="销售数据"),
            ],
            size="small",
            style={"marginBottom": 12},
        ),
        dataCfg=pivot_data(("sales",)),
        options={
            "hierarchyType": "grid",
            "interaction": {"copy": {"enable": True}},
        },
        style={"height": 480},
    )


def events():
    return dac.Flex(
        [
            html.Div(
                dac.Sheet(
                    id="sheet-events",
                    dataCfg=pivot_data(("sales",)),
                    options={"interaction": {"selectedCellsSpotlight": True}},
                    events={"selection:change": {"maxItems": 200}, "selection:reset": True},
                    style={"height": 360},
                ),
                style={"flex": "1 1 560px", "minWidth": 0},
            ),
            dac.Flex(
                [
                    dac.Text("全部地区", id="sheet-linked-title", strong=True),
                    dac.Chart(
                        id="sheet-linked-chart",
                        options=linked_chart_options(SALES_DATA),
                        style={"height": 320},
                    ),
                ],
                vertical=True,
                gap="small",
                style={"flex": "1 1 360px", "minWidth": 0},
            ),
        ],
        gap="large",
        wrap=True,
    )


def linked_chart_options(data) -> ChartSpecType:
    chart_data = [
        {
            "label": f"{item['city']} · {item['type']}",
            "metric": metric,
            "value": item[field],
        }
        for item in data
        for metric, field in (("销售额", "sales"), ("利润", "profit"))
    ]
    return {
        "type": "interval",
        "data": chart_data,
        "encode": {"x": "label", "y": "value", "color": "metric"},
        "transform": [{"type": "dodgeX"}],
        "scale": {"y": {"domainMin": 0}},
        "axis": {"x": {"title": None}, "y": {"title": "金额"}},
        "legend": {"color": {"position": "top"}},
    }


def linked_sales(cell_data):
    query = {
        key: value
        for group in (
            (cell_data or {}).get("rowQuery", {}),
            (cell_data or {}).get("colQuery", {}),
        )
        for key, value in group.items()
        if key in {"province", "city", "category", "type"}
    }
    linked_data = [item for item in SALES_DATA if all(item.get(key) == value for key, value in query.items())]
    return linked_data or SALES_DATA, " / ".join(str(value) for value in query.values()) or "全部地区"


def kpi_trend():
    return dac.Sheet(
        id="sheet-kpi-trend",
        dataCfg={
            "fields": {
                "rows": ["type", "subType"],
                "columns": ["name"],
                "values": ["value"],
                "valueInCols": True,
            },
            "meta": [
                {"field": "type", "name": "指标"},
                {"field": "name", "name": "日期", "formatter": {"function": "s2.fallbackLabel"}},
                {"field": "subType", "name": "子类别"},
                {"field": "value"},
            ],
            "data": KPI_STRATEGY_DATA,
        },
        options={
            "hierarchyType": "tree",
            "tooltip": {
                "operation": {
                    "hiddenColumns": True,
                    "menu": {
                        "items": [
                            {
                                "icon": "Trend",
                                "key": "trend",
                                "label": "趋势",
                            }
                        ]
                    },
                }
            },
            "totals": {"row": {"showSubTotals": True}},
            "interaction": {"selectedCellsSpotlight": False, "hoverHighlight": True},
            "style": {"colCell": {"hideValue": True}, "dataCell": {"width": 150}},
            "cornerText": "指标",
            "dataCell": {"function": "s2.kpiDataCell"},
        },
        themeCfg={
            "theme": {
                "dataCell": {
                    "bolderText": {"textAlign": "left"},
                    "text": {"textAlign": "left"},
                }
            }
        },
        style={"height": 480},
    )


def mini_chart():
    return dac.Sheet(
        id="sheet-mini-chart",
        dataCfg={
            "data": MINI_CHART_DATA,
            "meta": [{"field": "date", "name": "时间"}, {}],
            "fields": {
                "rows": process_mini_chart_tree(MINI_CHART_TREE),
                "columns": ["date"],
                "values": ["measure-a", "measure-b", "measure-c", "measure-d", "measure-e", "measure-f"],
                "customTreeItems": MINI_CHART_TREE,
            },
        },
        options={
            "cornerText": "指标层级",
            "hierarchyType": "tree",
            "conditions": {
                "text": [
                    {
                        "field": "number",
                        "mapping": {"function": "s2.miniChartTextColor"},
                    }
                ]
            },
            "style": {"dataCell": {"valuesCfg": {"originalValueField": "originalValues"}}},
        },
        sheetType="strategy",
        style={"height": 480},
    )


def population_analysis():
    data_cfg, options, sheet_type, title, context = population_config("drill")
    return dac.Flex(
        [
            dac.RadioGroup(
                [
                    dac.Radio("分群下钻表", value="drill"),
                    dac.Radio("单人群占比表", value="single"),
                    dac.Radio("指标对比表", value="indicator"),
                    dac.Radio("多人群对比表", value="multiple"),
                ],
                id="sheet-population-mode",
                value="drill",
                orientation="horizontal",
            ),
            dac.Flex(
                [
                    dac.Title(title, id="sheet-population-title", level=4, style={"margin": 0}),
                    dac.Space(
                        [
                            dac.Text(context, id="sheet-population-context", type="secondary"),
                            dac.Button(
                                "返回全部",
                                id="sheet-population-reset",
                                type="link",
                                size="small",
                                disabled=True,
                            ),
                        ],
                        size="small",
                    ),
                ],
                justify="space-between",
                align="center",
                wrap=True,
                gap="small",
            ),
            dac.Sheet(
                id="sheet-population-sheet",
                key="sheet-population-0",
                dataCfg=cast(SheetDataConfigType, data_cfg),
                options=cast(SheetOptionsType, options),
                sheetType=sheet_type,
                events={"tooltip:action": True},
                style={"height": 520},
            ),
            dcc.Store(
                id="sheet-population-state",
                data={"drilled": False, "merged": False, "revision": 0},
            ),
        ],
        vertical=True,
        gap="middle",
    )


MINI_CHART_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.s2 = dacfuncs.s2 || {};

dacfuncs.s2.miniChartTextColor = function (value, cellInfo, _cell, _options, context) {
    var meta = cellInfo && cellInfo.meta;
    var colIndex = cellInfo && cellInfo.colIndex;
    var token = context.token;
    if (colIndex === 0 || !value || !meta || !meta.fieldValue) {
        return {};
    }
    return { fill: value > 0 ? token.colorError : token.colorSuccess };
};"""


KPI_TREND_JS = r"""var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.s2 = dacfuncs.s2 || {};

dacfuncs.s2.fallbackLabel = function (value) {
    return value == null ? "-" : value;
};

dacfuncs.s2.kpiDataCell = function (viewMeta, spreadsheet, _options, context) {
    var PROGRESS_BAR = { width: 80, height: 10, innerHeight: 6 };
    var EXPECTED_LINE = { width: 1, height: 12, color: "#000" };
    var STATUS_COLOR = { healthy: "#30BF78", late: "#FAAD14", danger: "#F4664A" };
    var DERIVE_COLOR = { up: "#F4664A", down: "#30BF78" };
    var CONTAINER_COLOR = "#E9E9E9";
    var PADDING = 10;

    function getStatusColorByProgress(realProgress, expectedProgress) {
        var leftWorker = expectedProgress - realProgress;
        if (leftWorker <= 0.1) return STATUS_COLOR.healthy;
        if (leftWorker <= 0.3) return STATUS_COLOR.late;
        return STATUS_COLOR.danger;
    }

    class KpiStrategyDataCell extends context.DataCell {
        initCell() {
            super.initCell();
            this.renderProgressBar();
            this.renderDeriveValue();
        }

        getFormattedFieldValue() {
            var data = this.meta.data && this.meta.data.raw;
            if (!data || !data.isProgress) return super.getFormattedFieldValue();
            return { formattedValue: `${data.value * 100} %`, value: data.value };
        }

        renderDeriveValue() {
            var data = this.meta.data && this.meta.data.raw;
            if (!data || data.isExtra) return;
            var value = data.compare || "";
            var isDown = value.startsWith("-");
            var text = (isDown ? "↓" : "↑") + value.replace("-", "");
            var textStyle = { fill: isDown ? DERIVE_COLOR.down : DERIVE_COLOR.up, fontSize: 12 };
            var bottom = this.textShape.getBBox().bottom;
            var textWidth = this.spreadsheet.measureTextWidth(text, textStyle);
            this.renderTextShape(
                {
                    ...textStyle,
                    x: this.meta.x + this.meta.width - textWidth - PADDING,
                    y: bottom,
                    text: text,
                },
                { shallowRender: true }
            );
        }

        renderProgressBar() {
            var meta = this.meta;
            var originData = meta.data && meta.data.raw;
            if (!meta.data || !originData || !originData.isProgress) return;
            var currentProgress = originData.value;
            var expectedProgress = originData.expectedValue;
            var currentProgressWidth = Math.min(PROGRESS_BAR.width * currentProgress, PROGRESS_BAR.width);
            var startX = meta.x + meta.width - PROGRESS_BAR.width - PADDING;

            this.appendChild(new context.Rect({ style: {
                x: startX,
                y: meta.y + (meta.height - PROGRESS_BAR.height) / 2,
                width: PROGRESS_BAR.width,
                height: PROGRESS_BAR.height,
                fill: CONTAINER_COLOR,
            }}));
            this.appendChild(new context.Rect({ style: {
                x: startX,
                y: meta.y + (meta.height - PROGRESS_BAR.innerHeight) / 2,
                width: currentProgressWidth,
                height: PROGRESS_BAR.innerHeight,
                fill: getStatusColorByProgress(currentProgress, expectedProgress),
            }}));

            var expectedX = startX + PROGRESS_BAR.width * expectedProgress;
            this.appendChild(new context.Line({ style: {
                x1: expectedX,
                y1: meta.y + (meta.height - EXPECTED_LINE.height) / 2,
                x2: expectedX,
                y2: meta.y + (meta.height - EXPECTED_LINE.height) / 2 + EXPECTED_LINE.height,
                stroke: EXPECTED_LINE.color,
                lineWidth: EXPECTED_LINE.width,
                opacity: 0.25,
            }}));
        }
    }

    return new KpiStrategyDataCell(viewMeta, spreadsheet);
};"""


THEME_CALLBACK = """
@app.callback(
    Output("sheet-theme-preview", "themeCfg"),
    Output("sheet-theme-preview", "themeColor"),
    Output("sheet-theme-color", "disabled"),
    Input("sheet-theme-control", "value"),
    Input("sheet-theme-color", "completeValue"),
)
def update_s2_theme(theme_name, theme_color):
    if theme_name == "custom":
        return {"name": "colorful"}, theme_color or "#1677ff", False
    return {"name": theme_name or "default"}, None, True
"""


SWITCHER_CALLBACK = """
@app.callback(
    Output("sheet-switcher-sheet", "dataCfg"),
    Output("sheet-switcher-control", "rows"),
    Output("sheet-switcher-control", "columns"),
    Output("sheet-switcher-control", "values"),
    Input("sheet-switcher-control", "result"),
    prevent_initial_call=True,
)
def update_s2_fields(result):
    hidden_values = {item["id"] for item in result["values"]["hideItems"]}
    fields = {
        "rows": [item["id"] for item in result["rows"]["items"]],
        "columns": [item["id"] for item in result["columns"]["items"]],
        "values": [
            item["id"]
            for item in result["values"]["items"]
            if item["id"] not in hidden_values
        ],
    }
    switcher_fields = {
        "rows": {"items": result["rows"]["items"]},
        "columns": {"items": result["columns"]["items"]},
        "values": {"selectable": True, "items": result["values"]["items"]},
    }
    return (
        {"data": SALES_DATA, "meta": META, "fields": fields},
        switcher_fields["rows"],
        switcher_fields["columns"],
        switcher_fields["values"],
    )
"""


DEMOS = (
    DemoSpec(
        "sheet-basic",
        "sheet",
        "透视表",
        "使用 rows、columns 与 values 构建多维交叉分析表，并自动适配当前主题。",
        basic,
        wide=True,
    ),
    DemoSpec(
        "sheet-table",
        "sheet",
        "明细表",
        "通过 sheetType='table' 展示带序号与冻结列的明细数据。",
        table,
        wide=True,
    ),
    DemoSpec(
        "sheet-dynamic",
        "sheet",
        "动态数据",
        "普通 Dash 回调可直接替换 dataCfg，并更新 Sheet 表格布局。",
        dynamic,
        wide=True,
    ),
    DemoSpec(
        "sheet-switcher",
        "sheet",
        "维度切换",
        "拖拽调整行列维度与指标顺序，并控制指标显隐。提交后通过 Dash 回调更新透视表。",
        switcher,
        python_callback=SWITCHER_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "sheet-theme",
        "sheet",
        "主题",
        "默认主题基于当前 ConfigProvider 提供的 Ant Design Theme Token 生成，与 AntV S2 原生 default 主题不同；也可切换 S2 内置主题，或选择品牌色并在浏览器端自动生成完整色板。",
        theme,
        python_callback=THEME_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "sheet-export",
        "sheet",
        "导出",
        "使用 SheetExport 复制原始或格式化数据，并将表格下载为 CSV 文件。",
        export,
        wide=True,
    ),
    DemoSpec(
        "sheet-events",
        "sheet",
        "数据联动",
        (
            "选择 Sheet 单元格后，根据 selectionState 的行列条件更新右侧图表；"
            "再次点击已选单元格、点击表格空白处或按 Esc 可取消筛选并恢复全部数据。"
        ),
        events,
        wide=True,
    ),
    DemoSpec(
        "sheet-kpi-trend",
        "sheet",
        "KPI 趋势表",
        "通过自定义 DataCell 同时展示 KPI 数值、同比趋势和带期望线的完成进度。",
        kpi_trend,
        wide=True,
        javascript=KPI_TREND_JS,
    ),
    DemoSpec(
        "sheet-mini-chart",
        "sheet",
        "Mini 图表",
        "使用 strategy 模式在层级趋势分析表中展示折线图、柱状图、多列文本和完成度指标。",
        mini_chart,
        wide=True,
        javascript=MINI_CHART_JS,
    ),
    DemoSpec(
        "sheet-population-analysis",
        "sheet",
        "占比/对比表",
        "使用 Radio 切换分群下钻、单人群占比、指标对比和多人群对比分析。",
        population_analysis,
        python_callback=POPULATION_CALLBACK,
        javascript=POPULATION_ANALYSIS_JS,
        source="dash",
        wide=True,
    ),
)
