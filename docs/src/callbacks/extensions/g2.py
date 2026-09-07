"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json
import logging
import math
from pprint import pformat

from dash import Input, Output, Patch, State, ctx, no_update

import dash_antd_components as dac

from ...extensions.init_api_client import get_api_client
from ...layouts.extensions.g2.layout import GENERATED_CHART_STYLE, OPENAI_PROMPT_SCENARIOS, selected_chart
from ...utils.i18n import localize_component, normalize_locale

SALES_DATA = [
    {"category": "Jan", "value": 38},
    {"category": "Feb", "value": 52},
    {"category": "Mar", "value": 61},
    {"category": "Apr", "value": 45},
    {"category": "May", "value": 72},
]

LOGGER = logging.getLogger(__name__)

OPENAI_DEMO_COPY = {
    "zh-cn": {
        "message": "G2 图表已生成",
        "hint": "选择场景或直接输入自然语言。",
        "placeholder": "描述分析问题，并提供数据、单位和期望图形",
        "failure": "OpenAI 请求失败",
        "view_code": "查看代码",
        "code_title": "当前 G2 图表代码",
    },
    "en-us": {
        "message": "G2 chart generated",
        "hint": ("Choose a scenario or enter natural language. "),
        "placeholder": ("Describe the question, data, units, and preferred chart type. "),
        "failure": "The OpenAI request failed",
        "view_code": "View code",
        "code_title": "Current G2 chart code",
    },
}


def format_g2_code(options):
    options_code = pformat(options, sort_dicts=False, width=68)
    if options_code.startswith("{") and options_code.endswith("}") and "\n" in options_code:
        body_lines = options_code[1:-1].splitlines()
        body = "\n".join(f"        {line[1:] if line.startswith(' ') else line}" for line in body_lines)
        options_code = f"{{\n{body}\n    }}"
    return f"""dac.G2(
    options={options_code},
    export={{"format": "png", "filename": "g2-openai-chart"}},
    responsive=True,
    style={GENERATED_CHART_STYLE!r},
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


def register_callbacks(app):
    app.callback(
        Output("g2-chart-result", "children"),
        Input("g2-chart-type", "value"),
        State("usage-preferences", "data"),
        prevent_initial_call=True,
    )(switch_chart)

    @app.callback(
        Output("g2-openai-scenario", "options"),
        Output("g2-openai-prompt", "value"),
        Output("g2-openai-prompt", "placeholder"),
        Output("g2-openai-hint", "children"),
        Output("g2-openai-view-code", "children"),
        Output("g2-openai-code-modal", "title"),
        Input("usage-preferences", "data"),
        Input("g2-openai-scenario", "value"),
    )
    def localize_openai_demo(preferences, scenario_key):
        locale = normalize_locale(preferences)
        selected_key = scenario_key if scenario_key in OPENAI_PROMPT_SCENARIOS else "revenue-target"
        options = [{"label": scenario[locale]["label"], "value": key} for key, scenario in OPENAI_PROMPT_SCENARIOS.items()]
        prompt = OPENAI_PROMPT_SCENARIOS[selected_key][locale]["prompt"]
        copy = OPENAI_DEMO_COPY[locale]
        return options, prompt, copy["placeholder"], copy["hint"], copy["view_code"], copy["code_title"]

    @app.callback(
        Output("g2-openai-result", "children"),
        Output("g2-openai-message", "children"),
        Output("g2-openai-code", "data"),
        Output("g2-openai-view-code", "disabled"),
        Input("g2-openai-generate", "n_clicks"),
        State("g2-openai-prompt", "value"),
        State("usage-preferences", "data"),
        running=[(Output("g2-openai-generate", "loading"), True, False)],
        prevent_initial_call=True,
    )
    async def generate_openai_chart(n_clicks, prompt, preferences):
        if not n_clicks or not prompt:
            return no_update, no_update, no_update, no_update
        locale = normalize_locale(preferences)
        content = OPENAI_DEMO_COPY[locale]

        try:
            options = await get_api_client(app).generate_g2(prompt)
        except Exception:
            LOGGER.exception("OpenAI failed to generate G2 options")
            return no_update, dac.Message(content["failure"], type="error"), no_update, no_update

        return (
            dac.G2(
                options=options,
                export={"format": "png", "filename": "g2-openai-chart"},
                responsive=True,
                style=GENERATED_CHART_STYLE,
            ),
            dac.Message(content["message"], type="success"),
            format_g2_code(options),
            False,
        )

    @app.callback(
        Output("g2-openai-code-modal", "open"),
        Output("g2-openai-code-prism", "code"),
        Input("g2-openai-view-code", "n_clicks"),
        Input("g2-openai-code-modal", "n_cancel"),
        State("g2-openai-code", "data"),
        prevent_initial_call=True,
    )
    def show_generated_code(n_clicks, _n_cancel, code):
        if ctx.triggered_id == "g2-openai-code-modal":
            return False, no_update
        if not n_clicks or not code:
            return no_update, no_update
        return True, code

    @app.callback(
        Output({"type": "g2-theme-chart", "index": "realtime"}, "options"),
        Input("g2-realtime-timer", "n_intervals"),
    )
    def update_realtime_chart(n_intervals):
        patched_options = Patch()
        patched_options["data"] = realtime_data(n_intervals)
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
        Output({"type": "g2-theme-chart", "index": "linked-detail"}, "options"),
        Input({"type": "g2-theme-chart", "index": "linked-source"}, "clickData"),
        prevent_initial_call=True,
    )
