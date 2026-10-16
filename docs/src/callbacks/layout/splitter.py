"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import json

from dash import Input, Output, ctx, no_update

import dash_antd_components as dac

from ...utils.i18n import localize_component


def description(text, style=None):
    return dac.Flex(
        dac.Title(
            str(text),
            type="secondary",
            level=5,
            style={"whiteSpace": "nowrap", **(style or {})},
        ),
        justify="center",
        align="center",
        style={"height": "100%"},
    )


def register_callbacks(app):
    @app.callback(
        Output("splitter-control", "sizes"),
        Output("splitter-control", "children"),
        inputs={
            "enabled": Input("splitter-control-enabled", "value"),
            "_n_clicks": Input("splitter-control-reset", "n_clicks"),
            "preferences": Input("preferences", "data"),
        },
    )
    def control_splitter(enabled, _n_clicks, preferences):
        sizes = ["50%", "50%"] if ctx.triggered_id == "splitter-control-reset" else no_update
        labels = ("First", "Second") if (preferences or {}).get("locale") == "en-us" else ("第一面板", "第二面板")
        children = [
            dac.SplitterPanel(description(labels[0]), resizable=enabled),
            dac.SplitterPanel(description(labels[1]), resizable=enabled),
        ]
        return sizes, children

    @app.callback(
        Output("splitter-motion-horizontal", "collapsible"),
        Output("splitter-motion-vertical", "collapsible"),
        Input("splitter-motion-control", "value"),
    )
    def update_splitter_motion(motion):
        return {"motion": motion}, {"motion": motion}

    @app.callback(
        Output("splitter-icon-display", "children"),
        Input("splitter-icon-mode", "value"),
        Input("locale", "data"),
    )
    def update_collapsible_icon(mode, locale):
        value = {"start": True, "end": True, "showCollapsibleIcon": mode}
        return [
            dac.SplitterPanel(description(localize_component(label, locale)), collapsible=value)
            for label in ("第一面板", "第二面板", "第三面板")
        ]

    app.clientside_callback(
        "function () { return ['30%', '40%', '30%']; }",
        Output("splitter-reset", "sizes"),
        Input("splitter-reset", "n_dragger_double_click"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("splitter-events-output", "code"),
        inputs={
            "sizes": Input("splitter-events", "sizes"),
            "collapsed": Input("splitter-events", "collapsed"),
            "changes": Input("splitter-events", "n_resize_end"),
            "collapses": Input("splitter-events", "n_collapse"),
            "index": Input("splitter-events", "draggerDoubleClickIndex"),
            "double_clicks": Input("splitter-events", "n_dragger_double_click"),
        },
    )
    def show_splitter_events(sizes, collapsed, changes, collapses, index, double_clicks):
        return json.dumps(
            {
                "sizes": sizes,
                "collapsed": collapsed,
                "resizes": changes or 0,
                "collapses": collapses or 0,
                "doubleClickIndex": index,
                "doubleClicks": double_clicks or 0,
            },
            ensure_ascii=False,
            indent=2,
        )
