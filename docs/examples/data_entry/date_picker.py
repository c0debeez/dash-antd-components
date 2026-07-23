from typing import Literal

import dash_antd_components as dac

from ..spec import DemoSpec


def picker_modes():
    return dac.Flex(
        [
            dac.DatePicker(picker="date", placeholder="选择日期"),
            dac.DatePicker(picker="month", placeholder="选择月份"),
            dac.DatePicker(picker="week", placeholder="选择周"),
            dac.DatePicker(picker="year", placeholder="选择年份"),
            dac.DatePicker(picker="quarter", placeholder="选择季度"),
        ],
        wrap=True,
        gap="small",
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


def footer():
    footer_ref = {"function": "datePicker.renderExtraFooter"}
    return dac.Space(
        [
            dac.DatePicker(renderExtraFooter=footer_ref),
            dac.DatePicker(renderExtraFooter=footer_ref, showTime=True),
            dac.DateRangePicker(renderExtraFooter=footer_ref),
            dac.DateRangePicker(renderExtraFooter=footer_ref, showTime=True),
            dac.DatePicker(renderExtraFooter=footer_ref, picker="month"),
        ],
        vertical=True,
        size=12,
        className="w-full",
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


def ranges():
    picker_modes: tuple[Literal["date", "month", "week", "year", "quarter"], ...] = (
        "date",
        "month",
        "week",
        "year",
        "quarter",
    )
    return dac.Flex(
        [dac.DateRangePicker(picker=picker) for picker in picker_modes],
        vertical=True,
        gap="small",
    )


DATE_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.datePicker = dacfuncs.datePicker || {};
dacfuncs.datePicker.customFormat = value => `custom format: ${value.format('YYYY/MM/DD')}`;
dacfuncs.datePicker.customWeekStartEndFormat = value =>
    `${value.startOf('week').format('MM/DD')} ~ ${value.endOf('week').format('MM/DD')}`;
dacfuncs.datePicker.renderExtraFooter = () => {
    const preferences = JSON.parse(localStorage.getItem("usage-preferences") || "null");
    return React.createElement(
        window.dash_antd_components.Text,
        { type: "secondary", setProps: () => {} },
        preferences?.locale === "en-us" ? "Extra footer content" : "额外的页脚内容",
    );
};"""

DEMOS = (
    DemoSpec("date-picker", "date-picker", "选择器类型", "通过 picker 切换选择器类型。", picker_modes, wide=True),
    DemoSpec("date-format", "date-picker", "日期格式", "字符串、列表和函数格式。", formats, javascript=DATE_JS),
    DemoSpec("date-footer", "date-picker", "额外页脚", "通过函数引用渲染扩展内容。", footer, javascript=DATE_JS),
    DemoSpec("date-locale", "date-picker", "全局语言", "默认简体中文，ConfigProvider 可覆盖。", locale),
    DemoSpec("date-range", "date-picker", "日期范围", "RangePicker 同样支持 picker。", ranges, wide=True),
)
