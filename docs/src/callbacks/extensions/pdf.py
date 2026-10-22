"""Callbacks for the PDFViewer examples."""

from dash import Input, Output, State, ctx, no_update

import dash_antd_components as dac


def register_callbacks(app):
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
