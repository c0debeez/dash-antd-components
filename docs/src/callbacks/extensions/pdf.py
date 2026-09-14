"""Import AIO callbacks before Dash setup; keep demo actions outside the reader."""

from dash import Input, Output, State, ctx, get_asset_url, no_update

from ...layouts.extensions.pdf.aio import PDFReaderAIO
from ...layouts.extensions.pdf.gallery import get_example


def change_example(contents, _reset, _encrypted, filename, config):
    trigger = ctx.triggered_id
    if trigger == "pdf-example-upload":
        if not contents:
            return no_update, no_update
        file = contents
    else:
        name = "demo-encrypted.pdf" if trigger == "pdf-example-encrypted" else "demo.pdf"
        file = get_asset_url(f"documents/{name}")
        filename = name
    return file, {**config, "fileName": filename or "document.pdf"}


def register_callbacks(app):
    """The import above eagerly registers AIO; only these actions are app-specific."""
    app.callback(
        Output(PDFReaderAIO.ids.part("advanced", "pdf"), "file"),
        Output(PDFReaderAIO.ids.part("advanced", "config"), "data"),
        Input("pdf-example-upload", "contents"),
        Input("pdf-example-reset", "n_clicks"),
        Input("pdf-example-encrypted", "n_clicks"),
        State("pdf-example-upload", "filename"),
        State(PDFReaderAIO.ids.part("advanced", "config"), "data"),
        prevent_initial_call=True,
    )(change_example)

    @app.callback(
        [
            Output(PDFReaderAIO.ids.part("official-gallery", "pdf"), field)
            for field in ("document", "fonts", "emojiSource", "hyphenationCallback", "fileName")
        ]
        + [Output({"type": "pdf-generation-selection", "index": "gallery"}, "data")],
        Input("pdf-official-example", "value"),
    )
    def select_official_example(identifier):
        document, configuration = get_example(identifier)
        return [
            document,
            configuration["fonts"],
            configuration["emojiSource"],
            configuration["hyphenationCallback"],
            identifier + ".pdf",
            identifier,
        ]

    @app.callback(
        Output("pdf-official-status", "children"),
        Input(PDFReaderAIO.ids.part("official-gallery", "pdf"), "generating"),
        Input(PDFReaderAIO.ids.part("official-gallery", "pdf"), "errorData"),
        Input(PDFReaderAIO.ids.part("official-gallery", "pdf"), "size"),
    )
    def generation_status(generating, error, size):
        return error["message"] if error else "Generating PDF…" if generating else f"PDF: {size or 0:,} bytes"

    @app.callback(
        Output("pdf-download-output", "n_generate"), Input("pdf-generate-download", "n_clicks"), prevent_initial_call=True
    )
    def generate_download(clicks):
        return clicks

    @app.callback(Output("pdf-blob-output", "n_generate"), Input("pdf-generate-base64", "n_clicks"), prevent_initial_call=True)
    def generate_base64(clicks):
        return clicks

    @app.callback(Output("pdf-base64-status", "children"), Input("pdf-blob-output", "data"))
    def receive_base64(data):
        import base64

        return f"Python: {len(base64.b64decode(data)):,} PDF bytes" if data else ""
