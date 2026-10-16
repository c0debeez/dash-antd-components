"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import ALL, Input, Output, State, ctx, no_update

from ...utils.i18n import localize_component


def register_callbacks(app):  # noqa: C901
    @app.callback(
        Output("modal-basic", "open"),
        prevent_initial_call=True,
        inputs={
            "_": Input("modal-basic-open", "n_clicks"),
            "__": Input("modal-basic", "n_confirm"),
            "___": Input("modal-basic", "n_cancel"),
        },
    )
    def control_basic_modal(_, __, ___):
        return ctx.triggered_id == "modal-basic-open"

    @app.callback(
        Output("modal-footer", "open"),
        prevent_initial_call=True,
        inputs={
            "_": Input("modal-footer-open", "n_clicks"),
            "__": Input("modal-footer-back", "n_clicks"),
            "___": Input("modal-footer-submit", "n_clicks"),
        },
    )
    def control_footer_modal(_, __, ___):
        return ctx.triggered_id == "modal-footer-open"

    @app.callback(
        Output("modal-loading", "open"),
        Output("modal-loading", "loading"),
        prevent_initial_call=True,
        inputs={
            "_": Input("modal-loading-open", "n_clicks"),
            "__": Input("modal-loading", "n_confirm"),
            "___": Input("modal-loading", "n_cancel"),
        },
    )
    def control_loading_modal(_, __, ___):
        opened = ctx.triggered_id == "modal-loading-open"
        return opened, opened

    @app.callback(
        Output("modal-button-props", "open"),
        prevent_initial_call=True,
        inputs={
            "_": Input("modal-button-props-open", "n_clicks"),
            "__": Input("modal-button-props", "n_confirm"),
            "___": Input("modal-button-props", "n_cancel"),
        },
    )
    def control_button_props_modal(_, __, ___):
        return ctx.triggered_id == "modal-button-props-open"

    @app.callback(
        Output("modal-width-large", "open"),
        Output("modal-width-fluid", "open"),
        prevent_initial_call=True,
        inputs={
            "large_open": Input("modal-width-large-open", "n_clicks"),
            "fluid_open": Input("modal-width-fluid-open", "n_clicks"),
            "large_confirms": Input("modal-width-large", "n_confirm"),
            "fluid_confirms": Input("modal-width-fluid", "n_confirm"),
            "large_cancels": Input("modal-width-large", "n_cancel"),
            "fluid_cancels": Input("modal-width-fluid", "n_cancel"),
        },
    )
    def control_width_modals(**_):
        return (
            ctx.triggered_id == "modal-width-large-open",
            ctx.triggered_id == "modal-width-fluid-open",
        )

    @app.callback(
        Output("modal-confirm", "type"),
        Output("modal-confirm", "title"),
        Output("modal-confirm", "content"),
        Output("modal-confirm", "open"),
        prevent_initial_call=True,
        inputs={
            "_": Input({"type": "modal-confirm-method", "index": ALL}, "n_clicks"),
            "locale": State("locale", "data"),
        },
    )
    def show_confirm_modal(_, locale):
        triggered_id = ctx.triggered_id
        if not isinstance(triggered_id, dict):
            return no_update, no_update, no_update, no_update
        modal_type = triggered_id["index"]
        titles = {
            "confirm": "请确认",
            "info": "信息",
            "success": "操作成功",
            "warning": "请注意",
            "error": "操作失败",
        }
        return (
            modal_type,
            localize_component(titles[modal_type], locale),
            localize_component("这是函数式模态框的内容。", locale),
            True,
        )

    @app.callback(
        Output("modal-async", "open"),
        running=[(Output("modal-async", "confirmLoading"), True, False)],
        prevent_initial_call=True,
        inputs={
            "_": Input("modal-async-open", "n_clicks"),
            "confirms": Input("modal-async", "n_confirm"),
            "__": Input("modal-async", "n_cancel"),
        },
    )
    def control_async_modal(_, confirms, __):
        if ctx.triggered_id == "modal-async-open":
            return True
        if ctx.triggered_id == "modal-async" and confirms:
            time.sleep(2)
        return False

    @app.callback(
        Output("modal-mask-blur", "open"),
        Output("modal-mask-dim", "open"),
        Output("modal-mask-none", "open"),
        prevent_initial_call=True,
        inputs={
            "blur_open": Input("modal-mask-blur-open", "n_clicks"),
            "dim_open": Input("modal-mask-dim-open", "n_clicks"),
            "none_open": Input("modal-mask-none-open", "n_clicks"),
            "blur_confirms": Input("modal-mask-blur", "n_confirm"),
            "dim_confirms": Input("modal-mask-dim", "n_confirm"),
            "none_confirms": Input("modal-mask-none", "n_confirm"),
            "blur_cancels": Input("modal-mask-blur", "n_cancel"),
            "dim_cancels": Input("modal-mask-dim", "n_cancel"),
            "none_cancels": Input("modal-mask-none", "n_cancel"),
        },
    )
    def control_mask_modals(**_):
        return (
            ctx.triggered_id == "modal-mask-blur-open",
            ctx.triggered_id == "modal-mask-dim-open",
            ctx.triggered_id == "modal-mask-none-open",
        )

    @app.callback(
        Output("modal-style-object", "open"),
        Output("modal-style-function", "open"),
        prevent_initial_call=True,
        inputs={
            "object_open": Input("modal-style-object-open", "n_clicks"),
            "function_open": Input("modal-style-function-open", "n_clicks"),
            "object_confirms": Input("modal-style-object", "n_confirm"),
            "function_confirms": Input("modal-style-function", "n_confirm"),
            "object_cancels": Input("modal-style-object", "n_cancel"),
            "function_cancels": Input("modal-style-function", "n_cancel"),
        },
    )
    def control_style_modals(**_):
        return (
            ctx.triggered_id == "modal-style-object-open",
            ctx.triggered_id == "modal-style-function-open",
        )

    @app.callback(
        Output("modal-state", "open"),
        Output("modal-state-output", "code"),
        inputs={
            "_": Input("modal-state-open", "n_clicks"),
            "confirms": Input("modal-state", "n_confirm"),
            "cancels": Input("modal-state", "n_cancel"),
            "after_closes": Input("modal-state", "n_after_close"),
        },
    )
    def show_modal_state(_, confirms, cancels, after_closes):
        opened = ctx.triggered_id == "modal-state-open"
        state = f"open={opened!r}\nn_confirm={confirms or 0}\nn_cancel={cancels or 0}\nn_after_close={after_closes or 0}"
        if ctx.triggered_id == "modal-state":
            return False, state
        if ctx.triggered_id == "modal-state-open":
            return True, state
        return no_update, state
