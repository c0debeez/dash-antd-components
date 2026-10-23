"""PDFViewer examples composed with ordinary Dash controls."""

from typing import Any, cast

from dash import get_asset_url

import dash_antd_components as dac

from ...spec import DemoSpec


def basic():
    return dac.PDFViewer(
        src=f"{get_asset_url('documents/demo.pdf')}?v=2",
        style={"height": 480},
    )


def pagination():
    def tool_button(button_id, icon, label):
        return dac.Tooltip(
            dac.Button(
                id=button_id,
                icon=dac.Icon(icon=icon),
                shape="round",
                **cast(dict[str, Any], {"aria-label": label}),
            ),
            title=label,
        )

    return dac.Flex(
        [
            dac.Flex(
                [
                    dac.Pagination(
                        id="pdf-page-control",
                        total=1,
                        pageSize=1,
                        showSizeChanger=False,
                        simple=True,
                    ),
                    dac.Space(
                        [
                            tool_button("pdf-zoom-out", "zoom-out-outlined", "缩小页面"),
                            dac.Select(
                                id="pdf-scale-control",
                                value="fit",
                                options=[
                                    {"label": "适应宽度", "value": "fit"},
                                    {"label": "50%", "value": "0.5"},
                                    {"label": "75%", "value": "0.75"},
                                    {"label": "100%", "value": "1"},
                                    {"label": "125%", "value": "1.25"},
                                    {"label": "150%", "value": "1.5"},
                                    {"label": "175%", "value": "1.75"},
                                    {"label": "200%", "value": "2"},
                                ],
                                style={"width": 140},
                                **cast(dict[str, Any], {"aria-label": "页面缩放比例"}),
                            ),
                            tool_button("pdf-zoom-in", "zoom-in-outlined", "放大页面"),
                            tool_button("pdf-rotate", "rotate-right-outlined", "顺时针旋转"),
                        ],
                        size="small",
                    ),
                    dac.CheckableTagGroup(
                        id="pdf-layer-control",
                        options=[
                            {"label": "可选取文字", "value": "text"},
                            {"label": "显示链接与批注", "value": "annotations"},
                            {"label": "填写表单", "value": "forms"},
                        ],
                        multiple=True,
                        value=["text", "annotations", "forms"],
                        classNames={"root": "gap-2"},
                        styles={
                            "root": {
                                "padding": "4px 8px",
                                "border": "1px dashed var(--ant-color-border)",
                                "borderRadius": "var(--ant-border-radius)",
                            }
                        },
                    ),
                ],
                wrap=True,
                align="center",
                justify="space-between",
                gap="small",
                style={"width": "100%"},
            ),
            dac.PDFViewer(
                id="pdf-page-viewer",
                src=f"{get_asset_url('documents/demo.pdf')}?v=2",
                renderForms=True,
                style={"height": 0, "flex": 1, "minHeight": 0},
            ),
            dac.Fragment(id="pdf-subscription-notification"),
        ],
        vertical=True,
        gap="middle",
        style={"height": 480},
    )


DEMOS = (
    DemoSpec(
        "pdf-basic",
        "pdf",
        "基本展示",
        "从 URL 加载现有 PDF。",
        basic,
        source="dash",
        python_preamble="from dash import get_asset_url\nimport dash_antd_components as dac",
    ),
    DemoSpec(
        "pdf-pagination",
        "pdf",
        "分页与阅读控制",
        "分页阅读、选择页面宽度倍率或旋转页面，并控制文字选取、链接批注和表单填写。"
        "100% 即适应宽度；第 5 页包含可填写的表单，填写时须开启链接与批注。勾选订阅会显示通知。",
        pagination,
        source="dash",
        python_preamble=(
            "from dash import Input, Output, State, ctx, get_asset_url, no_update\nimport dash_antd_components as dac"
        ),
        python_callback="""
@app.callback(Output("pdf-page-control", "total"), Input("pdf-page-viewer", "numPages"))
def update_page_count(num_pages):
    return num_pages or 1

@app.callback(Output("pdf-page-viewer", "pageNumber"), Input("pdf-page-control", "current"))
def turn_page(current):
    return current or 1

@app.callback(
    Output("pdf-page-viewer", "rotate"),
    Input("pdf-rotate", "n_clicks"),
    prevent_initial_call=True,
)
def rotate_page(clicks):
    return ((clicks or 0) * 90) % 360

@app.callback(
    Output("pdf-page-viewer", "scale"),
    Input("pdf-scale-control", "value"),
    prevent_initial_call=True,
)
def set_scale(selection):
    return 1 if selection in (None, "fit") else float(selection)

@app.callback(
    Output("pdf-scale-control", "value"),
    Input("pdf-zoom-out", "n_clicks"),
    Input("pdf-zoom-in", "n_clicks"),
    State("pdf-scale-control", "value"),
    prevent_initial_call=True,
)
def step_scale(_zoom_out, _zoom_in, selection):
    scale = 1 if selection in (None, "fit") else float(selection)
    step = -0.25 if ctx.triggered_id == "pdf-zoom-out" else 0.25
    return f"{min(2, max(0.5, scale + step)):g}"

@app.callback(
    Output("pdf-layer-control", "value"),
    Output("pdf-page-viewer", "renderTextLayer"),
    Output("pdf-page-viewer", "renderAnnotationLayer"),
    Output("pdf-page-viewer", "renderForms"),
    Input("pdf-layer-control", "value"),
    prevent_initial_call=True,
)
def configure_layers(selection):
    selected = set(selection or [])
    if "annotations" not in selected and "forms" in selected:
        selected.remove("forms")
        selection = [layer for layer in selection if layer != "forms"]
    else:
        selection = no_update
    return selection, "text" in selected, "annotations" in selected, "forms" in selected

@app.callback(
    Output("pdf-subscription-notification", "children"),
    Input("pdf-page-viewer", "formEvent"),
    State("locale", "data"),
    prevent_initial_call=True,
)
def notify_subscription(event, locale):
    if not event or event.get("name") != "subscribe" or event.get("pageNumber") != 5:
        return no_update
    enabled = bool(event.get("checked"))
    english = str(locale).lower().startswith("en")
    return dac.Notification(
        title=("Subscription enabled" if enabled else "Subscription disabled")
        if english
        else ("订阅已开启" if enabled else "订阅已取消"),
        type="success" if enabled else "info",
        key=f"pdf-subscription-{enabled}",
    )
""",
    ),
)
