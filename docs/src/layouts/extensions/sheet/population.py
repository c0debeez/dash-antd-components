# ruff: noqa: E501
from __future__ import annotations

from itertools import product
from typing import Any, Literal

MetricRows = tuple[tuple[str, int, str, str], ...]
SheetType = Literal["pivot", "gridAnalysis"]


def metric_rows(*rows: tuple[str, int, str, str]) -> MetricRows:
    return rows


SEGMENT_ROWS: tuple[tuple[str, str, str, MetricRows], ...] = (
    (
        "青年",
        "高收入",
        "青年高收入人群",
        metric_rows(
            ("月初信用卡支出", 40000, "+3%", "+500"),
            ("月初信用卡分期", 50000, "+2%", "+100"),
            ("月初信用卡额度", 80000, "+20%", "+1000"),
        ),
    ),
    (
        "青年",
        "中收入",
        "青年中收入人群",
        metric_rows(
            ("月初信用卡支出", 4000, "+3%", "+500"),
            ("月初信用卡分期", 2000, "-3%", "-1500"),
            ("月初信用卡额度", 3000, "+1%", "+500"),
        ),
    ),
    (
        "青年",
        "低收入",
        "青年低收入人群",
        metric_rows(
            ("月初信用卡支出", 1000, "-50%", "-1000"),
            ("月初信用卡分期", 2000, "-23%", "-1500"),
            ("月初信用卡额度", 3000, "+1%", "200"),
        ),
    ),
    (
        "中年",
        "高收入",
        "中年高收入人群",
        metric_rows(
            ("月初信用卡支出", 20000, "+53%", "+1500"),
            ("月初信用卡分期", 50000, "+23%", "+500"),
            ("月初信用卡额度", 400000, "+23%", "+500"),
        ),
    ),
    (
        "中年",
        "中收入",
        "中年中收入人群",
        metric_rows(
            ("月初信用卡支出", 1000, "+23%", "+500"),
            ("月初信用卡分期", 2000, "+23%", "+500"),
            ("月初信用卡额度", 3000, "+23%", "+500"),
        ),
    ),
    (
        "中年",
        "低收入",
        "中年低收入人群",
        metric_rows(
            ("月初信用卡支出", 100, "-10%", "-500"),
            ("月初信用卡分期", 2000, "+23%", "+100"),
            ("月初信用卡额度", 4000, "+2%", "100"),
        ),
    ),
    (
        "老年",
        "高收入",
        "老年高收入人群",
        metric_rows(
            ("月初信用卡支出", 40000, "+20%", "+1500"),
            ("月初信用卡分期", 50000, "+13%", "+2500"),
            ("月初信用卡额度", 90000, "-1%", "1000"),
        ),
    ),
    (
        "老年",
        "中收入",
        "老年中收入人群",
        metric_rows(
            ("月初信用卡支出", 2000, "-4%", "-2500"),
            ("月初信用卡分期", 1500, "-43%", "-2300"),
            ("月初信用卡额度", 3000, "+1%", "100"),
        ),
    ),
    (
        "老年",
        "低收入",
        "老年低收入人群",
        metric_rows(
            ("月初信用卡支出", 100, "-30%", "-100"),
            ("月初信用卡分期", 0, "-10%", "-500"),
            ("月初信用卡额度", 1000, "+23%", "+500"),
        ),
    ),
)

DRILL_ROWS: tuple[tuple[str, str, str, MetricRows], ...] = (
    (
        "一线城市",
        "服饰鞋包",
        "一线城市服饰鞋包",
        metric_rows(
            ("月初信用卡支出", 40000, "+3%", "+500"),
            ("月初信用卡分期", 50000, "+2%", "+100"),
            ("月初信用卡额度", 80000, "+20%", "+1000"),
        ),
    ),
    (
        "一线城市",
        "家居家电",
        "一线城市家居家电",
        metric_rows(
            ("月初信用卡支出", 4000, "+3%", "+500"),
            ("月初信用卡分期", 2000, "-3%", "-1500"),
            ("月初信用卡额度", 3000, "+1%", "+500"),
        ),
    ),
    (
        "一线城市",
        "其他",
        "一线城市其他",
        metric_rows(
            ("月初信用卡支出", 1000, "-50%", "-1000"),
            ("月初信用卡分期", 2000, "-23%", "-1500"),
            ("月初信用卡额度", 3000, "+1%", "200"),
        ),
    ),
    (
        "二线城市",
        "其他",
        "二线城市其他",
        metric_rows(
            ("月初信用卡支出", 20000, "+53%", "+1500"),
            ("月初信用卡分期", 50000, "+23%", "+500"),
            ("月初信用卡额度", 400000, "+23%", "+500"),
        ),
    ),
    (
        "二线城市",
        "家居家电",
        "二线城市家居家电",
        metric_rows(
            ("月初信用卡支出", 1000, "+23%", "+500"),
            ("月初信用卡分期", 2000, "+23%", "+500"),
            ("月初信用卡额度", 3000, "+23%", "+500"),
        ),
    ),
    (
        "二线城市",
        "服饰鞋包",
        "二线城市服饰鞋包",
        metric_rows(
            ("月初信用卡支出", 100, "-10%", "-500"),
            ("月初信用卡分期", 2000, "+23%", "+100"),
            ("月初信用卡额度", 4000, "+2%", "100"),
        ),
    ),
    (
        "三线城市",
        "其他",
        "三线城市其他",
        metric_rows(
            ("月初信用卡支出", 40000, "+20%", "+1500"),
            ("月初信用卡分期", 50000, "+13%", "+2500"),
            ("月初信用卡额度", 90000, "-1%", "1000"),
        ),
    ),
    (
        "三线城市",
        "家居家电",
        "三线城市家居家电",
        metric_rows(
            ("月初信用卡支出", 2000, "-4%", "-2500"),
            ("月初信用卡分期", 1500, "-43%", "-2300"),
            ("月初信用卡额度", 3000, "+1%", "100"),
        ),
    ),
    (
        "三线城市",
        "服饰鞋包",
        "三线城市服饰鞋包",
        metric_rows(
            ("月初信用卡支出", 100, "-30%", "-100"),
            ("月初信用卡分期", 0, "-10%", "-500"),
            ("月初信用卡额度", 1000, "+23%", "+500"),
        ),
    ),
)


def segment_data_cfg(drilled: bool = False) -> dict[str, Any]:
    rows = DRILL_ROWS if drilled else SEGMENT_ROWS
    row_field, column_field = ("type", "level") if drilled else ("level", "group")
    return {
        "fields": {"rows": [row_field], "columns": [column_field], "values": ["value"]},
        "meta": [
            {"field": row_field, "name": "商品类别" if drilled else "收入水平"},
            {"field": column_field, "name": "城市等级" if drilled else "人群"},
        ],
        "data": [
            {row_field: row, column_field: column, "value": {"label": label, "values": [list(metric) for metric in metrics]}}
            for column, row, label, metrics in rows
        ],
    }


def single_population_data_cfg() -> dict[str, Any]:
    data = [
        {
            "type": type_,
            "job": job,
            "age": age,
            "city": city,
            "count": (type_index * 19 + job_index * 13 + age_index * 17 + city_index * 11 + 8) % 101,
        }
        for type_index, type_ in enumerate(("消费偏好", "金融属性", "活跃特征"))
        for job_index, job in enumerate(("互联网", "制造业"))
        for age_index, age in enumerate(("18-29岁", "30-39岁", "40岁以上"))
        for city_index, city in enumerate(("杭州", "上海"))
    ]
    return {
        "fields": {"rows": ["type", "job"], "columns": ["age", "city"], "values": ["count"], "valueInCols": True},
        "meta": [
            {"field": "type", "name": "类别"},
            {"field": "job", "name": "职业"},
            {"field": "age", "name": "年龄分布"},
            {"field": "city", "name": "所在城市"},
            {"field": "count", "name": "数值"},
        ],
        "data": data,
    }


def indicator_comparison_data_cfg() -> dict[str, Any]:
    groups = (("本周指标", 1.0), ("周环比差值", -0.08), ("周环比率", 0.12))
    metrics = ("price", "uv", "pv", "click_uv")
    data = []
    for type_index, type_ in enumerate(("消费", "转化")):
        for job_index, job in enumerate(("核心人群", "潜力人群")):
            for group, factor in groups:
                base = 120 + type_index * 35 + job_index * 22
                data.append(
                    {
                        "type": type_,
                        "job": job,
                        "group": group,
                        **{metric: round((base + metric_index * 47) * factor, 2) for metric_index, metric in enumerate(metrics)},
                    }
                )
    return {
        "fields": {"rows": ["type", "job"], "columns": ["group"], "values": list(metrics), "valueInCols": True},
        "meta": [
            {"field": "type", "name": "类别"},
            {"field": "job", "name": "人群"},
            {"field": "group", "name": "指标分组"},
            {"field": "price", "name": "销售量"},
            {"field": "uv", "name": "搜索 UV"},
            {"field": "pv", "name": "搜索 PV"},
            {"field": "click_uv", "name": "点击 UV"},
        ],
        "data": data,
    }


def multiple_population_data_cfg() -> dict[str, Any]:
    data = []
    for type_index, job_index, age_index, city_index in product(range(2), range(2), range(3), range(2)):
        group_a = 18 + type_index * 13 + job_index * 9 + age_index * 7 + city_index * 5
        group_b = 24 + type_index * 8 + job_index * 11 + age_index * 4 + city_index * 9
        data.append(
            {
                "type": ("消费偏好", "金融属性")[type_index],
                "job": ("互联网", "制造业")[job_index],
                "age": ("18-29岁", "30-39岁", "40岁以上")[age_index],
                "city": ("杭州", "上海")[city_index],
                "people-group-a": group_a,
                "people-group-b": group_b,
                "people-group-delta": group_a - group_b,
            }
        )
    return {
        "fields": {
            "rows": ["type", "job"],
            "columns": ["age", "city"],
            "values": ["people-group-a", "people-group-b", "people-group-delta"],
            "valueInCols": True,
        },
        "meta": [
            {"field": "type", "name": "类别"},
            {"field": "job", "name": "职业"},
            {"field": "age", "name": "年龄分布"},
            {"field": "city", "name": "所在城市"},
            {"field": "people-group-a", "name": "A人群", "formatter": {"function": "s2.percentFormatter"}},
            {"field": "people-group-b", "name": "B人群", "formatter": {"function": "s2.percentFormatter"}},
            {"field": "people-group-delta", "name": "差值", "formatter": {"function": "s2.signedPercentFormatter"}},
        ],
        "data": data,
    }


def tooltip_options(*, actions: bool = False) -> dict[str, Any]:
    return {
        "enable": True,
        "operation": {"hiddenColumns": True},
        "content": {
            "function": "s2.populationTooltip",
            "options": {
                "actions": actions,
                "drillLabel": "下钻",
                "mergeLabel": "合并",
                "detailTitle": "数据详情",
                "pathSeparator": "/",
                "groupSeparator": "，",
                "ratioLabel": "环比率",
                "deltaLabel": "环比差值",
                "mergeHint": "按住 Shift 多选单元格进行人群合并",
            },
        },
    }


POPULATION_OPTIONS: dict[str, dict[str, Any]] = {
    "drill": {
        "tooltip": tooltip_options(actions=True),
        "interaction": {
            "selectedCellsSpotlight": False,
            "hoverHighlight": True,
            "hoverFocus": {"duration": 0},
        },
        "style": {
            "layoutWidthType": "compact",
            "colCell": {"width": {"function": "s2.populationGridColumnWidth"}},
            "dataCell": {"height": 100, "valuesCfg": {"widthPercent": [40, 20, 20, 20]}},
        },
    },
    "single": {
        "tooltip": tooltip_options(),
        "interaction": {
            "selectedCellsSpotlight": False,
            "hoverHighlight": False,
            "hoverFocus": {"duration": 0},
        },
        "style": {"layoutWidthType": "compact", "colCell": {"hideValue": True}},
        "conditions": {
            "text": [{"field": "count", "mapping": {"function": "s2.proportionText"}}],
            "background": [{"field": "count", "mapping": {"function": "s2.proportionBackground"}}],
        },
    },
    "indicator": {
        "tooltip": {"enable": False},
        "showDefaultHeaderActionIcon": False,
        "frozen": {"rowHeader": False},
        "interaction": {"hoverFocus": {"duration": 0}},
        "style": {"layoutWidthType": "compact"},
        "conditions": {
            "text": [{"field": field, "mapping": {"function": "s2.growthText"}} for field in ("price", "uv", "pv", "click_uv")]
        },
        "dataCell": {"function": "s2.comparisonDataCell"},
    },
    "multiple": {
        "tooltip": tooltip_options(),
        "interaction": {
            "selectedCellsSpotlight": True,
            "hoverHighlight": False,
            "hoverFocus": {"duration": 0},
        },
        "style": {"layoutWidthType": "compact"},
        "conditions": {
            "text": [{"field": "people-group-delta", "mapping": {"function": "s2.deltaText"}}],
            "background": [{"field": "people-group-delta", "mapping": {"function": "s2.deltaBackground"}}],
        },
        "colCell": {"function": "s2.populationGroupColCell"},
    },
}


def population_config(
    mode: str,
    drilled: bool = False,
    merged: bool = False,
) -> tuple[dict[str, Any], dict[str, Any], SheetType, str, str]:
    if mode == "single":
        return single_population_data_cfg(), POPULATION_OPTIONS[mode], "pivot", "单人群占比表", "颜色越深表示占比越高"
    if mode == "indicator":
        return indicator_comparison_data_cfg(), POPULATION_OPTIONS[mode], "pivot", "指标对比表", "红色表示上涨，绿色表示下降"
    if mode == "multiple":
        return multiple_population_data_cfg(), POPULATION_OPTIONS[mode], "pivot", "多人群对比表", "对比 A、B 人群并突出显示差值"
    return (
        segment_data_cfg(drilled),
        POPULATION_OPTIONS["drill"],
        "gridAnalysis",
        "分群下钻表",
        (
            "全部 / 下钻结果"
            if drilled
            else "已合并所选单元格，可返回全部恢复原表格"
            if merged
            else "悬浮数据单元格查看详情并选择下钻"
        ),
    )


POPULATION_ANALYSIS_JS = r"""var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.s2 = dacfuncs.s2 || {};
var s2PopulationHelpers = {};
s2PopulationHelpers.clamp = function (value, min, max) { return Math.min(max, Math.max(min, value)); };
s2PopulationHelpers.finiteNumber = function (value) {
    var number = Number(value);
    return Number.isFinite(number) ? number : null;
};
s2PopulationHelpers.scaleIndex = function (value, min, max, steps) {
    var number = s2PopulationHelpers.finiteNumber(value);
    if (number === null) return 0;
    return Math.min(steps - 1, Math.floor(s2PopulationHelpers.clamp((number - min) / (max - min), 0, 1) * steps));
};
s2PopulationHelpers.formatPercent = function (value, signed) {
    var number = s2PopulationHelpers.finiteNumber(value);
    if (number === null) return String(value);
    return `${signed && number > 0 ? '+' : ''}${number}${number === 0 ? '' : '%'}`;
};
s2PopulationHelpers.appendText = function (parent, text, style) {
    var node = document.createElement('div');
    node.textContent = String(text);
    Object.assign(node.style, style || {});
    parent.appendChild(node);
    return node;
};
s2PopulationHelpers.appendDivider = function (root, token) {
    var divider = document.createElement('div');
    divider.style.borderTop = `1px solid ${token.colorSplit}`;
    divider.style.margin = '8px -12px';
    root.appendChild(divider);
};
s2PopulationHelpers.hierarchyValues = function (items) {
    return (Array.isArray(items) ? items : []).map(function (item) {
        return item && item.value !== undefined ? item.value : null;
    }).filter(function (value) { return value !== null && value !== undefined && value !== ''; });
};
s2PopulationHelpers.queryValues = function (query, fieldOrder) {
    query = query || {};
    var keys = Array.isArray(fieldOrder) && fieldOrder.length ? fieldOrder : Object.keys(query);
    return keys.filter(function (key) {
        return !key.startsWith('$$') && query[key] !== null && query[key] !== undefined && query[key] !== '';
    }).map(function (key) { return query[key]; });
};
s2PopulationHelpers.functionCall = function (argsLike) {
    var args = Array.from(argsLike);
    return { args: args.slice(0, -2), context: args[args.length - 1] };
};
s2PopulationHelpers.deltaStyle = function (value, token) {
    var number = s2PopulationHelpers.finiteNumber(value);
    if (number === null || number === 0) return { background: token.colorFillSecondary, text: token.colorText };
    var negative = number < 0;
    var limit = negative ? 50 : 100;
    var index = s2PopulationHelpers.scaleIndex(Math.abs(number), 0, limit, 6);
    var colors = negative
        ? [token.colorSuccessBg, token.colorSuccessBgHover, token.colorSuccessBorder, token.colorSuccessBorderHover, token.colorSuccessHover, token.colorSuccess]
        : [token.colorErrorBg, token.colorErrorBgHover, token.colorErrorBorder, token.colorErrorBorderHover, token.colorErrorHover, token.colorError];
    return { background: colors[index], text: index >= 4 ? token.colorTextLightSolid : token.colorText };
};

dacfuncs.s2.percentFormatter = function (value) { return s2PopulationHelpers.formatPercent(value, false); };
dacfuncs.s2.signedPercentFormatter = function (value) { return s2PopulationHelpers.formatPercent(value, true); };
dacfuncs.s2.growthText = function (value, _cellInfo, _cell, _options, context) {
    var number = s2PopulationHelpers.finiteNumber(value);
    if (number === null || number === 0) return {};
    return { fill: number > 0 ? context.token.colorError : context.token.colorSuccess };
};
dacfuncs.s2.proportionBackground = function (value) {
    var colors = ['#b8e1ff', '#b4d3fb', '#7daaff', '#5b8ff9', '#3d76dd', '#085ec0', '#0756ae', '#0047a5', '#00318a', '#001d70'];
    return { fill: colors[s2PopulationHelpers.scaleIndex(value, 0, 100, colors.length)] };
};
dacfuncs.s2.proportionText = function (value, _cellInfo, _cell, _options, context) {
    return { fill: s2PopulationHelpers.scaleIndex(value, 0, 100, 10) >= 5 ? context.token.colorTextLightSolid : context.token.colorText };
};
dacfuncs.s2.deltaBackground = function (value, _cellInfo, _cell, _options, context) {
    return { fill: s2PopulationHelpers.deltaStyle(value, context.token).background };
};
dacfuncs.s2.deltaText = function (value, _cellInfo, _cell, _options, context) {
    return { fill: s2PopulationHelpers.deltaStyle(value, context.token).text };
};

dacfuncs.s2.populationTooltip = function (cell, defaultOptions, options, context) {
    var token = context.token;
    var meta = cell && cell.getMeta ? cell.getMeta() : {};
    var fieldValue = meta.fieldValue !== undefined ? meta.fieldValue : meta.value;
    var root = document.createElement('div');
    root.style.minWidth = '280px'; root.style.maxWidth = '520px'; root.style.padding = '12px';
    root.style.boxSizing = 'border-box'; root.style.overflow = 'hidden'; root.style.borderRadius = `${token.borderRadiusSM}px`;
    root.style.color = token.colorText; root.style.background = token.colorBgElevated; root.style.fontFamily = token.fontFamily;
    root.style.fontSize = `${token.fontSizeSM}px`;
    if (options.actions && fieldValue && Array.isArray(fieldValue.values)) {
        var actions = document.createElement('div'); actions.style.display = 'grid'; actions.style.gridTemplateColumns = '1fr 1fr';
        actions.style.margin = '-8px -12px 8px'; actions.style.borderBottom = `1px solid ${token.colorSplit}`;
        var addAction = function (label, handler) {
            var button = document.createElement('button'); button.type = 'button'; button.textContent = label;
            Object.assign(button.style, { padding: '10px 12px', border: '0', background: 'transparent', color: token.colorTextSecondary, cursor: 'pointer' });
            button.addEventListener('click', function (event) { event.stopPropagation(); handler(); }); actions.appendChild(button);
        };
        addAction(options.drillLabel, function () { context.emit('tooltip:action', { action: 'drillDown', cell: context.normalizeCell(cell) }); });
        addAction(options.mergeLabel, function () {
            var spreadsheet = cell.spreadsheet;
            var before = spreadsheet && Array.isArray(spreadsheet.options.mergedCellsInfo)
                ? spreadsheet.options.mergedCellsInfo.length
                : 0;
            if (spreadsheet && spreadsheet.interaction) spreadsheet.interaction.mergeCells();
            var after = spreadsheet && Array.isArray(spreadsheet.options.mergedCellsInfo)
                ? spreadsheet.options.mergedCellsInfo.length
                : 0;
            context.emit('tooltip:action', {
                action: after > before ? 'merge' : 'mergeRejected',
                mergedCount: after,
                cell: context.normalizeCell(cell)
            });
        });
        root.appendChild(actions);
        s2PopulationHelpers.appendText(root, fieldValue.label, { fontWeight: String(token.fontWeightStrong), marginBottom: '8px' });
        fieldValue.values.forEach(function (item) {
            var row = document.createElement('div'); row.style.display = 'grid'; row.style.gridTemplateColumns = 'minmax(120px, 1fr) auto'; row.style.gap = '16px'; row.style.padding = '3px 0';
            s2PopulationHelpers.appendText(row, item[0], { color: token.colorTextSecondary });
            s2PopulationHelpers.appendText(row, `${item[1]} | ${options.ratioLabel}: ${item[2]} | ${options.deltaLabel}: ${item[3]}`, { textAlign: 'right' }); root.appendChild(row);
        });
        s2PopulationHelpers.appendDivider(root, token); s2PopulationHelpers.appendText(root, options.mergeHint, { color: token.colorTextTertiary, fontSize: `${token.fontSizeSM}px` }); return root;
    }
    var tooltipData = defaultOptions && defaultOptions.data ? defaultOptions.data : {};
    var headInfo = tooltipData.headInfo || {};
    var spreadsheet = cell && cell.spreadsheet;
    var fields = spreadsheet && spreadsheet.dataCfg && spreadsheet.dataCfg.fields ? spreadsheet.dataCfg.fields : {};
    var columnPath = s2PopulationHelpers.hierarchyValues(headInfo.cols);
    var rowPath = s2PopulationHelpers.hierarchyValues(headInfo.rows);
    if (!columnPath.length) columnPath = s2PopulationHelpers.queryValues(meta.colQuery, fields.columns);
    if (!rowPath.length) rowPath = s2PopulationHelpers.queryValues(meta.rowQuery, fields.rows);
    var tooltipTitle = [columnPath.join(options.pathSeparator), rowPath.join(options.pathSeparator)]
        .filter(Boolean).join(options.groupSeparator) || options.detailTitle;
    s2PopulationHelpers.appendText(root, tooltipTitle, { color: token.colorTextSecondary, lineHeight: `${token.lineHeightSM}`, whiteSpace: 'nowrap' });
    s2PopulationHelpers.appendDivider(root, token);
    var details = Array.isArray(tooltipData.details) ? tooltipData.details : [];
    var addDetail = function (name, value) {
        var row = document.createElement('div');
        Object.assign(row.style, { display: 'grid', gridTemplateColumns: 'minmax(80px, 1fr) auto', gap: '24px', alignItems: 'center', lineHeight: `${token.lineHeight}` });
        s2PopulationHelpers.appendText(row, name, { color: token.colorTextSecondary });
        s2PopulationHelpers.appendText(row, value, { color: token.colorText, textAlign: 'right' });
        root.appendChild(row);
    };
    if (details.length) {
        details.forEach(function (detail) {
            addDetail(detail.name, detail.value);
        });
    } else {
        var valueField = meta.valueField || meta.field;
        var fieldMeta = spreadsheet && spreadsheet.dataCfg && Array.isArray(spreadsheet.dataCfg.meta)
            ? spreadsheet.dataCfg.meta.find(function (item) { return item.field === valueField; })
            : null;
        addDetail(fieldMeta && fieldMeta.name ? fieldMeta.name : valueField || options.detailTitle, cell && cell.getActualText ? cell.getActualText() : fieldValue);
    }
    return root;
};

dacfuncs.s2.populationGridColumnWidth = function (node) {
    var spreadsheet = node.spreadsheet;
    var dataTheme = spreadsheet.theme.dataCell;
    var colTheme = spreadsheet.theme.colCell;
    var ratios = spreadsheet.options.style.dataCell.valuesCfg.widthPercent.map(function (value) {
        return value > 1 ? value / 100 : value;
    });
    var valueField = spreadsheet.dataCfg.fields.values[0];
    var contentWidth = 0;
    spreadsheet.dataCfg.data.forEach(function (record) {
        if (!spreadsheet.dataCfg.fields.columns.every(function (field) {
            return !node.query || !(field in node.query) || record[field] === node.query[field];
        })) return;
        var value = record[valueField];
        contentWidth = Math.max(contentWidth, spreadsheet.measureTextWidth(value.label, dataTheme.bolderText));
        value.values.forEach(function (row) {
            row.forEach(function (text, index) {
                var textWidth = Math.max(
                    spreadsheet.measureTextWidth(String(text), dataTheme.text),
                    spreadsheet.measureTextWidth(String(text), dataTheme.bolderText),
                    spreadsheet.measureTextWidth(String(text), dataTheme.minorText)
                );
                // S2 reserves icon space even when this metric has no icon condition.
                contentWidth = Math.max(contentWidth, (textWidth + dataTheme.icon.size + dataTheme.icon.margin.left + 1) / ratios[index]);
            });
        });
    });
    var dataPadding = dataTheme.cell.padding;
    var colPadding = colTheme.cell.padding;
    return Math.ceil(Math.max(
        contentWidth + dataPadding.left + dataPadding.right + dataTheme.cell.verticalBorderWidth * 2,
        spreadsheet.measureTextWidth(node.value, colTheme.bolderText) + colPadding.left + colPadding.right
    ) + 1);
};

dacfuncs.s2.comparisonDataCell = function () {
    var call = s2PopulationHelpers.functionCall(arguments); var context = call.context; var viewMeta = call.args[0]; var spreadsheet = call.args[1];
    class ComparisonDataCell extends context.DataCell {
        initCell() {
            super.initCell(); var valueLength = this.spreadsheet.dataCfg.fields.values.length; if (this.meta.colIndex % valueLength !== 0) return;
            var style = this.getStyle().cell;
            this.appendChild(new context.Line({ style: { x1: this.meta.x, y1: this.meta.y, x2: this.meta.x, y2: this.meta.y + this.meta.height, stroke: context.token.colorPrimary, lineWidth: Math.max(2, style.verticalBorderWidth || 1), opacity: 0.65 }}));
        }
    }
    return new ComparisonDataCell(viewMeta, spreadsheet);
};
dacfuncs.s2.populationGroupColCell = function () {
    var call = s2PopulationHelpers.functionCall(arguments); var context = call.context; var node = call.args[0]; var spreadsheet = call.args[1]; var rest = call.args.slice(2);
    class PopulationGroupColCell extends context.ColCell {
        initCell() {
            super.initCell(); var fill = this.meta.value === 'people-group-a' ? '#6385f1' : this.meta.value === 'people-group-b' ? '#74d59d' : null;
            if (!fill || !this.textShape) return; var box = this.textShape.getBBox();
            this.appendChild(new context.Rect({ style: { x: box.x - 7, y: box.y, width: 4, height: box.height, fill: fill }}));
        }
    }
    return new PopulationGroupColCell(node, spreadsheet, ...rest);
};"""


POPULATION_CALLBACK = """
# population_config uses these named Function Props:
# {"function": "s2.percentFormatter"}
# {"function": "s2.populationGridColumnWidth"}
# {"function": "s2.signedPercentFormatter"}
# {"function": "s2.growthText"}
# {"function": "s2.proportionBackground"}
# {"function": "s2.proportionText"}
# {"function": "s2.deltaBackground"}
# {"function": "s2.deltaText"}
# {"function": "s2.populationTooltip"}
# {"function": "s2.comparisonDataCell"}
# {"function": "s2.populationGroupColCell"}
@app.callback(
    Output("sheet-population-sheet", "dataCfg"),
    Output("sheet-population-sheet", "options"),
    Output("sheet-population-sheet", "sheetType"),
    Output("sheet-population-title", "children"),
    Output("sheet-population-context", "children"),
    Output("sheet-population-reset", "disabled"),
    Output("sheet-population-sheet", "key"),
    Output("sheet-population-state", "data"),
    Input("sheet-population-mode", "value"),
    Input("sheet-population-sheet", "eventData"),
    Input("sheet-population-reset", "n_clicks"),
    State("sheet-population-state", "data"),
)
def update_population_analysis(mode, event_data, _reset, state):
    state = state or {}
    drilled = bool(state.get("drilled"))
    merged = bool(state.get("merged"))
    revision = state.get("revision", 0)
    revision = revision if isinstance(revision, int) else 0
    detail = (event_data or {}).get("detail") or {}
    if ctx.triggered_id == "sheet-population-mode":
        drilled = False
        merged = False
        revision += 1
    elif mode != "drill":
        drilled = False
        merged = False
    elif ctx.triggered_id == "sheet-population-reset":
        drilled = False
        merged = False
        revision += 1
    elif (
        ctx.triggered_id == "sheet-population-sheet"
        and (event_data or {}).get("name") == "tooltip:action"
        and detail.get("action") == "drillDown"
    ):
        drilled = True
        merged = False
        revision += 1
    elif (
        ctx.triggered_id == "sheet-population-sheet"
        and (event_data or {}).get("name") == "tooltip:action"
        and detail.get("action") == "merge"
    ):
        merged = True
    data_cfg, options, sheet_type, title, context = population_config(mode, drilled, merged)
    can_reset = mode == "drill" and (drilled or merged)
    return (
        data_cfg,
        options,
        sheet_type,
        title,
        context,
        not can_reset,
        f"sheet-population-{revision}",
        {"drilled": drilled, "merged": merged, "revision": revision},
    )
"""
