"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac


def _panel(title, description, *, class_name="min-h-36"):
    return html.Div(
        [
            dac.Title(title, level=5, className="m-0"),
            dac.Paragraph(description, className="mb-0 text-[var(--ant-color-text-secondary)]"),
        ],
        className=(
            f"{class_name} relative flex flex-col justify-center rounded-lg "
            "border border-solid border-[var(--ant-color-border)] "
            "bg-[var(--ant-color-bg-container)] p-6"
        ),
    )


def duration():
    return dac.Flex(
        [
            dac.BorderBeam(_panel("快速", "3 秒", class_name="min-h-28 min-w-44"), duration=3),
            dac.BorderBeam(_panel("默认", "6 秒", class_name="min-h-28 min-w-44"), duration=6),
            dac.BorderBeam(_panel("缓慢", "12 秒", class_name="min-h-28 min-w-44"), duration=12),
        ],
        gap="middle",
        wrap=True,
    )


def size():
    return dac.Flex(
        [
            dac.BorderBeam(_panel("紧凑", "56px", class_name="min-h-28 min-w-44"), size=56),
            dac.BorderBeam(_panel("默认", "100px", class_name="min-h-28 min-w-44"), size=100),
            dac.BorderBeam(_panel("扩展", "160px", class_name="min-h-28 min-w-44"), size=160),
        ],
        gap="middle",
        wrap=True,
    )


def register_callbacks(app):
    @app.callback(
        Output("border-beam-dash", "duration"),
        Output("border-beam-dash", "size"),
        Output("border-beam-dash", "color"),
        Output("border-beam-state", "code"),
        inputs={
            "duration": Input("border-beam-duration", "value"),
            "size": Input("border-beam-size", "value"),
            "color": Input("border-beam-color", "value"),
        },
    )
    def configure_border_beam(duration, size, color):
        state = f"duration={duration}, size={size}, color={color}"
        return duration, size, color, state
