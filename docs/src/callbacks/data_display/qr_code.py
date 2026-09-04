"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output

import dash_antd_components as dac

QR_VALUE = "https://ant.design/"


def status():
    return dac.Space(
        [
            dac.QRCode(value=QR_VALUE, status="active"),
            dac.QRCode(value=QR_VALUE, status="expired"),
            dac.QRCode(value=QR_VALUE, status="loading"),
            dac.QRCode(value=QR_VALUE, status="scanned"),
        ],
        wrap=True,
    )


def size():
    return dac.Flex(
        [
            dac.QRCode(id="qr-code-size", value=QR_VALUE, size=160),
            dac.Slider(
                id="qr-code-size-slider",
                value=160,
                min=80,
                max=240,
                step=8,
                style={"width": 240},
            ),
        ],
        vertical=True,
        gap="medium",
        align="center",
    )


def register_callbacks(app):
    @app.callback(Output("qr-code-size", "size"), Input("qr-code-size-slider", "value"))
    def resize_qr_code(size):
        return size

    app.clientside_callback(
        """
        function (nClicks) {
            if (!nClicks) {
                return dash_clientside.no_update;
            }
            const canvas = document.querySelector("#qr-code-download canvas");
            if (!canvas) {
                return "未找到二维码画布";
            }
            const link = document.createElement("a");
            link.download = "qr-code.png";
            link.href = canvas.toDataURL("image/png");
            link.click();
            return document.documentElement.lang === "en-us" ? "Downloaded" : "已下载";
        }
        """,
        Output("qr-code-download-result", "children"),
        Input("qr-code-download-button", "n_clicks"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("qr-code-state", "status"),
        Output("qr-code-state-output", "code"),
        Input("qr-code-state", "n_refresh"),
    )
    def show_qr_code_state(n_refresh):
        refreshed = bool(n_refresh)
        status = "active" if refreshed else "expired"
        return status, f"status={status!r}\nn_refresh={n_refresh or 0}"
