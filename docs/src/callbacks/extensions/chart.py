"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json
import math

from dash import Input, Output, Patch, State

from ...api.services.llm_fixtures import prerecorded_response
from ...layouts.extensions.chart.layout import (
    OPENAI_PROMPT_SCENARIOS,
    chart_example_source,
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
        Output("chart-scenario", "options"),
        Output("chart-scenario-description", "children"),
        Output("chart-scenario-result", "options"),
        Output("chart-scenario-code", "code"),
        Input("locale", "data"),
        Input("chart-scenario", "value"),
    )
    def show_chart_scenario(locale_value, scenario_key):
        locale = normalize_locale(locale_value)
        selected_key = scenario_key if scenario_key in OPENAI_PROMPT_SCENARIOS else "revenue-target"
        scenarios = [{"label": scenario[locale]["label"], "value": key} for key, scenario in OPENAI_PROMPT_SCENARIOS.items()]
        prompt = OPENAI_PROMPT_SCENARIOS[selected_key][locale]["prompt"]
        return scenarios, prompt, prerecorded_response("chart", prompt), chart_example_source(prompt)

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
