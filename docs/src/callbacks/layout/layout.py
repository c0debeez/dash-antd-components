"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

import dash_antd_components as dac


def register_callbacks(app):
    @app.callback(
        Output("layout-custom-sider", "collapsed"),
        Output("layout-custom-trigger-button", "icon"),
        Input("layout-custom-trigger-button", "n_clicks"),
        State("layout-custom-sider", "collapsed"),
        prevent_initial_call=True,
    )
    def toggle_custom_sider(_, collapsed):
        collapsed = not collapsed
        icon = "menu-unfold" if collapsed else "menu-fold"
        return collapsed, dac.Icon(icon=(icon) + "-outlined")

    @app.callback(
        Output("layout-responsive-state", "children"),
        inputs={
            "broken": Input("layout-responsive-sider", "breakpointBroken"),
            "collapsed": Input("layout-responsive-sider", "collapsed"),
            "collapse_type": Input("layout-responsive-sider", "collapseType"),
        },
    )
    def show_responsive_state(broken, collapsed, collapse_type):
        return f"breakpoint: {broken}, collapsed: {collapsed}, type: {collapse_type or '-'}"

    @app.callback(Output("layout-overlay-sider", "trigger"), Input("layout-overlay-sider", "collapsed"))
    def update_overlay_trigger(collapsed):
        icon = "menu-unfold" if collapsed else "menu-fold"
        return dac.Icon(icon=(icon) + "-outlined")
