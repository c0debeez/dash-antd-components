"""PDF rendering from the companion package, with Ant Design reader controls."""

import dash_pdf_components as dpc
from dash import dcc, get_asset_url, html

import dash_antd_components as dac

from ...spec import DemoSpec
from .gallery import MANIFEST, get_example
from .reader import pdf_reader
from .source import advanced_source, gallery_source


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
                    dac.RadioGroup(
                        id="pdf-example-reading-mode",
                        value="continuous",
                        options=[
                            {"label": "连续阅读", "value": "continuous"},
                            {"label": "单页阅读", "value": "single"},
                        ],
                        optionType="button",
                        buttonStyle="solid",
                    ),
                    dcc.Upload(
                        dac.Button("上传 PDF"),
                        id="pdf-example-upload",
                        accept="application/pdf,.pdf",
                        max_size=20 * 1024 * 1024,
                    ),
                    dac.Button("重置示例", id="pdf-example-reset"),
                    dac.Button("加密示例（密码：dash-pdf）", id="pdf-example-encrypted"),
                ],
                wrap=True,
            ),
            pdf_reader(
                file=get_asset_url("documents/demo.pdf"),
                reader="advanced",
                pdf_props={"pages": "all"},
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
            dcc.Store(
                id={"type": "pdf-generation-selection", "index": "gallery"},
                data="playground-svg",
            ),
            pdf_reader(
                document=document,
                reader="official-gallery",
                file_name="playground-svg.pdf",
                pdf_props=configuration,
            ),
            html.Div(id="pdf-official-status"),
        ],
        vertical=True,
        gap="middle",
    )


DEMOS = (
    DemoSpec(
        "pdf-basic",
        "pdf-examples",
        "基本使用",
        "直接使用 PDF 组件连续渲染全部页面。",
        render_only,
        source="dash",
        python_preamble="import dash_pdf_components as dpc\nfrom dash import get_asset_url",
    ),
    DemoSpec(
        "pdf-reader",
        "pdf-examples",
        "高级用法",
        "使用外部阅读模式控件切换连续或单页阅读，并通过拆分后的 PDF Reader 工具栏实现分页、缩放、旋转、密码输入和下载。",
        advanced,
        source="dash",
        python_source_by_locale={locale: advanced_source(locale) for locale in ("zh-cn", "en-us")},
    ),
    DemoSpec(
        "pdf-generation",
        "pdf-examples",
        "生成PDF",
        "保留全部 75 个官方文档示例，统一使用 PDF 生成和阅读。",
        generated_gallery,
        source="dash",
        python_preamble="import dash_pdf_components as dpc",
        python_source_by_locale={locale: gallery_source(locale) for locale in ("zh-cn", "en-us")},
    ),
)
