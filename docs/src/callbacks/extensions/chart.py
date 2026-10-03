"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json
import math
from pprint import pformat

from dash import Input, Output, Patch, State, ctx, no_update

import dash_antd_components as dac

from ...layouts.extensions.chart.layout import (
    CHART_LLM_LOADING_JS,
    CHART_LLM_START_JS,
    OPENAI_PROMPT_SCENARIOS,
    selected_chart,
)
from ...utils.i18n import localize_component, normalize_locale

SALES_DATA = [
    {"category": "Jan", "value": 38},
    {"category": "Feb", "value": 52},
    {"category": "Mar", "value": 61},
    {"category": "Apr", "value": 45},
    {"category": "May", "value": 72},
]

OPENAI_DEMO_COPY = {
    "zh-cn": {
        "message": "Chart 图表已生成",
        "hint": "选择场景并生成预录制图表；演示不会请求 LLM。查看示例代码可了解真实接入方式。",
        "placeholder": "选择预设图表场景",
        "failure": "图表演示数据不可用",
        "view_code": "查看代码",
        "code_title": "当前 Chart 图表代码",
    },
    "en-us": {
        "message": "Chart generated",
        "hint": "Generate a prerecorded chart; the demo does not call an LLM. View the example code for a live integration.",
        "placeholder": "Choose a preset chart scenario",
        "failure": "Chart demo data is unavailable",
        "view_code": "View code",
        "code_title": "Current Chart code",
    },
}


def format_chart_code(options):
    options_code = pformat(options, sort_dicts=False, width=68)
    if options_code.startswith("{") and options_code.endswith("}") and "\n" in options_code:
        body_lines = options_code[1:-1].splitlines()
        body = "\n".join(f"        {line[1:] if line.startswith(' ') else line}" for line in body_lines)
        options_code = f"{{\n{body}\n    }}"
    return f"""dac.Chart(
    options={options_code},
    export={{"format": "png", "filename": "chart-openai-chart"}},
    responsive=True,
    style={{"maxHeight": "500px", "width": "100%", "minWidth": 0}},
)\n"""


def realtime_data(n_intervals):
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


def switch_chart(chart_type, preferences):
    return localize_component(selected_chart(chart_type), normalize_locale(preferences))


def register_callbacks(app):  # noqa: C901
    app.callback(
        Output("chart-chart-result", "children"),
        Input("chart-chart-type", "value"),
        State("preferences", "data"),
        prevent_initial_call=True,
    )(switch_chart)

    @app.callback(
        Output("chart-openai-scenario", "options"),
        Output("chart-openai-prompt", "value"),
        Output("chart-openai-prompt", "placeholder"),
        Output("chart-openai-hint", "children"),
        Output("chart-openai-view-code", "children"),
        Output("chart-openai-code-modal", "title"),
        Input("preferences", "data"),
        Input("chart-openai-scenario", "value"),
    )
    def localize_openai_demo(preferences, scenario_key):
        locale = normalize_locale(preferences)
        selected_key = scenario_key if scenario_key in OPENAI_PROMPT_SCENARIOS else "revenue-target"
        options = [{"label": scenario[locale]["label"], "value": key} for key, scenario in OPENAI_PROMPT_SCENARIOS.items()]
        prompt = OPENAI_PROMPT_SCENARIOS[selected_key][locale]["prompt"]
        copy = OPENAI_DEMO_COPY[locale]
        return options, prompt, copy["placeholder"], copy["hint"], copy["view_code"], copy["code_title"]

    app.clientside_callback(
        CHART_LLM_START_JS,
        Output("chart-openai-source", "body"),
        Output("chart-openai-source", "operation"),
        Output("chart-openai-source", "message"),
        Input("chart-openai-generate", "n_clicks"),
        State("chart-openai-prompt", "value"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        CHART_LLM_LOADING_JS,
        Output("chart-openai-generate", "loading"),
        Input("chart-openai-source", "status"),
        Input("chart-openai-source", "message"),
    )

    @app.callback(
        Output("chart-openai-result", "children"),
        Output("chart-openai-message", "children"),
        Output("chart-openai-code", "data"),
        Output("chart-openai-view-code", "disabled"),
        Input("chart-openai-source", "message"),
        State("preferences", "data"),
        prevent_initial_call=True,
    )
    def generate_openai_chart(message, preferences):
        if not isinstance(message, dict) or message.get("event") != "message" or not message.get("data"):
            return no_update, no_update, no_update, no_update
        locale = normalize_locale(preferences)
        content = OPENAI_DEMO_COPY[locale]
        options = json.loads(message["data"])

        return (
            dac.Chart(
                options=options,
                export={"format": "png", "filename": "chart-openai-chart"},
                responsive=True,
                style={"height": "450px", "width": "100%", "minWidth": 0},
            ),
            dac.Message(content["message"], type="success"),
            format_chart_code(options),
            False,
        )

    @app.callback(
        Input("chart-openai-source", "message"),
        prevent_initial_call=True,
    )
    def on_error(message):
        if isinstance(message, dict) and message.get("event") == "llm-error":
            raise RuntimeError(message.get("data") or "OpenAI G2 生成失败")

    @app.callback(
        Output("chart-openai-code-modal", "open"),
        Output("chart-openai-code-highlight", "code"),
        Input("chart-openai-view-code", "n_clicks"),
        Input("chart-openai-code-modal", "n_cancel"),
        State("chart-openai-code", "data"),
        prevent_initial_call=True,
    )
    def show_generated_code(n_clicks, _n_cancel, code):
        if ctx.triggered_id == "chart-openai-code-modal":
            return False, no_update
        if not n_clicks or not code:
            return no_update, no_update
        return True, code

    @app.callback(
        Output({"type": "chart-theme-chart", "index": "realtime"}, "options"),
        Input("chart-realtime-timer", "n_intervals"),
    )
    def update_realtime_chart(n_intervals):
        patched_options = Patch()
        patched_options["data"] = realtime_data(n_intervals)
        return patched_options

    @app.callback(
        Output("chart-events-output", "code"),
        inputs={
            "event_data": Input({"type": "chart-theme-chart", "index": "events"}, "eventData"),
            "selection_state": Input({"type": "chart-theme-chart", "index": "events"}, "selectionState"),
            "view_state": Input({"type": "chart-theme-chart", "index": "events"}, "viewState"),
        },
    )
    def show_chart_events(event_data, selection_state, view_state):
        return json.dumps(
            {"eventData": event_data, "selectionState": selection_state, "viewState": view_state},
            ensure_ascii=False,
            indent=2,
        )

    app.clientside_callback(
        """
        function (eventData) {
            const datum = eventData && eventData.detail && eventData.detail.datum;
            const english = document.documentElement.lang === "en-us";
            return {
                type: "area",
                data: datum && Array.isArray(datum.trend) ? datum.trend : [],
                encode: {x: "week", y: "sales", shape: "smooth"},
                scale: {y: {domainMin: 0}},
                axis: {
                    x: {title: english ? "Week" : "周次"},
                    y: {title: english ? "Sales" : "销售额"},
                },
                style: {fill: "#36cfc9", fillOpacity: 0.35, lineWidth: 3},
                tooltip: {
                    title: false,
                    items: [
                        {field: "week", name: english ? "Week" : "周次"},
                        {field: "sales", name: english ? "Sales" : "销售额"},
                    ],
                },
            };
        }
        """,
        Output({"type": "chart-theme-chart", "index": "linked-detail"}, "options"),
        Input({"type": "chart-theme-chart", "index": "linked-source"}, "eventData"),
        prevent_initial_call=True,
    )
