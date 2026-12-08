from __future__ import annotations

from calendar import monthrange
from datetime import date, datetime, time, timedelta
from typing import Any, Literal

from dash import html

import dash_antd_components as dac

from ....callbacks.data_entry.date_picker import EXTERNAL_PANEL_CALLBACK
from ...spec import DemoSpec

DATE_VALUE = "2026-07-30"
RANGE_VALUE = ["2026-07-24", "2026-07-30"]


def shift_month(value: date, offset: int) -> date:
    month_index = value.year * 12 + value.month - 1 + offset
    year, zero_based_month = divmod(month_index, 12)
    month = zero_based_month + 1
    return value.replace(
        year=year,
        month=month,
        day=min(value.day, monthrange(year, month)[1]),
    )


def basic():
    picker_modes: tuple[Literal["date", "week", "month", "quarter", "year"], ...] = (
        "date",
        "week",
        "month",
        "quarter",
        "year",
    )
    return dac.Flex(
        [dac.DatePicker(picker=picker) for picker in picker_modes],
        vertical=True,
        gap="small",
        align="start",
    )


def range_picker():
    return dac.Space(
        [
            dac.DateRangePicker(),
            dac.DateRangePicker(showTime=True),
            dac.DateRangePicker(picker="week"),
            dac.DateRangePicker(picker="month"),
            dac.DateRangePicker(picker="quarter"),
            dac.DateRangePicker(picker="year"),
        ],
        vertical=True,
        size=12,
        className="w-full",
    )


def multiple():
    values = ["2026-07-01", "2026-07-03", "2026-07-05"]
    return dac.Flex(
        [
            dac.DatePicker(multiple=True, value=values, size="small"),
            dac.DatePicker(multiple=True, value=values),
            dac.DatePicker(multiple=True, value=values, size="large"),
        ],
        vertical=True,
        gap="small",
        align="start",
    )


def need_confirm():
    return dac.DatePicker(needConfirm=True)


def switchable():
    return dac.Space(
        [
            dac.Segmented(
                id="date-picker-switch-type",
                value="date",
                options=[
                    {"label": "时间", "value": "time"},
                    {"label": "日期", "value": "date"},
                    {"label": "周", "value": "week"},
                    {"label": "月", "value": "month"},
                    {"label": "季度", "value": "quarter"},
                    {"label": "年", "value": "year"},
                ],
            ),
            html.Div(dac.DatePicker(), id="date-picker-switch-output"),
        ],
        wrap=True,
    )


def formats():
    return dac.Space(
        [
            dac.DatePicker(value="2015/01/01", format="YYYY/MM/DD"),
            dac.DatePicker(value="01/01/2015", format=["DD/MM/YYYY", "DD/MM/YY", "DD-MM-YYYY"]),
            dac.DatePicker(value="2015/01", format="YYYY/MM", picker="month"),
            dac.DatePicker(
                value="2026-07-20",
                format={"function": "datePicker.customWeekStartEndFormat"},
                picker="week",
            ),
            dac.DateRangePicker(value=["2015/01/01", "2015/01/01"], format="YYYY/MM/DD"),
            dac.DatePicker(value="2015-01-01", format={"function": "datePicker.customFormat"}),
        ],
        vertical=True,
        size=12,
        className="w-full",
    )


def date_time():
    return dac.Space(
        [
            dac.DatePicker(
                value="2026-07-30 14:30:00",
                showTime=True,
                format="YYYY-MM-DD HH:mm:ss",
            ),
            dac.DateRangePicker(
                value=["2026-07-30 09:00", "2026-07-30 18:00"],
                showTime={"format": "HH:mm"},
                format="YYYY-MM-DD HH:mm",
            ),
        ],
        vertical=True,
        size=12,
    )


def mask_format():
    return dac.Space(
        [
            dac.DatePicker(format={"format": "YYYY-MM-DD", "type": "mask"}),
            dac.DatePicker(
                format={"format": "YYYY-MM-DD HH:mm:ss", "type": "mask"},
                showTime=True,
            ),
        ],
        vertical=True,
    )


def date_limits():
    return dac.Space(
        [
            dac.DatePicker(
                value="2019-09-03",
                minDate="2019-08-01",
                maxDate="2020-10-31",
            ),
            dac.DateRangePicker(
                value=["2019-09-03", "2019-11-22"],
                minDate="2019-06-01",
                maxDate="2020-06-30",
            ),
        ],
        vertical=True,
    )


def disabled():
    return dac.Space(
        [
            dac.DatePicker(value="2015-06-06", disabled=True),
            dac.DatePicker(picker="month", value="2015-06", disabled=True),
            dac.DateRangePicker(value=["2015-06-06", "2015-06-08"], disabled=True),
        ],
        vertical=True,
        size=12,
    )


def disabled_date_time():
    return dac.Space(
        [
            dac.DatePicker(
                format="YYYY-MM-DD HH:mm:ss",
                disabledDate={"function": "datePicker.disablePastDate"},
                disabledTime={"function": "datePicker.disabledDateTime"},
                showTime=True,
            ),
            dac.DatePicker(
                picker="month",
                disabledDate={"function": "datePicker.disablePastMonth"},
            ),
            dac.DateRangePicker(disabledDate={"function": "datePicker.disablePastDate"}),
            dac.DateRangePicker(
                disabledDate={"function": "datePicker.disablePastDate"},
                disabledTime={"function": "datePicker.disabledRangeTime"},
                showTime={"hideDisabledOptions": True},
                format="YYYY-MM-DD HH:mm:ss",
            ),
        ],
        vertical=True,
        size=12,
    )


def allow_empty():
    return dac.DateRangePicker(
        placeholder=["开始日期", "至今"],
        allowEmpty=[False, True],
    )


def limited_range():
    return dac.Space(
        [
            dac.Title("7 天范围", level=5),
            dac.DateRangePicker(disabledDate={"function": "datePicker.disabled7Days"}),
            dac.Title("6 个月范围", level=5),
            dac.DateRangePicker(
                picker="month",
                disabledDate={"function": "datePicker.disabled6Months"},
            ),
        ],
        vertical=True,
    )


def presets():
    current_range_aria: dict[str, Any] = {"aria-label": "当前时间至今日结束"}
    today = date.today()
    now = datetime.now().replace(microsecond=0)
    end_of_day = datetime.combine(today, time(23, 59, 59))
    range_presets = [
        {"label": "最近 7 天", "value": [today - timedelta(days=7), today]},
        {"label": "最近 14 天", "value": [today - timedelta(days=14), today]},
        {"label": "最近 30 天", "value": [today - timedelta(days=30), today]},
        {"label": "最近 90 天", "value": [today - timedelta(days=90), today]},
    ]

    return dac.Space(
        [
            dac.DatePicker(
                presets=[
                    {"label": "昨天", "value": today - timedelta(days=1)},
                    {"label": "上周", "value": today - timedelta(days=7)},
                    {"label": "上个月", "value": shift_month(today, -1)},
                ]
            ),
            dac.DateRangePicker(presets=range_presets),
            dac.DateRangePicker(
                presets=[
                    {
                        "label": html.Span(
                            "现在 ~ 今日结束",
                            **current_range_aria,
                        ),
                        "value": [now, end_of_day],
                    },
                    *range_presets,
                ],
                showTime=True,
                format="YYYY/MM/DD HH:mm:ss",
            ),
        ],
        vertical=True,
        size=12,
    )


def footer():
    return dac.Space(
        [
            dac.DatePicker(renderExtraFooter=html.Span("额外的页脚内容")),
            dac.DatePicker(renderExtraFooter=html.Span("额外的页脚内容"), showTime=True),
            dac.DateRangePicker(renderExtraFooter=html.Span("额外的页脚内容")),
            dac.DateRangePicker(renderExtraFooter=html.Span("额外的页脚内容"), showTime=True),
            dac.DatePicker(renderExtraFooter=html.Span("额外的页脚内容"), picker="month"),
        ],
        vertical=True,
        size=12,
        className="w-full",
    )


def sizes():
    return dac.Space(
        [
            dac.DatePicker(size="large"),
            dac.DatePicker(),
            dac.DatePicker(size="small"),
            dac.DateRangePicker(size="large"),
            dac.DateRangePicker(),
            dac.DateRangePicker(size="small"),
        ],
        vertical=True,
        size=12,
    )


def status():
    return dac.Space(
        [
            dac.DatePicker(status="error", style={"width": "100%"}),
            dac.DatePicker(status="warning", style={"width": "100%"}),
            dac.DateRangePicker(status="error", style={"width": "100%"}),
            dac.DateRangePicker(status="warning", style={"width": "100%"}),
        ],
        vertical=True,
        className="w-full",
    )


def variants():
    variants_: tuple[Literal["outlined", "filled", "borderless", "underlined"], ...] = (
        "outlined",
        "filled",
        "borderless",
        "underlined",
    )
    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.DatePicker(placeholder=variant.title(), variant=variant),
                    dac.DateRangePicker(
                        placeholder=[f"{variant.title()} 开始", f"{variant.title()} 结束"],
                        variant=variant,
                    ),
                ],
                gap="small",
                wrap=True,
            )
            for variant in variants_
        ],
        vertical=True,
        gap="small",
    )


def semantic_style():
    return dac.Flex(
        [
            dac.DatePicker(
                placeholder="对象样式",
                classNames={"root": "w-52"},
                styles={
                    "input": {"fontStyle": "italic"},
                    "suffix": {"opacity": 0.85},
                },
            ),
            dac.DatePicker(
                placeholder="Python 样式",
                size="large",
                classNames={"root": "w-52"},
                styles={
                    "root": {"borderColor": "var(--ant-purple-6)"},
                    "input": {"fontStyle": "italic"},
                    "popup": {"container": {"border": "1px solid var(--ant-color-primary-border)", "borderRadius": 8}},
                },
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


def placement():
    placements: tuple[Literal["topLeft", "topRight", "bottomLeft", "bottomRight"], ...] = (
        "topLeft",
        "topRight",
        "bottomLeft",
        "bottomRight",
    )
    return dac.Flex(
        [dac.DatePicker(placement=item, placeholder=item) for item in placements],
        wrap=True,
        gap="small",
    )


def custom_cells():
    return dac.Flex(
        [
            dac.DatePicker(defaultValue=DATE_VALUE, cellRender={"function": "dataEntryDate.cell"}),
            dac.DateRangePicker(
                showTime=True,
                cellRender={"function": "dataEntryDate.cell"},
                defaultPickerValue=RANGE_VALUE,
            ),
        ],
        gap="small",
        wrap=True,
    )


def custom_panel():
    return dac.DatePicker(
        defaultValue=DATE_VALUE,
        showNow=False,
        inputReadOnly=True,
        components={
            "date": {
                "function": "dataEntryDate.daySlider",
                "options": {"label": "选择一年中的日期", "confirm": "确认日期"},
            },
        },
    )


def external_panel():
    today = date.today()
    examples = []
    for name, label, presets, picker, value in (
        ("single", "日期选择器", [("0", "今天"), ("1", "明天")], dac.DatePicker, str(today)),
        (
            "range",
            "范围选择器",
            [("7", "未来 7 天"), ("30", "未来 30 天")],
            dac.DateRangePicker,
            f"{today} ~ {today + timedelta(days=1)}",
        ),
    ):
        id_ = f"date-external-{name}"
        items: list[dac.Dropdown.MenuItems] = [{"key": key, "label": text} for key, text in presets]
        items.append({"key": "custom", "label": "自定义日期"})
        examples.append(
            dac.Flex(
                [
                    html.Span(label),
                    html.Div(
                        [
                            dac.Dropdown(
                                dac.Button([html.Span(value, id=f"{id_}-label"), dac.Icon(icon="down-outlined")]),
                                id=f"{id_}-menu",
                                trigger=["click"],
                                menu={"items": items},
                            ),
                            picker(
                                id=id_,
                                open=False,
                                allowClear=False,
                                tabIndex=-1,
                                style={
                                    "position": "absolute",
                                    "bottom": 0,
                                    "insetInlineStart": 0,
                                    "opacity": 0,
                                    "pointerEvents": "none",
                                },
                            ),
                        ],
                        style={"position": "relative"},
                    ),
                ],
                vertical=True,
                gap="small",
                align="flex-start",
            ),
        )
    return dac.Flex(examples, wrap=True, gap="large")


def buddhist_era():
    buddhist_locale = {"lang": {"yearFormat": "BBBB", "cellYearFormat": "BBBB"}}
    return dac.Flex(
        [
            dac.DatePicker(
                defaultValue="2024-01-01",
                inputReadOnly=True,
                locale=buddhist_locale,
                format={"function": "dataEntryDate.buddhistDate"},
            ),
            dac.DatePicker(
                defaultValue="2024-01-01 13:30:00",
                inputReadOnly=True,
                locale=buddhist_locale,
                showTime=True,
                format={"function": "dataEntryDate.buddhistTime"},
            ),
        ],
        gap="small",
        wrap=True,
    )


def prefix_suffix():
    return dac.Flex(
        [
            dac.DatePicker(prefix="日期", suffix=dac.Icon(icon="smile-outlined")),
            dac.DateRangePicker(prefix="范围", suffix=dac.Icon(icon="calendar-outlined")),
        ],
        gap="small",
        wrap=True,
    )


def locale():
    return dac.Space(
        [
            dac.DateRangePicker(picker="week", value=["2026-30周", "2026-31周"]),
            dac.ConfigProvider(
                dac.DateRangePicker(picker="week", value=["2026-30th", "2026-31st"]),
                locale="en-us",
            ),
        ],
        vertical=True,
        size=12,
    )


def dash_state():
    return dac.Flex(
        [
            dac.DatePicker(
                id="date-picker-state",
                value=DATE_VALUE,
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                open=False,
                allowClear=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "value='2026-07-30'\nopen=False",
                            id="date-picker-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
            dac.DateRangePicker(
                id="date-range-picker-state",
                value=RANGE_VALUE,
                persistence=True,
                persisted_props=["value"],
                persistence_type="local",
                open=False,
                allowClear=True,
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Highlight(
                            "value=['2026-07-24', '2026-07-30']\nopen=False",
                            id="date-range-picker-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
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


DATE_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.datePicker = dacfuncs.datePicker || {};

dacfuncs.datePicker.customFormat = value =>
    `custom format: ${value.format("YYYY/MM/DD")}`;

dacfuncs.datePicker.customWeekStartEndFormat = value =>
    `${value.startOf("week").format("MM/DD")} ~ ${value.endOf("week").format("MM/DD")}`;

dacfuncs.datePicker.disablePastDate = current =>
    Boolean(current && current.endOf("day").valueOf() < Date.now());

dacfuncs.datePicker.disablePastMonth = current =>
    Boolean(current && current.endOf("month").valueOf() < Date.now());

dacfuncs.datePicker.disabledDateTime = () => ({
    disabledHours: () => Array.from({ length: 20 }, (_, index) => index + 4),
    disabledMinutes: () => Array.from({ length: 30 }, (_, index) => index + 30),
    disabledSeconds: () => [55, 56]
});

dacfuncs.datePicker.disabledRangeTime = (_, type) => ({
    disabledHours: () => type === "start"
        ? Array.from({ length: 20 }, (_, index) => index + 4)
        : [20, 21, 22, 23],
    disabledMinutes: () => type === "start"
        ? Array.from({ length: 30 }, (_, index) => index + 30)
        : Array.from({ length: 31 }, (_, index) => index),
    disabledSeconds: () => [55, 56]
});

dacfuncs.datePicker.disabled7Days = (current, info) => {
    const from = info && info.from;
    if (!from) return false;
    const type = info.type;
    const minDate = from.add(-6, "day");
    const maxDate = from.add(6, "day");
    if (type === "year") {
        return current.year() < minDate.year() || current.year() > maxDate.year();
    }
    if (type === "month") {
        const month = current.year() * 12 + current.month();
        return month < minDate.year() * 12 + minDate.month()
            || month > maxDate.year() * 12 + maxDate.month();
    }
    return Math.abs(current.diff(from, "day")) >= 7;
};

dacfuncs.datePicker.disabled6Months = (current, info) => {
    const from = info && info.from;
    if (!from) return false;
    const minDate = from.add(-5, "month");
    const maxDate = from.add(5, "month");
    if (info.type === "year") {
        return current.year() < minDate.year() || current.year() > maxDate.year();
    }
    const month = current.year() * 12 + current.month();
    return month < minDate.year() * 12 + minDate.month()
        || month > maxDate.year() * 12 + maxDate.month();
};




"""

CUSTOM_DATE_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.dataEntryDate = dacfuncs.dataEntryDate || {};

function DaySlider({panel, labels}) {
    const base = panel.value || panel.pickerValue || panel.pickerDate;
    const [offset, setOffset] = React.useState(null);
    if (!base) return null;
    const first = base.startOf("year");
    const day = first.add(offset ?? base.diff(first, "day"), "day");
    const {Button, Flex, Slider} = window.dash_antd_components;
    return React.createElement(Flex, {vertical: true, gap: "small", style: {width: 260, padding: 16}},
        React.createElement("label", {id: "date-entry-slider-label"}, labels.label),
        React.createElement(Slider, {
            min: 0, max: first.add(1, "year").diff(first, "day") - 1, value: day.diff(first, "day"),
            ariaLabelledByForHandle: "date-entry-slider-label",
            setProps: update => {
                if (update.value === undefined) return;
                setOffset(update.value);
                panel.onHover?.(first.add(update.value, "day"));
            },
        }),
        React.createElement("output", null, day.format("YYYY-MM-DD")),
        React.createElement(Button, {type: "primary", onClick: () => panel.onSelect(day)}, labels.confirm));
}

dacfuncs.dataEntryDate.cell = function (current, info) {
    const marked = (info.type === "date" && current.date() === 1) ||
        (info.type === "time" && info.subType === "minute" && Number(current) % 15 === 0);
    if (!marked) return info.originNode;
    return React.cloneElement(info.originNode, {style: {...info.originNode.props.style,
        outline: "1px solid var(--ant-color-primary, #1677ff)", outlineOffset: -2, borderRadius: 4}});
};

dacfuncs.dataEntryDate.daySlider = function (panel, labels) {
    return React.createElement(DaySlider, {panel, labels});
};

dacfuncs.dataEntryDate.buddhistDate = function (value) {
    return value.format("BBBB-MM-DD");
};

dacfuncs.dataEntryDate.buddhistTime = function (value) {
    return value.format("BBBB-MM-DD HH:mm:ss");
};
"""

SWITCH_CALLBACK = """
@app.callback(
    Output("date-picker-switch-output", "children"),
    Input("date-picker-switch-type", "value"),
)
def switch_picker_type(picker):
    if picker == "time":
        return dac.TimePicker()
    return dac.DatePicker(picker=picker)
"""

STATE_CALLBACK = """
@app.callback(
    Output("date-picker-state-output", "code"),
    Input("date-picker-state", "value"),
    Input("date-picker-state", "open"),
)
def show_date_picker_state(value, open_):
    return f"value={value!r}\\nopen={open_!r}"


@app.callback(
    Output("date-range-picker-state-output", "code"),
    Input("date-range-picker-state", "value"),
    Input("date-range-picker-state", "open"),
)
def show_date_range_picker_state(value, open_):
    return f"value={value!r}\\nopen={open_!r}"
"""

DEMOS = (
    DemoSpec("date-picker-basic", "date-picker", "基本", "最简单的日期选择器用法。", basic),
    DemoSpec("date-picker-range", "date-picker", "范围选择器", "使用 DateRangePicker 选择日期或时间范围。", range_picker),
    DemoSpec(
        "date-picker-multiple", "date-picker", "多选", "DatePicker 支持选择多个日期，但不能与 showTime 同时使用。", multiple
    ),
    DemoSpec("date-picker-confirm", "date-picker", "选择确认", "通过 needConfirm 要求用户显式确认选择。", need_confirm),
    DemoSpec(
        "date-picker-switchable",
        "date-picker",
        "切换不同的选择器",
        "使用 Dash 回调在时间、日期、周、月、季度和年选择器之间切换。",
        switchable,
        python_callback=SWITCH_CALLBACK,
    ),
    DemoSpec(
        "date-picker-format",
        "date-picker",
        "日期格式",
        "支持字符串、格式列表、遮罩对象和命名浏览器函数。",
        formats,
        javascript=DATE_JS,
    ),
    DemoSpec("date-picker-time", "date-picker", "日期时间选择", "通过 showTime 增加时间选择。", date_time),
    DemoSpec("date-picker-mask", "date-picker", "格式对齐", "使用 mask 格式辅助键盘输入日期。", mask_format),
    DemoSpec("date-picker-limits", "date-picker", "日期限定范围", "minDate 和 maxDate 同时限制选择值与面板导航。", date_limits),
    DemoSpec("date-picker-disabled", "date-picker", "禁用", "禁用单日期、月份和范围选择器。", disabled),
    DemoSpec(
        "date-picker-disabled-date",
        "date-picker",
        "不可选择日期和时间",
        "通过命名浏览器函数配置 disabledDate 和 disabledTime。",
        disabled_date_time,
        javascript=DATE_JS,
    ),
    DemoSpec("date-picker-allow-empty", "date-picker", "允许留空", "范围选择器可允许结束日期为空。", allow_empty),
    DemoSpec(
        "date-picker-limited-range",
        "date-picker",
        "选择不超过一定的范围",
        "disabledDate 可使用 info.from 动态限制范围长度。",
        limited_range,
        javascript=DATE_JS,
    ),
    DemoSpec(
        "date-picker-presets",
        "date-picker",
        "预设范围",
        "presets 支持 Python 日期对象和 Dash 子组件标签，可提供动态生成的常用日期和日期范围。",
        presets,
    ),
    DemoSpec(
        "date-picker-footer",
        "date-picker",
        "额外的页脚",
        "通过 ReactNode 直接渲染扩展内容。",
        footer,
    ),
    DemoSpec("date-picker-size", "date-picker", "三种大小", "提供大、默认和小三种尺寸。", sizes),
    DemoSpec(
        "date-picker-custom-cells",
        "date-picker",
        "定制单元格",
        "标记每月第一天和每刻钟，同时保留原有的选择交互。",
        custom_cells,
        javascript=CUSTOM_DATE_JS,
    ),
    DemoSpec(
        "date-picker-custom-panel",
        "date-picker",
        "定制面板",
        "使用滑块替换日期面板，选择一年中的任意一天。",
        custom_panel,
        javascript=CUSTOM_DATE_JS,
    ),
    DemoSpec(
        "date-picker-external-panel",
        "date-picker",
        "外部使用面板",
        "从下拉菜单选择预设，或打开独立的日期和范围面板。",
        external_panel,
        python_callback=EXTERNAL_PANEL_CALLBACK,
        python_preamble="from dash import Input, Output, State, ctx, html, no_update",
    ),
    DemoSpec(
        "date-picker-buddhist-era",
        "date-picker",
        "佛历格式",
        "使用佛历显示日期、时间及面板年份；Dash 值仍采用公历。",
        buddhist_era,
        javascript=CUSTOM_DATE_JS,
    ),
    DemoSpec("date-picker-status", "date-picker", "自定义状态", "使用 error 或 warning 校验状态。", status),
    DemoSpec("date-picker-variant", "date-picker", "形态变体", "支持 outlined、filled、borderless 和 underlined。", variants),
    DemoSpec(
        "date-picker-style-class",
        "date-picker",
        "自定义语义结构的样式和类",
        "使用 Python 字典配置 classNames 和 styles，自定义语义结构的类名与样式。",
        semantic_style,
    ),
    DemoSpec("date-picker-placement", "date-picker", "弹出位置", "通过 placement 调整日期面板位置。", placement),
    DemoSpec(
        "date-picker-prefix-suffix",
        "date-picker",
        "前后缀",
        "为日期和范围选择器添加文字前缀与自定义后缀。",
        prefix_suffix,
    ),
    DemoSpec("date-picker-locale", "date-picker", "国际化", "默认语言由 ConfigProvider 提供，也可局部覆盖。", locale),
    DemoSpec(
        "date-picker-dash-state",
        "date-picker",
        "Dash 状态回调",
        "通过 value 读取选中值，通过 open 读取弹层状态。",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)
