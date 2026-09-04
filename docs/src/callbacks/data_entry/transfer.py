"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output


def register_callbacks(app):
    @app.callback(Output("transfer-one-way", "disabled"), Input("transfer-disabled-switch", "checked"))
    def toggle_transfer_disabled(checked):
        return bool(checked)

    @app.callback(
        Output("transfer-state-output", "code"),
        inputs={
            "target_keys": Input("transfer-state", "targetKeys"),
            "selected_keys": Input("transfer-state", "selectedKeys"),
            "source_selected_keys": Input("transfer-state", "sourceSelectedKeys"),
            "target_selected_keys": Input("transfer-state", "targetSelectedKeys"),
            "direction": Input("transfer-state", "direction"),
            "move_keys": Input("transfer-state", "moveKeys"),
            "search_direction": Input("transfer-state", "searchDirection"),
            "search_value": Input("transfer-state", "searchValue"),
            "scroll_direction": Input("transfer-state", "scrollDirection"),
            "scroll_position": Input("transfer-state", "scrollPosition"),
        },
    )
    def show_transfer_state(**values):
        return "\n".join(f"{name}={value!r}" for name, value in values.items())
