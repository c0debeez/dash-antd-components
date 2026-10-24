"""Dash callback error reporting."""

from __future__ import annotations

import uuid

from dash import Input, Output, set_props
from loguru import logger

import dash_antd_components as dac

from ...extensions.init_logging import log_page_navigation, mark_callback_error
from ...layouts.app.common import (
    CLIENT_ERROR_SINK_ID,
    ERROR_FRAGMENT_ID,
    ERROR_MESSAGE_MAX_COUNT,
    ERROR_MESSAGE_MAX_LENGTH,
)


def callback_error_content(error: Exception) -> str:
    detail = " ".join(str(error).split()) or error.__class__.__name__
    if len(detail) > ERROR_MESSAGE_MAX_LENGTH:
        detail = f"{detail[: ERROR_MESSAGE_MAX_LENGTH - 1]}…"
    return f"操作失败：{detail}"


def handle_callback_error(error: Exception) -> None:
    details = mark_callback_error(error)
    if details.get("function") == "app.routing.render_route":
        log_page_navigation(500)
    context = f": {details['function']}" if details.get("function") else ""
    context += f" on {details['page_path']}" if details.get("page_path") else ""
    logger.bind(event="dash_callback_error").opt(exception=error).error("Dash callback failed{}", context)
    set_props(
        ERROR_FRAGMENT_ID,
        {
            "children": dac.Message(
                content=callback_error_content(error),
                type="error",
                duration=6,
                config={"maxCount": ERROR_MESSAGE_MAX_COUNT},
                key=str(uuid.uuid4()),
            )
        },
    )


def register_callbacks(app) -> None:
    @app.callback(
        Output(CLIENT_ERROR_SINK_ID, "children"),
        Input("client-error", "data"),
        prevent_initial_call=True,
    )
    def report_client_error(payload):
        if not isinstance(payload, dict):
            raise RuntimeError("Unknown dash-antd-components client error")
        message = payload.get("message") or "Unknown dash-antd-components client error"
        function_name = payload.get("functionName")
        if function_name and str(function_name) not in message:
            message = f'{message} Function reference: "{function_name}".'
        raise RuntimeError(message)
