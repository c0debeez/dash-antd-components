"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

from ...utils.i18n import normalize_locale


def register_callbacks(app):
    @app.callback(
        Output("calendar-select-alert", "title"),
        inputs={
            "value": Input("calendar-select", "value"),
            "source": Input("calendar-select", "selectSource"),
            "preferences": State("usage-preferences", "data"),
        },
    )
    def show_calendar_selection(value, source, preferences):
        english = normalize_locale(preferences) == "en-us"
        prefix = "You selected date" if english else "您选择的日期"
        source_label = "source" if english else "来源"
        return f"{prefix}: {value} ({source_label}: {source or '-'})"

    @app.callback(
        Output("calendar-state-output", "code"),
        inputs={
            "value": Input("calendar-state", "value"),
            "mode": Input("calendar-state", "mode"),
            "source": Input("calendar-state", "selectSource"),
        },
    )
    def show_calendar_state(value, mode, source):
        return f"value={value!r}\nmode={mode!r}\nselectSource={source!r}"

    @app.callback(
        Output("calendar-lunar-state-output", "code"),
        inputs={
            "value": Input("calendar-lunar-state", "value"),
            "mode": Input("calendar-lunar-state", "mode"),
            "source": Input("calendar-lunar-state", "selectSource"),
        },
    )
    def show_lunar_calendar_state(value, mode, source):
        return f"value={value!r}\nmode={mode!r}\nselectSource={source!r}"
