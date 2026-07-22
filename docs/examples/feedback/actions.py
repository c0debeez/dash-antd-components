import time

from dash import Input, Output

import dash_antd_components as dac

from ..spec import DemoSpec


def modal():
    return dac.Space(
        [
            dac.Button("打开模态框", id="usage-open-modal", type="primary"),
            dac.Modal(
                dac.Paragraph("这是由 Button 触发并通过 Dash 浏览器端回调控制的模态框。"),
                id="usage-button-modal",
                title="基础模态框",
                open=False,
                okText="确认",
                cancelText="取消",
            ),
        ]
    )


def loading():
    return dac.Button("按钮示例", id="feedback-auto-spin-demo", type="primary")


def browser_action():
    return dac.Button(
        "下载浏览器端生成的文本",
        type="dashed",
        icon=dac.Icon(icon="DownloadOutlined"),
        onClick={
            "function": "button.downloadText",
            "options": {"filename": "dash-ant-design-example.txt", "content": "Generated in the browser."},
        },
    )


MODAL_JS = """function (openClicks, confirms, cancels) {
    return dash_clientside.callback_context.triggered_id === "usage-open-modal";
}"""

MODAL_CALLBACK = '''app.clientside_callback(
    """function (openClicks, confirms, cancels) {
        return dash_clientside.callback_context.triggered_id === "usage-open-modal";
    }""",
    Output("usage-button-modal", "open"),
    Input("usage-open-modal", "n_clicks"),
    Input("usage-button-modal", "n_confirms"),
    Input("usage-button-modal", "n_cancels"),
    prevent_initial_call=True,
)'''

LOADING_CALLBACK = """@app.callback(
    Input("feedback-auto-spin-demo", "n_clicks"),
    running=[
        (Output("feedback-auto-spin-demo", "loading"), True, False),
        (Output("feedback-auto-spin-demo", "children"), "处理中", "按钮示例"),
    ],
    prevent_initial_call=True,
)
def update_loading(_):
    time.sleep(1)"""

DOWNLOAD_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.button = dacfuncs.button || {};

dacfuncs.button.downloadText = function (payload, options) {
    const filename = options?.filename || "dash-ant-design.txt";
    const content = options?.content || JSON.stringify(payload, null, 2);
    const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = filename;
    anchor.click();
    URL.revokeObjectURL(url);
};"""

DEMOS = (
    DemoSpec(
        "modal",
        "modal",
        "Button 打开模态框",
        "使用浏览器端回调控制 Modal。",
        modal,
        javascript=MODAL_JS,
        python_callback=MODAL_CALLBACK,
    ),
    DemoSpec(
        "loading",
        "button",
        "Button 自动加载状态",
        "回调运行期间切换 loading。",
        loading,
        python_callback=LOADING_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "browser-action",
        "button",
        "Button onClick 高级用法",
        "直接执行浏览器端操作。",
        browser_action,
        javascript=DOWNLOAD_JS,
        source="dash",
    ),
)


def register_callbacks(app):
    app.clientside_callback(
        MODAL_JS,
        Output("usage-button-modal", "open"),
        Input("usage-open-modal", "n_clicks"),
        Input("usage-button-modal", "n_confirms"),
        Input("usage-button-modal", "n_cancels"),
        prevent_initial_call=True,
    )

    @app.callback(
        Input("feedback-auto-spin-demo", "n_clicks"),
        running=[
            (Output("feedback-auto-spin-demo", "loading"), True, False),
            (Output("feedback-auto-spin-demo", "children"), "处理中", "按钮示例"),
        ],
        prevent_initial_call=True,
    )
    def auto_spin(_):
        time.sleep(1)
