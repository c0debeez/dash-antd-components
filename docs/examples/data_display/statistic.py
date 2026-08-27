from __future__ import annotations

import time
from typing import TypedDict

from dash import Input, Output

import dash_antd_components as dac

from ..spec import DemoSpec


class SharedStatisticProps(TypedDict):
    classNames: dict[str, str]
    prefix: dac.Icon


def basic():
    return dac.Row(
        [
            dac.Col(dac.Statistic(title="活跃用户", value=112893), span=12),
            dac.Col(
                [
                    dac.Statistic(
                        title="账户余额（人民币）",
                        value=112893,
                        precision=2,
                    ),
                    dac.Button("充值", type="primary", style={"marginTop": 16}),
                ],
                span=12,
            ),
            dac.Col(
                dac.Statistic(title="活跃用户", value=112893, loading=True),
                span=12,
            ),
        ],
        gutter=16,
    )


def unit():
    return dac.Row(
        [
            dac.Col(
                dac.Statistic(
                    title="反馈",
                    value=1128,
                    prefix=dac.Icon(icon="like-outlined"),
                ),
                span=12,
            ),
            dac.Col(
                dac.Statistic(title="未合并", value=93, suffix="/ 100"),
                span=12,
            ),
        ],
        gutter=16,
    )


def animated():
    return dac.Row(
        [
            dac.Col(
                dac.Statistic(
                    title="活跃用户",
                    value=dac.CountUp(end=112893),
                    classNames={"content": "statistic-tabular-number"},
                ),
                span=12,
            ),
            dac.Col(
                dac.Statistic(
                    title="账户余额（人民币）",
                    value=dac.CountUp(end=112893, decimals=2),
                    classNames={"content": "statistic-tabular-number"},
                ),
                span=12,
            ),
        ],
        gutter=16,
    )


def advanced_formatter():
    return dac.Statistic(
        title="活跃用户",
        value=112893,
        formatter={"function": "statistic.countUpFormatter"},
        classNames={"content": "statistic-tabular-number"},
    )


def in_card():
    return dac.Row(
        [
            dac.Col(
                dac.Card(
                    dac.Statistic(
                        title="活跃",
                        value=11.28,
                        precision=2,
                        styles={"content": {"color": "#3f8600"}},
                        prefix=dac.Icon(icon="arrow-up-outlined"),
                        suffix="%",
                    ),
                    variant="borderless",
                ),
                span=12,
            ),
            dac.Col(
                dac.Card(
                    dac.Statistic(
                        title="空闲",
                        value=9.3,
                        precision=2,
                        styles={"content": {"color": "#cf1322"}},
                        prefix=dac.Icon(icon="arrow-down-outlined"),
                        suffix="%",
                    ),
                    variant="borderless",
                ),
                span=12,
            ),
        ],
        gutter=16,
    )


def timer():
    now = int(time.time() * 1000)
    deadline = now + 2 * 24 * 60 * 60 * 1000 + 30 * 1000
    before = now - 2 * 24 * 60 * 60 * 1000 + 30 * 1000
    ten_seconds_later = now + 10 * 1000
    return dac.Row(
        [
            dac.Col(
                dac.StatisticTimer(type="countdown", value=deadline),
                span=12,
            ),
            dac.Col(
                dac.StatisticTimer(
                    type="countdown",
                    title="百万毫秒",
                    value=deadline,
                    format="HH:mm:ss:SSS",
                ),
                span=12,
            ),
            dac.Col(
                dac.Flex(
                    [
                        dac.StatisticTimer(
                            id="statistic-timer-finish",
                            type="countdown",
                            title="倒计时",
                            value=ten_seconds_later,
                        ),
                        dac.Collapse(
                            items=[
                                {
                                    "key": "callback-output",
                                    "label": "回调输出",
                                    "forceRender": True,
                                    "children": dac.Prism(
                                        "n_finish=0",
                                        id="statistic-timer-finish-output",
                                        className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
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
                    gap="small",
                ),
                span=12,
            ),
            dac.Col(
                dac.StatisticTimer(
                    type="countup",
                    title="正计时",
                    value=before,
                ),
                span=12,
            ),
            dac.Col(
                dac.StatisticTimer(
                    type="countdown",
                    title="天级倒计时",
                    value=deadline,
                    format="D 天 H 时 m 分 s 秒",
                ),
                span=24,
                style={"marginTop": 32},
            ),
            dac.Col(
                dac.StatisticTimer(
                    type="countup",
                    title="天级正计时",
                    value=before,
                    format="D 天 H 时 m 分 s 秒",
                ),
                span=24,
                style={"marginTop": 32},
            ),
        ],
        gutter=16,
    )


def component_token():
    return dac.ConfigProvider(
        dac.Row(
            [
                dac.Col(dac.Statistic(title="活跃用户", value=112893), span=12),
                dac.Col(
                    [
                        dac.Statistic(title="账户余额（人民币）", value=112893, precision=2),
                        dac.Button("充值", type="primary", style={"marginTop": 16}),
                    ],
                    span=12,
                ),
                dac.Col(dac.Statistic(title="活跃用户", value=112893, loading=True), span=12),
            ],
            gutter=16,
        ),
        theme={
            "components": {
                "Statistic": {
                    "titleFontSize": 20,
                    "contentFontSize": 20,
                }
            }
        },
    )


def semantic_style():
    shared: SharedStatisticProps = {
        "classNames": {"root": "statistic-semantic-root"},
        "prefix": dac.Icon(icon="arrow-up-outlined"),
    }
    return dac.Flex(
        [
            dac.Statistic(
                title="月活跃用户",
                value=93241,
                styles={
                    "root": {
                        "border": "2px dashed var(--ant-color-border)",
                        "borderRadius": 8,
                        "padding": 16,
                    },
                    "title": {
                        "color": "var(--ant-color-primary-text)",
                        "fontWeight": 600,
                    },
                    "content": {"fontSize": 24},
                    "value": {
                        "backgroundColor": "var(--ant-color-primary-bg)",
                        "borderRadius": 4,
                        "color": "var(--ant-color-primary-text)",
                        "paddingInline": 6,
                    },
                },
                suffix="位用户",
                **shared,
            ),
            dac.Statistic(
                title="年度损失",
                value=-18.7,
                precision=1,
                styles={"function": "statistic.semanticStyles"},
                suffix="%",
                **shared,
            ),
        ],
        vertical=True,
        gap="medium",
    )


def dash_state():
    return dac.Flex(
        [
            dac.Statistic(
                id="statistic-state",
                title="账户余额（人民币）",
                value=112893,
                precision=2,
                prefix="¥",
            ),
            dac.Button("增加 1,000", id="statistic-state-increase", type="primary"),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "value=112893",
                            id="statistic-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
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
        gap="small",
        align="flex-start",
    )


STATISTIC_FORMATTER_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
var dac = window.dash_antd_components;
dacfuncs.statistic = dacfuncs.statistic || {};

dacfuncs.statistic.countUpFormatter = function (value) {
    return React.createElement(dac.CountUp, {
        end: Number(value),
        separator: ","
    });
};
"""

STATISTIC_STYLES_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.statistic = dacfuncs.statistic || {};

dacfuncs.statistic.semanticStyles = function (info) {
    var value = Number(info && info.props ? info.props.value : 0);
    if (!(Number.isFinite(value) && value < 0)) {
        return {};
    }
    return {
        root: {
            border: "2px dashed var(--ant-color-border)",
            borderRadius: 8,
            padding: 16
        },
        title: { color: "var(--ant-color-error-text)" },
        content: { color: "var(--ant-color-error)" },
        value: {
            backgroundColor: "var(--ant-color-error-bg)",
            borderRadius: 4,
            paddingInline: 6,
            userSelect: "none"
        }
    };
};
"""

STATISTIC_STATE_CALLBACK = """
@app.callback(
    Output("statistic-state", "value"),
    Output("statistic-state-output", "code"),
    Input("statistic-state-increase", "n_clicks"),
)
def update_statistic_value(n_clicks):
    value = 112893 + (n_clicks or 0) * 1000
    return value, f"value={value}"
"""

TIMER_FINISH_CALLBACK = """
@app.callback(
    Output("statistic-timer-finish-output", "code"),
    Input("statistic-timer-finish", "n_finish"),
)
def show_timer_finish(n_finish):
    return f"n_finish={n_finish or 0}"
"""

DEMOS = (
    DemoSpec("statistic-basic", "statistic", "基本", "展示基本数值、精度和加载状态。", basic),
    DemoSpec("statistic-unit", "statistic", "单位", "通过前缀和后缀展示数值单位。", unit),
    DemoSpec("statistic-card", "statistic", "在卡片中使用", "在卡片中展示趋势统计。", in_card),
    DemoSpec(
        "statistic-animated",
        "statistic",
        "动画效果",
        "通过 value 直接传入 CountUp 组件实现数字动画。",
        animated,
    ),
    DemoSpec(
        "statistic-formatter",
        "statistic",
        "Formatter 高级用法",
        "通过 formatter FunctionProps 动态返回 CountUp 组件。",
        advanced_formatter,
        javascript=STATISTIC_FORMATTER_JS,
    ),
    DemoSpec(
        "statistic-timer",
        "statistic",
        "计时器",
        "展示倒计时、正计时、自定义格式和完成次数。",
        timer,
        python_callback=TIMER_FINISH_CALLBACK,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "statistic-component-token",
        "statistic",
        "组件 Token",
        "通过 ConfigProvider 修改 Statistic 的标题和内容字号。",
        component_token,
    ),
    DemoSpec(
        "statistic-style-class",
        "statistic",
        "自定义语义结构的样式和类",
        "通过对象和命名函数定制语义节点，并适配亮暗主题。",
        semantic_style,
        javascript=STATISTIC_STYLES_JS,
    ),
    DemoSpec(
        "statistic-dash-state",
        "statistic",
        "Dash 状态回调",
        "通过离散的 Dash 回调更新 Statistic 的受控 value，并同步显示当前数值。",
        dash_state,
        python_callback=STATISTIC_STATE_CALLBACK,
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("statistic-timer-finish-output", "code"),
        Input("statistic-timer-finish", "n_finish"),
    )
    def show_timer_finish(n_finish):
        return f"n_finish={n_finish or 0}"

    @app.callback(
        Output("statistic-state", "value"),
        Output("statistic-state-output", "code"),
        Input("statistic-state-increase", "n_clicks"),
    )
    def update_statistic_value(n_clicks):
        value = 112893 + (n_clicks or 0) * 1000
        return value, f"value={value}"
