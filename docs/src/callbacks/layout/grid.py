"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac


def gutter():
    style = {"padding": "8px 0", "backgroundColor": "#0092ff", "textAlign": "center"}
    return html.Div(
        [
            dac.Divider("水平间隔", titlePlacement="start"),
            dac.Row(
                [dac.Col(html.Div("col-6", style=style), className="gutter-row", span=6) for _ in range(4)],
                gutter=16,
            ),
            dac.Divider("响应式间隔", titlePlacement="start"),
            dac.Row(
                [dac.Col(html.Div("col-6", style=style), className="gutter-row", span=6) for _ in range(4)],
                gutter={"xs": 8, "sm": 16, "md": 24, "lg": 32},
            ),
            dac.Divider("垂直间隔", titlePlacement="start"),
            dac.Row(
                [dac.Col(html.Div("col-6", style=style), className="gutter-row", span=6) for _ in range(8)],
                gutter=[16, 24],
            ),
            dac.Divider("字符串间隔", titlePlacement="start"),
            dac.Row(
                [dac.Col(html.Div("col-6", style=style), className="gutter-row", span=6) for _ in range(4)],
                gutter="2rem",
            ),
        ]
    )


def register_callbacks(app):
    @app.callback(
        Output("grid-playground-row", "children"),
        Output("grid-playground-row", "gutter"),
        Output("grid-playground-another-row", "children"),
        Output("grid-playground-another-row", "gutter"),
        Output("grid-playground-horizontal-value", "children"),
        Output("grid-playground-vertical-value", "children"),
        Output("grid-playground-code", "code"),
        Output("grid-playground-another-code", "code"),
        inputs={
            "horizontal_index": Input("grid-playground-horizontal", "value"),
            "vertical_index": Input("grid-playground-vertical", "value"),
            "count_index": Input("grid-playground-count", "value"),
            "preferences": Input("usage-preferences", "data"),
        },
    )
    def update_grid(horizontal_index, vertical_index, count_index, preferences):
        gutters = [8, 16, 24, 32, 40, 48]
        counts = [2, 3, 4, 6, 8, 12]
        horizontal = gutters[horizontal_index]
        vertical = gutters[vertical_index]
        count = counts[count_index]
        span = 24 // count
        gutter = [horizontal, vertical]
        column_text = "Column" if (preferences or {}).get("locale") == "en-us" else "列"
        col_style = {
            "border": 0,
            "paddingBlock": 0,
            "backgroundColor": "transparent",
        }
        box_style = {
            "height": 120,
            "lineHeight": "120px",
            "textAlign": "center",
            "color": "#fff",
            "backgroundColor": "#0092ff",
            "borderRadius": 4,
        }

        def columns(prefix, repeats=1):
            return [
                dac.Col(
                    html.Div(column_text, style=box_style),
                    span=span,
                    style=col_style,
                )
                for index in range(count * repeats)
            ]

        def code(repeats=1):
            col_code = "\n".join(f"        dac.Col(span={span})," for _ in range(count * repeats))
            return f"dac.Row(\n    [\n{col_code}\n    ],\n    gutter={gutter},\n)"

        return (
            columns("row", 2),
            gutter,
            columns("another"),
            gutter,
            horizontal,
            vertical,
            code(2),
            code(),
        )

    @app.callback(
        Output("grid-breakpoint-output", "children"),
        Input("grid-breakpoint-state", "activeBreakpoints"),
    )
    def show_breakpoints(active_breakpoints):
        active = set(active_breakpoints or [])
        return [
            dac.Tag(name, color="blue" if name in active else "default") for name in ("xs", "sm", "md", "lg", "xl", "xxl", "xxxl")
        ]
