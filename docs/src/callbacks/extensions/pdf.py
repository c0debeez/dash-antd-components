"""Callbacks for the PDF examples and their composed reader controls."""

from uuid import uuid4

from dash import Input, Output, State, ctx, get_asset_url, no_update
from dash.exceptions import PreventUpdate

import dash_antd_components as dac

from ...layouts.extensions.pdf.gallery import get_example
from ...layouts.extensions.pdf.reader import DOWNLOAD_CLIENTSIDE, reader_id


def triggered_reader_part(reader):
    triggered_id = ctx.triggered_id
    prefix = f"pdf-{reader}-"
    return triggered_id.removeprefix(prefix) if isinstance(triggered_id, str) else None


def navigate(reader, requested, current, count, pages):
    part = triggered_reader_part(reader)
    triggered_property = ctx.triggered[0]["prop_id"] if ctx.triggered else ""
    page = current or 1

    # Continuous scrolling already updates pageNumber. Writing that value back to
    # the PDF makes the renderer navigate again and resets the page scroll offset.
    if pages == "all" and triggered_property.endswith(".pageNumber"):
        page = max(1, min(int(page), count or int(page)))
        return no_update, page

    if part == "previous":
        page -= 1
    elif part == "next":
        page += 1
    elif part == "page":
        page = requested or page
    elif part == "document":
        page = 1
    page = max(1, min(int(page), count or int(page)))
    return page, page


def zoom(reader, scale):
    part = triggered_reader_part(reader)
    if part == "fit":
        return "fit"
    value = 1 if scale == "fit" else float(scale or 1)
    presets = (0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4)
    return str(
        next((item for item in presets if item > value + 0.001), 4)
        if part == "zoom-in"
        else next((item for item in reversed(presets) if item < value - 0.001), 0.25)
    )


def render_settings(scale, clicks):
    return 1 if scale == "fit" else float(scale or 1), ((clicks or 0) * 90) % 360


def reader_status(count, page, error, challenge, file, generating=False, url=None):
    return (
        f"/ {count or '-'}",
        count,
        not count or (page or 1) <= 1,
        not count or (page or 1) >= count,
        (bool(generating) or bool(file or url) and not count) and not error and not challenge,
        not count,
    )


def unlock(reader, password):
    return (password or "", "", {"reason": "need-password"}) if triggered_reader_part(reader) == "unlock" else ("", "", None)


def password_prompt(challenge, locale, show_reopen=True):
    if not challenge:
        return False, {"display": "none"}, None, no_update

    reopen_style = {} if show_reopen else {"display": "none"}
    if challenge.get("reason") != "incorrect-password":
        return True, reopen_style, None, no_update

    message = "Incorrect password. Try again." if str(locale).lower().startswith("en") else "密码错误，请重试。"
    # Clear the submitted value so retrying the same password changes the PDF prop.
    return (
        True,
        reopen_style,
        dac.Message(message, type="error", key=str(uuid4())),
        None,
    )


def inherit_reader_theme(token, locale, theme, style):
    token = token or {}
    appearance = {
        "fontFamily": token.get("fontFamily"),
        "color": token.get("colorText"),
        "backgroundColor": token.get("colorBgContainer", "var(--ant-color-bg-container)"),
        "colorScheme": theme or "light",
        "--pdf-accent": token.get("colorPrimary", "#1677ff"),
    }
    return locale or "zh-CN", {**(style or {}), **appearance}


def register_reader_callbacks(app, reader):
    """Register toolbar callbacks for one explicitly named reader layout."""

    @app.callback(
        Output(reader_id(reader, "document"), "pageNumber"),
        Output(reader_id(reader, "page"), "value"),
        Input(reader_id(reader, "previous"), "n_clicks"),
        Input(reader_id(reader, "next"), "n_clicks"),
        Input(reader_id(reader, "page"), "value"),
        Input(reader_id(reader, "document"), "pageNumber"),
        Input(reader_id(reader, "document"), "file"),
        State(reader_id(reader, "document"), "numPages"),
        State(reader_id(reader, "document"), "pages"),
        Input(reader_id(reader, "document"), "url"),
        prevent_initial_call=True,
    )
    def update_page(_previous, _next, requested, current, _file, count, pages, _url):
        return navigate(reader, requested, current, count, pages)

    @app.callback(
        Output(reader_id(reader, "scale"), "value"),
        Input(reader_id(reader, "zoom-out"), "n_clicks"),
        Input(reader_id(reader, "zoom-in"), "n_clicks"),
        Input(reader_id(reader, "fit"), "n_clicks"),
        State(reader_id(reader, "scale"), "value"),
        prevent_initial_call=True,
    )
    def update_zoom(_out, _in, _fit, scale):
        return zoom(reader, scale)

    app.callback(
        Output(reader_id(reader, "document"), "scale"),
        Output(reader_id(reader, "document"), "rotate"),
        Input(reader_id(reader, "scale"), "value"),
        Input(reader_id(reader, "rotate"), "n_clicks"),
    )(render_settings)

    app.callback(
        Output(reader_id(reader, "count"), "children"),
        Output(reader_id(reader, "page"), "max"),
        Output(reader_id(reader, "previous"), "disabled"),
        Output(reader_id(reader, "next"), "disabled"),
        Output(reader_id(reader, "loading"), "spinning"),
        Output(reader_id(reader, "save"), "disabled"),
        Input(reader_id(reader, "document"), "numPages"),
        Input(reader_id(reader, "document"), "pageNumber"),
        Input(reader_id(reader, "document"), "errorData"),
        Input(reader_id(reader, "document"), "passwordData"),
        Input(reader_id(reader, "document"), "file"),
        Input(reader_id(reader, "document"), "generating"),
        Input(reader_id(reader, "document"), "url"),
    )(reader_status)

    @app.callback(
        Output(reader_id(reader, "document"), "password"),
        Output(reader_id(reader, "password"), "value"),
        Output(reader_id(reader, "document"), "passwordData"),
        Input(reader_id(reader, "unlock"), "n_clicks"),
        Input(reader_id(reader, "document"), "file"),
        State(reader_id(reader, "password"), "value"),
        prevent_initial_call=True,
    )
    def update_password(_clicks, _file, password):
        return unlock(reader, password)

    @app.callback(
        Output(reader_id(reader, "password-prompt"), "open"),
        Output(reader_id(reader, "password-reopen"), "style"),
        Output(reader_id(reader, "message"), "children"),
        Output(reader_id(reader, "document"), "password", allow_duplicate=True),
        Input(reader_id(reader, "document"), "passwordData"),
        State(reader_id(reader, "context"), "locale"),
        prevent_initial_call=True,
    )
    def update_password_prompt(challenge, locale):
        return password_prompt(challenge, locale, show_reopen=reader != "advanced")

    @app.callback(
        Output(reader_id(reader, "password-prompt"), "open", allow_duplicate=True),
        Input(reader_id(reader, "password-reopen"), "n_clicks"),
        prevent_initial_call=True,
    )
    def reopen_password_prompt(_clicks):
        return True

    app.callback(
        Output(reader_id(reader, "document"), "lang"),
        Output(reader_id(reader, "document"), "style"),
        Input(reader_id(reader, "context"), "token"),
        Input(reader_id(reader, "context"), "locale"),
        Input(reader_id(reader, "context"), "theme"),
        State(reader_id(reader, "document"), "style"),
    )(inherit_reader_theme)

    app.clientside_callback(
        DOWNLOAD_CLIENTSIDE,
        Output(reader_id(reader, "download"), "data"),
        Input(reader_id(reader, "save"), "n_clicks"),
        State(reader_id(reader, "document"), "file"),
        State(reader_id(reader, "config"), "data"),
        State(reader_id(reader, "message"), "id"),
        State(reader_id(reader, "document"), "url"),
        State(reader_id(reader, "document"), "fileName"),
        prevent_initial_call=True,
    )


def change_example(contents, _reset, _encrypted, _cancel, filename, config):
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


def change_reading_mode(mode):
    return "all" if mode == "continuous" else None


def register_callbacks(app):
    register_reader_callbacks(app, "advanced")
    register_reader_callbacks(app, "official-gallery")

    app.callback(
        Output(reader_id("advanced", "document"), "pages"),
        Input("pdf-example-reading-mode", "value"),
    )(change_reading_mode)

    app.callback(
        Output(reader_id("advanced", "document"), "file"),
        Output(reader_id("advanced", "config"), "data"),
        Input("pdf-example-upload", "contents"),
        Input("pdf-example-reset", "n_clicks"),
        Input("pdf-example-encrypted", "n_clicks"),
        Input(reader_id("advanced", "password-prompt"), "n_cancel"),
        State("pdf-example-upload", "filename"),
        State(reader_id("advanced", "config"), "data"),
        prevent_initial_call=True,
    )(change_example)

    @app.callback(
        [
            Output(reader_id("official-gallery", "document"), field)
            for field in (
                "document",
                "fonts",
                "emojiSource",
                "hyphenationCallback",
                "fileName",
            )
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
        Input(reader_id("official-gallery", "document"), "generating"),
        Input(reader_id("official-gallery", "document"), "errorData"),
        Input(reader_id("official-gallery", "document"), "size"),
    )
    def generation_status(generating, error, size):
        return error["message"] if error else "Generating PDF…" if generating else f"PDF: {size or 0:,} bytes"

    @app.callback(
        Output("pdf-download-output", "n_generate"),
        Input("pdf-generate-download", "n_clicks"),
        prevent_initial_call=True,
    )
    def generate_download(clicks):
        return clicks

    app.clientside_callback(
        "function(url) { return url || null; }",
        Output("pdf-direct-download", "href"),
        Input("pdf-download-output", "url"),
    )

    app.clientside_callback(
        "function(data) { return !data; }",
        Output("pdf-dcc-download-button", "disabled"),
        Input("pdf-blob-output", "data"),
    )

    @app.callback(
        Output("pdf-dcc-download", "data"),
        Input("pdf-dcc-download-button", "n_clicks"),
        State("pdf-blob-output", "data"),
        prevent_initial_call=True,
    )
    def download_base64(_clicks, data):
        if not data:
            raise PreventUpdate
        return {
            "content": data,
            "filename": "report.pdf",
            "type": "application/pdf",
            "base64": True,
        }

    @app.callback(
        Output("pdf-base64-status", "children"),
        Input("pdf-blob-output", "size"),
    )
    def receive_base64(size):
        return f"PDF: {size or 0:,} bytes"
