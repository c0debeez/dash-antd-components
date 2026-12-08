"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

import time

from dash import ALL, Input, Output, State, ctx, no_update

from ...layouts.feedback.modal.layout import CONFIRM_OPEN_JS, CONTROLLED_OPEN_JS
from ...utils.i18n import localize_component


def register_callbacks(app):  # noqa: C901
    register_parity_callbacks(app)
    register_timed_confirmation_callbacks(app)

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
        Output("modal-loading-timer", "disabled"),
        Output("modal-loading-timer", "n_intervals"),
        Input("modal-loading-open", "n_clicks"),
        Input("modal-loading", "n_confirm"),
        Input("modal-loading", "n_cancel"),
        Input("modal-loading-timer", "n_intervals"),
        prevent_initial_call=True,
    )
    def control_loading_modal(_, __, ___, ticks):
        if ctx.triggered_id == "modal-loading-open":
            return True, True, False, 0
        if ctx.triggered_id == "modal-loading-timer":
            return (no_update, False, True, no_update) if ticks else (no_update,) * 4
        return False, False, True, 0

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
        Output("modal-width-fluid", "width"),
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
        responsive = {"xs": "90%", "sm": "80%", "md": "70%", "lg": "60%", "xl": "50%", "xxl": "40%"}
        return (
            ctx.triggered_id == "modal-width-large-open",
            ctx.triggered_id == "modal-width-fluid-open",
            responsive,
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


def register_parity_callbacks(app):
    for modal_id in (
        "modal-footer-render",
        "modal-locale",
        "modal-position-top",
        "modal-position-centered",
        "modal-draggable",
        "modal-route",
    ):
        app.clientside_callback(
            CONTROLLED_OPEN_JS,
            Output(modal_id, "open"),
            Input(f"{modal_id}-open", "n_clicks"),
            Input(modal_id, "n_confirm"),
            prevent_initial_call=True,
        )
    for modal_id in ("modal-confirm-basic", "modal-confirm-delete", "modal-confirm-disabled"):
        app.clientside_callback(
            CONFIRM_OPEN_JS,
            Output(modal_id, "open"),
            Input(f"{modal_id}-open", "n_clicks"),
            prevent_initial_call=True,
        )

    @app.callback(
        Output("modal-context", "open"),
        Output("modal-context", "content"),
        Input("modal-context-open", "n_clicks"),
        State("modal-context-value", "value"),
        prevent_initial_call=True,
    )
    def open_context(_, value):
        return True, value

    @app.callback(
        Output("modal-context-result", "children"),
        Input("modal-context", "confirmed"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def show_context_result(confirmed, locale):
        return no_update if confirmed is None else localize_component("已确认" if confirmed else "已取消", locale)

    @app.callback(Output("modal-locale-provider", "locale"), Input("modal-locale-choice", "value"))
    def set_modal_locale(locale):
        return locale


def register_timed_confirmation_callbacks(app):
    @app.callback(
        Output("modal-manual", "open"),
        Output("modal-manual", "children"),
        Output("modal-manual-timer", "disabled"),
        Output("modal-manual-timer", "n_intervals"),
        Input("modal-manual-open", "n_clicks"),
        Input("modal-manual-close", "n_clicks"),
        Input("modal-manual", "n_cancel"),
        Input("modal-manual-timer", "n_intervals"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def update_countdown(_, close_clicks, cancels, ticks, locale):
        trigger = ctx.triggered_id
        label = localize_component("将在 {seconds} 秒后关闭", locale)
        ticks = ticks or 0
        if trigger == "modal-manual-open":
            return True, label.format(seconds=5), False, 0
        if trigger == "modal-manual-timer" and 0 < ticks < 5:
            return no_update, label.format(seconds=5 - ticks), False, no_update
        if (trigger == "modal-manual-close" and close_clicks) or (trigger == "modal-manual" and cancels) or ticks >= 5:
            return False, no_update, True, 0
        return (no_update,) * 4

    @app.callback(
        Output("modal-confirm-save", "open"),
        Output("modal-confirm-save-error", "hidden"),
        Input("modal-confirm-save-open", "n_clicks"),
        Input("modal-confirm-save", "n_confirm"),
        State("modal-confirm-save-fail", "checked"),
        running=[(Output("modal-confirm-save", "confirmLoading"), True, False)],
        prevent_initial_call=True,
    )
    def save_confirmation(_, confirms, fail):
        if ctx.triggered_id == "modal-confirm-save-open":
            return True, True
        if confirms:
            time.sleep(1)
            return no_update if fail else False, not fail
        return no_update, no_update
