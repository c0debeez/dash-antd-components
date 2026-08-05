from __future__ import annotations

from dash import Input, Output, State, html

import dash_antd_components as dac

from ...i18n import normalize_locale
from ..spec import DemoSpec


def basic():
    return dac.Calendar()


NOTICE_CALENDAR_OPTIONS = {
    "notices": {
        8: [
            {"type": "warning", "content": "这是警告事件"},
            {"type": "success", "content": "这是通常事件"},
        ],
        10: [
            {"type": "warning", "content": "这是警告事件"},
            {"type": "success", "content": "这是通常事件"},
            {"type": "error", "content": "这是错误事件"},
        ],
        15: [
            {"type": "warning", "content": "这是警告事件"},
            {"type": "success", "content": "这是较长的通常事件......"},
            {"type": "error", "content": "这是错误事件 1"},
            {"type": "error", "content": "这是错误事件 2"},
            {"type": "error", "content": "这是错误事件 3"},
            {"type": "error", "content": "这是错误事件 4"},
        ],
    },
    "monthData": {"month": 8, "number": 1394, "label": "Backlog number"},
}


def notice_calendar():
    return dac.Calendar(
        value="2026-07-01",
        cellRender={
            "function": "calendar.noticeCell",
            "options": NOTICE_CALENDAR_OPTIONS,
        },
    )


def selectable():
    return dac.Flex(
        [
            dac.Alert(
                id="calendar-select-alert",
                title="您选择的日期：2017-01-25",
                type="info",
                showIcon=True,
            ),
            dac.Calendar(
                id="calendar-select",
                value="2017-01-25",
                selectSource="date",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def card_mode():
    return html.Div(
        dac.Calendar(
            fullscreen=False,
            value="2026-07-01",
        ),
        style={
            "width": 300,
            "border": "1px solid var(--ant-color-border-secondary)",
            "borderRadius": "var(--ant-border-radius-lg)",
            "overflow": "hidden",
        },
    )


def custom_header():
    return html.Div(
        dac.Calendar(
            fullscreen=False,
            value="2026-07-01",
            headerRender={"function": "calendar.customHeader"},
        ),
        style={
            "width": 300,
            "border": "1px solid var(--ant-color-border-secondary)",
            "borderRadius": "var(--ant-border-radius-lg)",
            "overflow": "hidden",
        },
    )


def show_week():
    return dac.Flex(
        [
            dac.Calendar(value="2026-07-01", showWeek=True),
            html.Div(
                dac.Calendar(value="2026-07-01", fullscreen=False, showWeek=True),
                style={
                    "width": 320,
                    "border": "1px solid var(--ant-color-border-secondary)",
                    "borderRadius": "var(--ant-border-radius-lg)",
                },
            ),
        ],
        vertical=True,
        gap="large",
    )


def event_range():
    return dac.Calendar(
        value="2026-01-01",
        classNames={"itemContent": "overflow-visible"},
        cellRender={
            "function": "calendar.eventRange",
            "options": {
                "events": [
                    {
                        "key": "release",
                        "title": "发布窗口",
                        "start": "2026-01-08",
                        "end": "2026-01-10",
                        "color": "var(--ant-color-primary)",
                    },
                    {
                        "key": "review",
                        "title": "设计评审",
                        "start": "2026-01-14",
                        "end": "2026-01-14",
                        "color": "var(--ant-color-success)",
                    },
                    {
                        "key": "maintenance",
                        "title": "系统维护",
                        "start": "2026-01-21",
                        "end": "2026-01-24",
                        "color": "var(--ant-color-warning)",
                    },
                    {
                        "key": "bug-fix",
                        "title": "缺陷修复",
                        "start": "2026-01-30",
                        "end": "2026-01-31",
                        "color": "var(--ant-color-error)",
                    },
                ]
            },
        },
    )


def lunar_calendar():
    return dac.LunarCalendar()


def lunar_dash_state():
    return dac.Flex(
        [
            dac.LunarCalendar(
                id="calendar-lunar-state",
                value="2026-08-02",
                persistence=True,
            ),
            dac.Prism(
                id="calendar-lunar-state-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="middle",
        align="start",
    )


def valid_range():
    return dac.Calendar(
        value="2026-07-15",
        validRange=["2026-07-05", "2026-08-25"],
        disabledDate={"function": "calendar.disableWeekends"},
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Calendar(
                fullscreen=False,
                value="2026-07-01",
                classNames={
                    "root": "rounded-lg border border-dashed border-[var(--ant-color-border)]",
                    "header": "bg-[var(--ant-color-fill-quaternary)]",
                },
                styles={"root": {"width": 320}},
            ),
            dac.Calendar(
                fullscreen=False,
                value="2026-07-01",
                styles={"function": "calendar.semanticStyles"},
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Calendar(
                id="calendar-state",
                fullscreen=False,
                value="2026-07-15",
                mode="month",
            ),
            dac.Prism(
                "value='2026-07-15'\nmode='month'\nselectSource=None\nn_changes=0\nn_panel_changes=0\nn_selects=0",
                id="calendar-state-output",
                className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                language="json",
                theme="system",
            ),
        ],
        vertical=True,
        gap="medium",
    )


CALENDAR_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
var dac = window.dash_antd_components;
dacfuncs.calendar = dacfuncs.calendar || {};

dacfuncs.calendar.noticeCell = function (current, info, options) {
    if (!info) return null;
    if (info.type === "month") {
        var monthData = options.monthData || {};
        if (current.month() !== monthData.month) return null;
        return React.createElement(
            "div",
            { style: { fontSize: 28, textAlign: "center" } },
            React.createElement("section", { style: { fontSize: 28 } }, monthData.number),
            React.createElement("span", null, monthData.label)
        );
    }
    if (info.type !== "date") return info.originNode;
    var items = (options.notices || {})[current.date()] || [];
    return React.createElement(
        "ul",
        { style: { margin: 0, padding: 0, listStyle: "none" } },
        items.map(function (item, index) {
            return React.createElement(
                "li",
                { key: item.content || index },
                React.createElement(dac.Badge, {
                    status: item.type,
                    text: item.content,
                    style: {
                        width: "100%",
                        overflow: "hidden",
                        fontSize: 12,
                        whiteSpace: "nowrap",
                        textOverflow: "ellipsis"
                    }
                })
            );
        })
    );
};

dacfuncs.calendar.customHeader = function (header) {
    var english = document.documentElement.lang === "en-us";
    var year = header.value.year();
    var month = header.value.month();
    var years = [];
    for (var value = year - 10; value < year + 10; value += 1) {
        years.push(React.createElement("option", { key: value, value: value }, value));
    }
    var months = [];
    for (var index = 0; index < 12; index += 1) {
        months.push(
            React.createElement(
                "option",
                { key: index, value: index },
                english ? new Intl.DateTimeFormat("en", { month: "short" }).format(new Date(2026, index, 1)) : (index + 1) + "月"
            )
        );
    }
    var controlStyle = {
        minHeight: 24,
        color: "var(--ant-color-text)",
        border: "1px solid var(--ant-color-border)",
        borderRadius: 4,
        background: "var(--ant-color-bg-container)"
    };
    return React.createElement(
        "div",
        { style: { padding: 8 } },
        React.createElement(
            "strong",
            { style: { display: "block", marginBottom: 8, color: "var(--ant-color-text)" } },
            english ? "Custom header" : "自定义头部"
        ),
        React.createElement(
            "div",
            { style: { display: "flex", gap: 8 } },
            React.createElement(
                "select",
                {
                    value: header.type,
                    style: controlStyle,
                    onChange: function (event) { header.onTypeChange(event.target.value); }
                },
                React.createElement("option", { value: "month" }, english ? "Month" : "月"),
                React.createElement("option", { value: "year" }, english ? "Year" : "年")
            ),
            React.createElement(
                "select",
                {
                    value: year,
                    style: controlStyle,
                    onChange: function (event) { header.onChange(header.value.clone().year(Number(event.target.value))); }
                },
                years
            ),
            React.createElement(
                "select",
                {
                    value: month,
                    style: controlStyle,
                    onChange: function (event) { header.onChange(header.value.clone().month(Number(event.target.value))); }
                },
                months
            )
        )
    );
};

dacfuncs.calendar.eventRange = function (current, info, options) {
    if (!info || info.type !== "date") return null;
    var currentDate = current.format("YYYY-MM-DD");
    var events = (options && options.events || []).filter(function (event) {
        return currentDate >= event.start && currentDate <= event.end;
    });
    return React.createElement(
        "div",
        { style: { minHeight: "var(--ant-control-height)" } },
        React.createElement(
            "div",
            {
                style: {
                    display: "flex",
                    flexDirection: "column",
                    gap: "var(--ant-margin-xxs)",
                    marginTop: "var(--ant-margin-xxs)"
                }
            },
            events.map(function (event) {
                var starts = currentDate === event.start;
                var ends = currentDate === event.end;
                var single = starts && ends;
                var overlap = "calc(-1 * (var(--ant-padding-xs) + var(--ant-margin-xs) / 2))";
                return React.createElement(
                    "span",
                    {
                        key: event.key || event.title,
                        title: event.title,
                        style: {
                            display: "block",
                            height: "calc(var(--ant-control-height-sm) - var(--ant-margin-xxs))",
                            marginInlineStart: starts ? 0 : overlap,
                            marginInlineEnd: ends ? 0 : overlap,
                            paddingInlineStart: starts
                                ? "calc(var(--ant-padding-xxs) + var(--ant-padding-xxs))"
                                : 0,
                            overflow: "hidden",
                            color: "var(--ant-color-text-light-solid)",
                            fontSize: "var(--ant-font-size-sm)",
                            whiteSpace: "nowrap",
                            textOverflow: "ellipsis",
                            borderStartStartRadius: starts ? 999 : 0,
                            borderEndStartRadius: starts ? 999 : 0,
                            borderStartEndRadius: ends ? 999 : 0,
                            borderEndEndRadius: ends ? 999 : 0,
                            borderRadius: single ? 999 : undefined,
                            backgroundColor: event.color
                        }
                    },
                    starts ? event.title : ""
                );
            })
        )
    );
};

dacfuncs.calendar.disableWeekends = function (current) {
    return current.day() === 0 || current.day() === 6;
};

dacfuncs.calendar.semanticStyles = function (info) {
    return {
        root: {
            width: 320,
            border: "2px solid var(--ant-color-primary-border)",
            borderRadius: 8,
            background: "var(--ant-color-primary-bg)"
        },
        header: { background: "var(--ant-color-fill-quaternary)" }
    };
};
"""


SELECT_CALLBACK = """
@app.callback(
    Output("calendar-select-alert", "title"),
    Input("calendar-select", "value"),
    Input("calendar-select", "selectSource"),
    State("usage-preferences", "data"),
)
def show_calendar_selection(value, source, preferences):
    english = normalize_locale(preferences) == "en-us"
    prefix = "You selected date" if english else "您选择的日期"
    source_label = "source" if english else "来源"
    return f"{prefix}: {value} ({source_label}: {source or '-'})"
"""


STATE_CALLBACK = """
@app.callback(
    Output("calendar-state-output", "code"),
    Input("calendar-state", "value"),
    Input("calendar-state", "mode"),
    Input("calendar-state", "selectSource"),
    Input("calendar-state", "n_changes"),
    Input("calendar-state", "n_panel_changes"),
    Input("calendar-state", "n_selects"),
)
def show_calendar_state(value, mode, source, n_changes, n_panel_changes, n_selects):
    return (
        f"value={value!r}\\n"
        f"mode={mode!r}\\n"
        f"selectSource={source!r}\\n"
        f"n_changes={n_changes}\\n"
        f"n_panel_changes={n_panel_changes}\\n"
        f"n_selects={n_selects}"
    )
"""

LUNAR_STATE_CALLBACK = """
@app.callback(
    Output("calendar-lunar-state-output", "code"),
    Input("calendar-lunar-state", "value"),
    Input("calendar-lunar-state", "mode"),
    Input("calendar-lunar-state", "selectSource"),
    Input("calendar-lunar-state", "n_changes"),
    Input("calendar-lunar-state", "n_panel_changes"),
    Input("calendar-lunar-state", "n_selects"),
)
def show_lunar_calendar_state(value, mode, source, changes, panel_changes, selects):
    return (
        f"value={value!r}\\n"
        f"mode={mode!r}\\n"
        f"selectSource={source!r}\\n"
        f"n_changes={changes or 0}\\n"
        f"n_panel_changes={panel_changes or 0}\\n"
        f"n_selects={selects or 0}"
    )
"""


DEMOS = (
    DemoSpec("calendar-basic", "calendar", "基本", "一个通用的日历面板，支持年/月切换", basic),
    DemoSpec(
        "calendar-notice",
        "calendar",
        "通知事项日历",
        "通过 cellRender 在日期和月份单元格中展示数据",
        notice_calendar,
        javascript=CALENDAR_JS,
    ),
    DemoSpec(
        "calendar-select",
        "calendar",
        "选择日期",
        "受控显示当前选择日期和选择来源",
        selectable,
        python_callback=SELECT_CALLBACK,
    ),
    DemoSpec("calendar-card", "calendar", "卡片模式", "用于嵌套在空间有限的容器中", card_mode),
    DemoSpec(
        "calendar-custom-header",
        "calendar",
        "自定义头部",
        "通过 headerRender 自定义年月和面板模式控制器",
        custom_header,
        javascript=CALENDAR_JS,
    ),
    DemoSpec("calendar-week", "calendar", "显示周数", "在全屏和卡片模式中显示周序号", show_week),
    DemoSpec(
        "calendar-event-range",
        "calendar",
        "跨日期事件",
        "在连续日期单元格中展示跨日事件",
        event_range,
        javascript=CALENDAR_JS,
    ),
    DemoSpec(
        "calendar-lunar",
        "calendar",
        "农历日历",
        "显示农历日期、节气、法定节假日及农历年月选择器",
        lunar_calendar,
        wide=True,
    ),
    DemoSpec(
        "calendar-lunar-state",
        "calendar",
        "农历日历 Dash 状态",
        "通过 Dash 回调读取农历日历的日期、面板模式、选择来源和事件计数",
        lunar_dash_state,
        python_callback=LUNAR_STATE_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "calendar-valid-range",
        "calendar",
        "有效范围与禁用日期",
        "使用 validRange 限制面板范围，并通过 disabledDate 禁用周末",
        valid_range,
        javascript=CALENDAR_JS,
    ),
    DemoSpec(
        "calendar-style-class",
        "calendar",
        "自定义语义结构的样式和类",
        "通过 classNames、styles 对象和命名函数定制语义结构",
        semantic_style,
        javascript=CALENDAR_JS,
    ),
    DemoSpec(
        "calendar-dash-state",
        "calendar",
        "Dash 状态回调",
        "区分日期变化、面板变化和主动选择事件",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("calendar-select-alert", "title"),
        Input("calendar-select", "value"),
        Input("calendar-select", "selectSource"),
        State("usage-preferences", "data"),
    )
    def show_calendar_selection(value, source, preferences):
        english = normalize_locale(preferences) == "en-us"
        prefix = "You selected date" if english else "您选择的日期"
        source_label = "source" if english else "来源"
        return f"{prefix}: {value} ({source_label}: {source or '-'})"

    @app.callback(
        Output("calendar-state-output", "code"),
        Input("calendar-state", "value"),
        Input("calendar-state", "mode"),
        Input("calendar-state", "selectSource"),
        Input("calendar-state", "n_changes"),
        Input("calendar-state", "n_panel_changes"),
        Input("calendar-state", "n_selects"),
    )
    def show_calendar_state(value, mode, source, n_changes, n_panel_changes, n_selects):
        return (
            f"value={value!r}\n"
            f"mode={mode!r}\n"
            f"selectSource={source!r}\n"
            f"n_changes={n_changes}\n"
            f"n_panel_changes={n_panel_changes}\n"
            f"n_selects={n_selects}"
        )

    @app.callback(
        Output("calendar-lunar-state-output", "code"),
        Input("calendar-lunar-state", "value"),
        Input("calendar-lunar-state", "mode"),
        Input("calendar-lunar-state", "selectSource"),
        Input("calendar-lunar-state", "n_changes"),
        Input("calendar-lunar-state", "n_panel_changes"),
        Input("calendar-lunar-state", "n_selects"),
    )
    def show_lunar_calendar_state(value, mode, source, changes, panel_changes, selects):
        return (
            f"value={value!r}\n"
            f"mode={mode!r}\n"
            f"selectSource={source!r}\n"
            f"n_changes={changes or 0}\n"
            f"n_panel_changes={panel_changes or 0}\n"
            f"n_selects={selects or 0}"
        )
