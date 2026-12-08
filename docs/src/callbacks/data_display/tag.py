"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import ALL, Input, Output, State

from ...layouts.data_display.tag.layout import TAG_ANIMATION_JS, TAG_DND_CALLBACK_JS, edit_tags


def register_callbacks(app):
    app.callback(
        Output("tag-editor-state", "data"),
        Output("tag-editor-tags", "children"),
        Output("tag-editor-select", "options"),
        Output("tag-editor-select", "value"),
        Output("tag-editor-input", "value"),
        Input("tag-editor-select", "value"),
        Input("tag-editor-save", "n_clicks"),
        Input("tag-editor-input", "n_submit"),
        Input({"type": "tag-editor-item", "key": ALL}, "n_close"),
        State("tag-editor-input", "value"),
        State("tag-editor-state", "data"),
        prevent_initial_call=True,
    )(edit_tags)

    app.clientside_callback(
        TAG_ANIMATION_JS,
        Output("tag-animation-tags", "children"),
        Output("tag-animation-remove", "disabled"),
        Input("tag-animation-add", "n_clicks"),
        Input("tag-animation-remove", "n_clicks"),
        State("tag-animation-tags", "children"),
        prevent_initial_call=True,
        running=[(Output("tag-animation-add", "disabled"), True, False)],
    )

    app.clientside_callback(
        TAG_DND_CALLBACK_JS,
        Output("tag-drag-order", "children"),
        Input("tag-drag-provider", "dragEvent"),
        State("tag-drag-order", "children"),
        prevent_initial_call=True,
    )

    @app.callback(Output("tag-close-output", "code"), Input("tag-close-control", "n_close"))
    def show_tag_close(n_close):
        return f"n_close={n_close or 0}"

    @app.callback(
        Output("tag-checkable-output", "code"),
        Input("tag-checkable", "checked"),
    )
    def show_checkable_tag(checked):
        return f"checked={checked!r}"

    @app.callback(
        Output("tag-group-output", "code"),
        Input("tag-group-single", "value"),
    )
    def show_tag_group(value):
        return f"value={value!r}"

    @app.callback(
        Output("tag-state-output", "code"),
        Input("tag-state", "value"),
    )
    def show_tag_state(value):
        return f"value={value!r}"
