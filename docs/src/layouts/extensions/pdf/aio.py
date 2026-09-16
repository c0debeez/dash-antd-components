"""Reusable PDF toolbar example following the Dash All-in-One convention."""

from uuid import uuid4

import dash_pdf_components as dpc
from dash import MATCH, Input, Output, State, callback, clientside_callback, ctx, dcc, html

import dash_antd_components as dac


class PDFReaderAIO(html.Div):
    """Existing PDF with controls; readingMode is single or continuous.

    aio_id isolates instances. pdfProps customizes rendering, style customizes the container.
    """

    class ids:
        @staticmethod
        def part(aio_id, name):
            return {"component": "PDFReaderAIO", "subcomponent": name, "aio_id": aio_id}

    @staticmethod
    def _triggered_part():
        triggered_id = ctx.triggered_id
        return triggered_id.get("subcomponent") if isinstance(triggered_id, dict) else None

    def __init__(
        self,
        file=None,
        *,
        document=None,
        readingMode="single",
        fileName="document.pdf",
        pdfProps=None,
        style=None,
        aio_id=None,
    ):
        if file is not None and document is not None:
            raise ValueError("file and document are mutually exclusive")
        if readingMode not in {"single", "continuous"}:
            raise ValueError("readingMode must be single or continuous")
        aio_id = aio_id or str(uuid4())

        def part(name):
            return self.ids.part(aio_id, name)

        options = dict(pdfProps or {})
        options.update(
            id=part("pdf"), file=file, document=document, fileName=fileName, pages="all" if readingMode == "continuous" else None
        )
        options.setdefault("fit", "width")
        options.setdefault("renderForms", True)
        options.setdefault("style", {"height": "70vh", "minHeight": 360})
        options["style"] = {"backgroundColor": "var(--ant-color-bg-container)", **(options.get("style") or {})}
        options.setdefault("error", dac.Alert(title="PDF 加载失败", type="error", showIcon=True))

        def button(name, icon, label):
            return dac.Tooltip(
                dac.Button(
                    id=part(name),
                    icon=dac.Icon(icon=icon, ariaLabel=label),
                    shape="circle",
                    n_clicks=int(options.get("rotate", 0) or 0) // 90 if name == "rotate" else 0,
                ),
                title=label,
            )

        super().__init__(
            dac.Fragment(
                dac.Flex(
                    [
                        dcc.Store(
                            id=part("config"),
                            data={
                                "fileName": fileName,
                            },
                        ),
                        dcc.Download(id=part("download")),
                        html.Div(id=part("message")),
                        dac.Space(
                            [
                                dac.RadioGroup(
                                    id=part("mode"),
                                    value=readingMode,
                                    options=[
                                        {"label": "单页阅读", "value": "single"},
                                        {"label": "连续阅读", "value": "continuous"},
                                    ],
                                ),
                            ],
                            wrap=True,
                        ),
                        dac.Space(
                            [
                                button("previous", "left-outlined", "上一页"),
                                dac.InputNumber(
                                    id=part("page"), value=options.get("pageNumber", 1), min=1, precision=0, style={"width": 88}
                                ),
                                dac.Text(id=part("count"), type="secondary"),
                                button("next", "right-outlined", "下一页"),
                                button("zoom-out", "zoom-out-outlined", "缩小"),
                                dac.Select(
                                    id=part("scale"),
                                    value=str(options["scale"]) if options.get("scale") is not None else "fit",
                                    options=[
                                        {"label": f"{int(v * 100)}%", "value": str(v)}
                                        for v in (0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4)
                                    ]
                                    + [{"label": "适合宽度", "value": "fit"}],
                                    style={"width": 120},
                                ),
                                button("zoom-in", "zoom-in-outlined", "放大"),
                                button("fit", "column-width-outlined", "适合宽度"),
                                button("rotate", "rotate-right-outlined", "旋转"),
                                button("save", "download-outlined", "下载"),
                            ],
                            wrap=True,
                        ),
                        dac.Space(
                            [
                                dac.Text("此 PDF 需要密码。"),
                                dac.Input(id=part("password"), type="password", placeholder="PDF 密码"),
                                dac.Button("解锁", id=part("unlock"), type="primary"),
                            ],
                            id=part("password-prompt"),
                            style={"display": "none"},
                            wrap=True,
                        ),
                        dac.Flex(
                            [
                                html.Div(
                                    dac.Spin(dpc.PDF(**options), id=part("loading"), spinning=bool(file or document)),
                                    style={"flex": 1, "minWidth": 0},
                                ),
                            ],
                            gap="middle",
                        ),
                    ],
                    vertical=True,
                    gap="middle",
                    style={"width": "100%", "minWidth": 0},
                ),
                id=part("context"),
            ),
            style={"width": "100%", "minWidth": 0, **(style or {})},
        )

    @staticmethod
    @callback(
        Output(ids.part(MATCH, "pdf"), "pageNumber"),
        Output(ids.part(MATCH, "page"), "value"),
        Input(ids.part(MATCH, "previous"), "n_clicks"),
        Input(ids.part(MATCH, "next"), "n_clicks"),
        Input(ids.part(MATCH, "page"), "value"),
        Input(ids.part(MATCH, "pdf"), "pageNumber"),
        Input(ids.part(MATCH, "pdf"), "file"),
        State(ids.part(MATCH, "pdf"), "numPages"),
        Input(ids.part(MATCH, "pdf"), "url"),
        prevent_initial_call=True,
    )
    def navigate(_previous, _next, requested, current, _file, count, url=None):
        name = PDFReaderAIO._triggered_part()
        page = current or 1
        if name == "previous":
            page -= 1
        elif name == "next":
            page += 1
        elif name == "page":
            page = requested or page
        elif ctx.triggered[0]["prop_id"].endswith((".file", ".url")):
            page = 1
        page = max(1, min(int(page), count or int(page)))
        return page, page

    @staticmethod
    @callback(Output(ids.part(MATCH, "pdf"), "pages"), Input(ids.part(MATCH, "mode"), "value"))
    def change_mode(mode):
        return "all" if mode == "continuous" else None

    @staticmethod
    @callback(
        Output(ids.part(MATCH, "scale"), "value"),
        Input(ids.part(MATCH, "zoom-out"), "n_clicks"),
        Input(ids.part(MATCH, "zoom-in"), "n_clicks"),
        Input(ids.part(MATCH, "fit"), "n_clicks"),
        State(ids.part(MATCH, "scale"), "value"),
        prevent_initial_call=True,
    )
    def zoom(_out, _in, _fit, scale):
        name = PDFReaderAIO._triggered_part()
        if name == "fit":
            return "fit"
        value = 1 if scale == "fit" else float(scale or 1)
        presets = (0.25, 0.5, 0.75, 1, 1.25, 1.5, 2, 3, 4)
        return str(
            next((v for v in presets if v > value + 0.001), 4)
            if name == "zoom-in"
            else next((v for v in reversed(presets) if v < value - 0.001), 0.25)
        )

    @staticmethod
    @callback(
        Output(ids.part(MATCH, "pdf"), "scale"),
        Output(ids.part(MATCH, "pdf"), "rotate"),
        Input(ids.part(MATCH, "scale"), "value"),
        Input(ids.part(MATCH, "rotate"), "n_clicks"),
    )
    def render_settings(scale, clicks):
        return 1 if scale == "fit" else float(scale or 1), ((clicks or 0) * 90) % 360

    @staticmethod
    @callback(
        Output(ids.part(MATCH, "count"), "children"),
        Output(ids.part(MATCH, "page"), "max"),
        Output(ids.part(MATCH, "previous"), "disabled"),
        Output(ids.part(MATCH, "next"), "disabled"),
        Output(ids.part(MATCH, "loading"), "spinning"),
        Output(ids.part(MATCH, "save"), "disabled"),
        Input(ids.part(MATCH, "pdf"), "numPages"),
        Input(ids.part(MATCH, "pdf"), "pageNumber"),
        Input(ids.part(MATCH, "pdf"), "errorData"),
        Input(ids.part(MATCH, "pdf"), "passwordData"),
        Input(ids.part(MATCH, "pdf"), "file"),
        Input(ids.part(MATCH, "pdf"), "generating"),
        Input(ids.part(MATCH, "pdf"), "url"),
    )
    def status(count, page, error, challenge, file, generating=False, url=None):
        return (
            f"/ {count or '-'}",
            count,
            not count or (page or 1) <= 1,
            not count or (page or 1) >= count,
            (bool(generating) or bool(file or url) and not count) and not error and not challenge,
            not count,
        )

    @staticmethod
    @callback(
        Output(ids.part(MATCH, "pdf"), "password"),
        Output(ids.part(MATCH, "password"), "value"),
        Input(ids.part(MATCH, "unlock"), "n_clicks"),
        Input(ids.part(MATCH, "pdf"), "file"),
        State(ids.part(MATCH, "password"), "value"),
        prevent_initial_call=True,
    )
    def unlock(_clicks, _file, password):
        return (password or "", "") if PDFReaderAIO._triggered_part() == "unlock" else ("", "")

    @staticmethod
    @callback(
        Output(ids.part(MATCH, "password-prompt"), "style"),
        Output(ids.part(MATCH, "message"), "children"),
        Input(ids.part(MATCH, "pdf"), "passwordData"),
        State(ids.part(MATCH, "context"), "locale"),
    )
    def password_prompt(challenge, locale):
        message = "Incorrect password. Try again." if str(locale).lower().startswith("en") else "密码错误，请重试。"
        return (
            (
                {},
                dac.Message(message, type="error", key=str(uuid4())) if challenge.get("reason") == "incorrect-password" else None,
            )
            if challenge
            else ({"display": "none"}, None)
        )

    @staticmethod
    @callback(
        Output(ids.part(MATCH, "pdf"), "lang"),
        Output(ids.part(MATCH, "pdf"), "style"),
        Input(ids.part(MATCH, "context"), "token"),
        Input(ids.part(MATCH, "context"), "locale"),
        Input(ids.part(MATCH, "context"), "theme"),
        State(ids.part(MATCH, "pdf"), "style"),
    )
    def inherit(token, locale, theme, style):
        token = token or {}
        appearance = {
            "fontFamily": token.get("fontFamily"),
            "color": token.get("colorText"),
            "backgroundColor": token.get("colorBgContainer", "var(--ant-color-bg-container)"),
            "colorScheme": theme or "light",
            "--pdf-accent": token.get("colorPrimary", "#1677ff"),
        }
        return locale or "zh-CN", {**(style or {}), **appearance}


clientside_callback(
    """async function(clicks, file, config, messageId, generatedUrl, fileName) {
        if (!clicks || (!file && !generatedUrl)) return dash_clientside.no_update;
        if (generatedUrl) {
            const anchor = document.createElement('a');
            anchor.href = generatedUrl;
            anchor.download = fileName || config.fileName || 'document.pdf';
            anchor.click();
            return dash_clientside.no_update;
        }
        try {
            const url = typeof file === 'string' ? file : file.url;
            let bytes;
            if (url) {
                const response = await fetch(url);
                if (!response.ok) throw new Error('HTTP ' + response.status);
                bytes = new Uint8Array(await response.arrayBuffer());
            } else {
                bytes = new Uint8Array(file.data);
            }
            let binary = '';
            for (let offset = 0; offset < bytes.length; offset += 32768) {
                binary += String.fromCharCode(...bytes.subarray(offset, offset + 32768));
            }
            const name = url && !url.startsWith('data:')
                ? decodeURIComponent(new URL(url, location.href).pathname.split('/').pop()) : config.fileName;
            return {content: btoa(binary), filename: name || 'document.pdf', base64: true, type: 'application/pdf'};
        } catch (error) {
            dash_clientside.set_props(messageId, {children: {
                namespace: 'dash_antd_components', type: 'Message',
                props: {content: error.message, type: 'error', key: String(Date.now())}
            }});
            return dash_clientside.no_update;
        }
    }""",
    Output(PDFReaderAIO.ids.part(MATCH, "download"), "data"),
    Input(PDFReaderAIO.ids.part(MATCH, "save"), "n_clicks"),
    State(PDFReaderAIO.ids.part(MATCH, "pdf"), "file"),
    State(PDFReaderAIO.ids.part(MATCH, "config"), "data"),
    State(PDFReaderAIO.ids.part(MATCH, "message"), "id"),
    State(PDFReaderAIO.ids.part(MATCH, "pdf"), "url"),
    State(PDFReaderAIO.ids.part(MATCH, "pdf"), "fileName"),
    prevent_initial_call=True,
)
