from __future__ import annotations

from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec

QR_VALUE = "https://ant.design/"
QR_ICON = "https://gw.alipayobjects.com/zos/rmsportal/KDpgvguMpGfqaHPjicRK.svg"


def basic():
    return dac.QRCode(value=QR_VALUE)


def icon():
    return dac.QRCode(
        value=QR_VALUE,
        icon=QR_ICON,
        iconSize=40,
        errorLevel="H",
    )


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


def custom_status():
    return dac.Space(
        [
            dac.QRCode(
                id="qr-code-custom-expired",
                value=QR_VALUE,
                status="expired",
                statusRender=html.Span(
                    "点击刷新",
                    role="button",
                    tabIndex=0,
                    className="dac-qr-code-status-refresh",
                    style={"color": "var(--ant-color-primary)", "cursor": "pointer"},
                ),
            ),
            dac.QRCode(
                id="qr-code-custom-scanned",
                value=QR_VALUE,
                status="scanned",
                statusRender=html.Span("已扫描", style={"color": "var(--ant-color-success)"}),
            ),
        ]
    )


def render_type():
    return dac.Space(
        [
            dac.Flex(
                [dac.QRCode(value=QR_VALUE, type="canvas"), html.Code("canvas")],
                vertical=True,
                gap="small",
                align="center",
            ),
            dac.Flex(
                [dac.QRCode(value=QR_VALUE, type="svg"), html.Code("svg")],
                vertical=True,
                gap="small",
                align="center",
            ),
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


def color():
    return dac.Space(
        [
            dac.QRCode(value=QR_VALUE, color="#1677ff"),
            dac.QRCode(value=QR_VALUE, color="#52c41a", bgColor="#f6ffed"),
            dac.QRCode(value=QR_VALUE, color="#722ed1", bgColor="#f9f0ff"),
        ],
        wrap=True,
    )


def download():
    return dac.Flex(
        [
            dac.QRCode(
                id="qr-code-download",
                value=QR_VALUE,
                type="canvas",
                icon=QR_ICON,
                errorLevel="H",
            ),
            dac.Button("下载", id="qr-code-download-button", type="primary"),
            html.Span(
                "",
                id="qr-code-download-result",
                className="text-[var(--ant-color-text-secondary)]",
            ),
        ],
        vertical=True,
        gap="medium",
        align="center",
    )


def error_level():
    return dac.Space(
        [
            dac.Flex(
                [dac.QRCode(value=QR_VALUE, errorLevel=level), html.Code(level)],
                vertical=True,
                gap="small",
                align="center",
            )
            for level in ("L", "M", "Q", "H")
        ],
        wrap=True,
    )


def advanced():
    return dac.Popover(
        dac.QRCode(
            value=QR_VALUE,
            size=96,
            icon=QR_ICON,
            errorLevel="H",
        ),
        title="扫描二维码",
        content=QR_VALUE,
    )


def semantic_style():
    return dac.Space(
        [
            dac.QRCode(
                value=QR_VALUE,
                classNames={"root": "qr-code-semantic-root"},
                styles={
                    "root": {
                        "border": "2px dashed var(--ant-color-primary)",
                        "borderRadius": 8,
                    }
                },
            ),
            dac.QRCode(
                value=QR_VALUE,
                status="scanned",
                classNames={"function": "qrCode.semanticClassNames"},
                styles={"function": "qrCode.semanticStyles"},
            ),
        ],
        wrap=True,
    )


def dash_state():
    return dac.Flex(
        [
            dac.QRCode(
                id="qr-code-state",
                value=QR_VALUE,
                status="expired",
                statusRender=html.Span(
                    "点击刷新",
                    role="button",
                    tabIndex=0,
                    className="dac-qr-code-status-refresh",
                    style={"color": "var(--ant-color-primary)", "cursor": "pointer"},
                ),
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": dac.Prism(
                            "status='expired'\nn_refresh=0",
                            id="qr-code-state-output",
                            className="m-0 rounded bg-[var(--ant-color-fill-quaternary)] p-3",
                            language="json",
                            theme="system",
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
        align="center",
    )


QR_CODE_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.qrCode = dacfuncs.qrCode || {};

dacfuncs.qrCode.semanticClassNames = function () {
    return { root: "qr-code-semantic-function-root", cover: "qr-code-semantic-cover" };
};

dacfuncs.qrCode.semanticStyles = function () {
    return {
        root: {
            border: "2px dashed var(--ant-color-success)",
            borderRadius: 8
        },
        cover: { color: "var(--ant-color-success)" }
    };
};
"""

SIZE_CALLBACK = """
@app.callback(
    Output("qr-code-size", "size"),
    Input("qr-code-size-slider", "value"),
)
def resize_qr_code(size):
    return size
"""

DOWNLOAD_CALLBACK = """
app.clientside_callback(
    '''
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
    ''',
    Output("qr-code-download-result", "children"),
    Input("qr-code-download-button", "n_clicks"),
    prevent_initial_call=True,
)
"""

STATE_CALLBACK = """
@app.callback(
    Output("qr-code-state", "status"),
    Output("qr-code-state-output", "code"),
    Input("qr-code-state", "n_refresh"),
)
def show_qr_code_state(n_refresh):
    refreshed = bool(n_refresh)
    status = "active" if refreshed else "expired"
    return status, f"status={status!r}\\nn_refresh={n_refresh or 0}"
"""

DEMOS = (
    DemoSpec("qr-code-basic", "qr-code", "基本使用", "将文本或链接转换为二维码", basic),
    DemoSpec("qr-code-icon", "qr-code", "带 Icon 的例子", "在二维码中嵌入图片", icon),
    DemoSpec("qr-code-status", "qr-code", "不同的状态", "展示二维码的四种内置状态", status),
    DemoSpec(
        "qr-code-custom-status",
        "qr-code",
        "自定义状态渲染器",
        "通过 ReactNode 直接自定义状态内容",
        custom_status,
    ),
    DemoSpec("qr-code-type", "qr-code", "自定义渲染类型", "支持 Canvas 和 SVG 渲染", render_type),
    DemoSpec(
        "qr-code-size",
        "qr-code",
        "自定义尺寸",
        "使用滑动输入条实时调整二维码尺寸",
        size,
        python_callback=SIZE_CALLBACK,
    ),
    DemoSpec("qr-code-color", "qr-code", "自定义颜色", "设置前景色和背景色", color),
    DemoSpec(
        "qr-code-download",
        "qr-code",
        "下载二维码",
        "将 Canvas 二维码下载为 PNG 文件",
        download,
        python_callback=DOWNLOAD_CALLBACK,
    ),
    DemoSpec("qr-code-error-level", "qr-code", "纠错比例", "比较四种纠错等级", error_level, wide=True),
    DemoSpec("qr-code-advanced", "qr-code", "高级用法", "结合 Popover 展示紧凑二维码", advanced),
    DemoSpec(
        "qr-code-semantic-style",
        "qr-code",
        "自定义语义结构的样式和类",
        "使用对象或命名浏览器函数自定义语义结构",
        semantic_style,
        javascript=QR_CODE_JS,
    ),
    DemoSpec(
        "qr-code-dash-state",
        "qr-code",
        "Dash 刷新事件",
        "监听过期二维码的刷新次数并更新状态",
        dash_state,
        python_callback=STATE_CALLBACK,
        source="dash",
    ),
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
