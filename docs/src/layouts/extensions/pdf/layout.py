"""PDF rendering from the companion package, with Ant Design reader controls."""

import dash_pdf_components as dpc
from dash import dcc, get_asset_url, html

import dash_antd_components as dac

from ...spec import DemoSpec
from .aio import PDFReaderAIO
from .gallery import MANIFEST, get_example
from .source import advanced_source, gallery_source, outputs_source


def render_only():
    return dpc.PDF(
        file=get_asset_url("documents/demo.pdf"),
        pages="all",
        fit="width",
        style={"height": "70vh", "backgroundColor": "var(--ant-color-bg-container)"},
    )


def advanced():
    return dac.Flex(
        [
            dac.Space(
                [
                    dcc.Upload(
                        dac.Button("上传 PDF"), id="pdf-example-upload", accept="application/pdf,.pdf", max_size=20 * 1024 * 1024
                    ),
                    dac.Button("重置示例", id="pdf-example-reset"),
                    dac.Button("加密示例（密码：dash-pdf）", id="pdf-example-encrypted"),
                ],
                wrap=True,
            ),
            PDFReaderAIO(
                file=get_asset_url("documents/demo.pdf"),
                readingMode="single",
                aio_id="advanced",
            ),
        ],
        vertical=True,
        gap="middle",
        style={"width": "100%", "minWidth": 0},
    )


def generated_gallery():
    document, configuration = get_example("playground-svg")
    return dac.Flex(
        [
            dac.Text("75 个官方示例：选择文档后由 PDF 组件生成并展示。"),
            dac.Select(
                id="pdf-official-example",
                value="playground-svg",
                options=[{"label": f"{item['group']} · {item['name']}", "value": item["id"]} for item in MANIFEST],
                showSearch=True,
                style={"width": "100%"},
            ),
            dcc.Store(id={"type": "pdf-generation-selection", "index": "gallery"}, data="playground-svg"),
            PDFReaderAIO(
                document=document,
                aio_id="official-gallery",
                fileName="playground-svg.pdf",
                pdfProps=configuration,
            ),
            html.Div(id="pdf-official-status"),
        ],
        vertical=True,
        gap="middle",
    )


def generation_outputs():
    document = dpc.Document(dpc.Page(dpc.Text("Generated with Dash PDF"), size="A4"))
    return dac.Space(
        [
            dac.Button("生成下载文件", id="pdf-generate-download"),
            dpc.PDF(
                id="pdf-download-output",
                document=document,
                mode="download",
                autoGenerate=False,
                fileName="report.pdf",
                downloadLabel="下载报告",
            ),
            dac.Button("生成 Base64", id="pdf-generate-base64"),
            dpc.PDF(id="pdf-blob-output", document=document, mode="blob", autoGenerate=False, returnBase64=True),
            html.Div(id="pdf-base64-status"),
        ],
        wrap=True,
    )


DEMOS = (
    DemoSpec(
        "pdf-basic",
        "pdf",
        "基本使用",
        "直接使用 PDF 组件连续渲染全部页面。",
        render_only,
        source="dash",
        python_preamble="import dash_pdf_components as dpc\nfrom dash import get_asset_url",
    ),
    DemoSpec(
        "pdf-reader",
        "pdf",
        "高级用法",
        "使用 PDF 展示已有文档，通过 PDFReaderAIO 工具栏实现分页、连续阅读、缩放、旋转、密码输入和下载。",
        advanced,
        source="dash",
        python_source_by_locale={locale: advanced_source(locale) for locale in ("zh-cn", "en-us")},
    ),
    DemoSpec(
        "pdf-generation",
        "pdf",
        "生成PDF",
        "保留全部 75 个官方文档示例，统一使用 PDF 生成和阅读。",
        generated_gallery,
        source="dash",
        python_preamble="import dash_pdf_components as dpc",
        python_source_by_locale={locale: gallery_source(locale) for locale in ("zh-cn", "en-us")},
    ),
    DemoSpec(
        "pdf-output-modes",
        "pdf",
        "下载与数据输出",
        "通过 PDF 的 download 和 blob 模式生成下载文件或导出 Base64。",
        generation_outputs,
        source="dash",
        python_preamble="import dash_pdf_components as dpc\nfrom dash import html",
        python_source_by_locale={locale: outputs_source(locale) for locale in ("zh-cn", "en-us")},
    ),
)
