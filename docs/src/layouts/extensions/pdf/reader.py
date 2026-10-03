"""Composable PDF reader layout built from regular Dash components."""

import dash_pdf_components as dpc
from dash import dcc, html

import dash_antd_components as dac


def reader_id(reader, part):
    return f"pdf-{reader}-{part}"


def pdf_reader(
    file=None,
    *,
    document=None,
    reader="reader",
    file_name="document.pdf",
    pdf_props=None,
    style=None,
):
    """Compose a PDF document, toolbar, loading state, and password prompt."""
    if file is not None and document is not None:
        raise ValueError("file and document are mutually exclusive")

    options = dict(pdf_props or {})
    options.update(
        id=reader_id(reader, "document"),
        file=file,
        document=document,
        fileName=file_name,
    )
    options.setdefault("pages", None)
    options.setdefault("fit", "width")
    options.setdefault("renderForms", True)
    options.setdefault("style", {"height": "70vh", "minHeight": 360})
    options["style"] = {
        "backgroundColor": "var(--ant-color-bg-container)",
        **(options.get("style") or {}),
    }
    options.setdefault("error", dac.Alert(title="PDF 加载失败", type="error", showIcon=True))

    def button(name, icon, label):
        return dac.Tooltip(
            dac.Button(
                id=reader_id(reader, name),
                icon=dac.Icon(icon=icon, ariaLabel=label),
                shape="circle",
                n_clicks=(int(options.get("rotate", 0) or 0) // 90 if name == "rotate" else 0),
            ),
            title=label,
        )

    return html.Div(
        dac.Fragment(
            dac.Flex(
                [
                    dcc.Store(
                        id=reader_id(reader, "config"),
                        data={"fileName": file_name},
                    ),
                    dcc.Download(id=reader_id(reader, "download")),
                    dac.Fragment(id=reader_id(reader, "message")),
                    dac.Space(
                        [
                            button("previous", "left-outlined", "上一页"),
                            dac.InputNumber(
                                id=reader_id(reader, "page"),
                                value=options.get("pageNumber", 1),
                                min=1,
                                precision=0,
                                style={"width": 88},
                            ),
                            dac.Text(id=reader_id(reader, "count"), type="secondary"),
                            button("next", "right-outlined", "下一页"),
                            button("zoom-out", "zoom-out-outlined", "缩小"),
                            dac.Select(
                                id=reader_id(reader, "scale"),
                                value=(str(options["scale"]) if options.get("scale") is not None else "fit"),
                                options=[
                                    {
                                        "label": f"{int(value * 100)}%",
                                        "value": str(value),
                                    }
                                    for value in (
                                        0.25,
                                        0.5,
                                        0.75,
                                        1,
                                        1.25,
                                        1.5,
                                        2,
                                        3,
                                        4,
                                    )
                                ]
                                + [{"label": "适合宽度", "value": "fit"}],
                                style={"width": 120},
                            ),
                            button("zoom-in", "zoom-in-outlined", "放大"),
                            button("fit", "column-width-outlined", "适合宽度"),
                            button("rotate", "rotate-right-outlined", "旋转"),
                            button("save", "download-outlined", "下载"),
                            dac.Button(
                                "输入密码",
                                id=reader_id(reader, "password-reopen"),
                                style={"display": "none"},
                            ),
                        ],
                        wrap=True,
                    ),
                    dac.Modal(
                        dac.Input(
                            id=reader_id(reader, "password"),
                            type="password",
                            placeholder="PDF 密码",
                        ),
                        id=reader_id(reader, "password-prompt"),
                        title="此 PDF 需要密码",
                        open=False,
                        centered=True,
                        closable=False,
                        keyboard=False,
                        mask={"closable": True},
                        footer=dac.Button(
                            "解锁",
                            id=reader_id(reader, "unlock"),
                            type="primary",
                        ),
                    ),
                    html.Div(
                        dac.Spin(
                            dpc.PDF(**options),
                            id=reader_id(reader, "loading"),
                            spinning=bool(file or document),
                        ),
                        style={"minWidth": 0},
                    ),
                ],
                vertical=True,
                gap="middle",
                style={"width": "100%", "minWidth": 0},
            ),
            id=reader_id(reader, "context"),
        ),
        style={"width": "100%", "minWidth": 0, **(style or {})},
    )


DOWNLOAD_CLIENTSIDE = """async function(clicks, file, config, messageId, generatedUrl, fileName) {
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
}"""
