"""Bilingual introduction and usage examples for the PDF documentation page."""


def usage_markdown(locale):
    english = locale == "en-us"
    introduction = (
        """# PDF components

`dash-pdf-components` provides PDF rendering, document generation, and PDF.js-based display components for Dash.

## Install

Install `dash-pdf-components` with `pip install dash-pdf-components` or `uv add dash-pdf-components`.
Then import it as `import dash_pdf_components as dpc`. Python 3.10+ and Dash 3+ are required.

## PDF generation and display

### Underlying libraries

- [@react-pdf/renderer](https://react-pdf.org/) generates PDF files from `dpc.Document`, `dpc.Page`, `dpc.Text`, images,
  SVG and form nodes in the browser.
- [React-PDF](https://github.com/wojtekmaj/react-pdf) and [PDF.js](https://mozilla.github.io/pdf.js/) display existing
  or generated PDFs, including text and annotation layers. These display components are maintained internally; the
  public `dpc.Document` and `dpc.Page` describe documents to generate.
- `previewMode='native'` uses the browser's PDF viewer in an iframe. Its controls and behavior depend on the browser.

Generation and PDF.js display load independently when needed. A file-only viewer does not load the generation engine;
generation with `preview=False` does not load the PDF.js viewer. Workers, character maps, fonts and WASM resources ship
locally. Ant Design is optional; the composed PDF Reader example provides controls using `dash-antd-components`.

### Display an existing PDF

Put the PDF in the application's `assets/` directory, then use `get_asset_url`. An HTTP URL, data URL, `{'url': ...}` or
`{'data': [0, 1, ...]}` byte dictionary is also accepted. Python filesystem paths and Python Blob objects are not
browser file inputs. Omit `pages` to show `pageNumber`, or set `pages='all'` for continuous reading.
"""
        if english
        else """# PDF 组件

`dash-pdf-components` 为 Dash 提供 PDF 展示、文档生成和基于 PDF.js 的 PDF 阅读组件。

## 安装

使用 `pip install dash-pdf-components` 或 `uv add dash-pdf-components` 安装 `dash-pdf-components`。
安装后通过 `import dash_pdf_components as dpc` 导入。要求 Python 3.10+、Dash 3+。

## PDF 生成与展示

### 底层库

- [@react-pdf/renderer](https://react-pdf.org/)
  在浏览器中将 `dpc.Document`、`dpc.Page`、`dpc.Text`、图片、SVG 和表单节点生成 PDF 文件。
- [React-PDF](https://github.com/wojtekmaj/react-pdf) 与 [PDF.js](https://mozilla.github.io/pdf.js/)
  展示已有或生成的 PDF，并提供文本层和注释层。
展示组件在内部维护；
公开的 `dpc.Document` 和 `dpc.Page` 用于描述待生成文档。

- `previewMode='native'` 使用 iframe 嵌入浏览器原生 PDF 阅读器，控件和行为取决于浏览器。

生成引擎和 PDF.js 展示引擎按需独立加载。
仅展示已有文件时不加载生成引擎；
使用 `preview=False` 生成时不加载 PDF.js 展示引擎。
Worker、字符映射、标准字体和 WASM 资源随包提供，默认本地加载。
Ant Design 为可选依赖；
示例中的组合式 PDF Reader 使用 `dash-antd-components` 提供阅读工具栏。

### 展示已有 PDF

将文件放入应用的 `assets/` 目录，再使用 `get_asset_url` 获取地址。
也支持 HTTP 地址、Data URL、`{'url': ...}` 和 `{'data': [0, 1, ...]}` 字节字典。
Python 文件系统路径和 Python Blob 对象不能直接作为浏览器文件输入。
省略 `pages` 时展示 `pageNumber` 指定页面；
设置 `pages='all'` 可连续阅读。

"""
    )
    display = """```python
from dash import Dash, get_asset_url
import dash_pdf_components as dpc

app = Dash(__name__)
app.layout = dpc.PDF(
    file=get_asset_url("report.pdf"),
    pages="all",
    fit="width",
    style={"height": "70vh"},
)

if __name__ == "__main__":
    app.run(debug=True)
```"""
    generation = (
        """### Generate and display a document

Pass `Document(Page(...))` through `document`; `file` and `document` are mutually exclusive. Description nodes generate
PDF content rather than HTML. `PDF.children` adds overlays to displayed pages; it is not the document input. PDF content
is laid out with renderer styles (numeric lengths normally use points, with supported units such as mm); `PDF.style`
controls the browser container with CSS. Arbitrary browser CSS and CSS classes do not style document nodes.
"""
        if english
        else """### 生成并展示文档

通过 `document` 传入 `Document(Page(...))`，`file` 与 `document` 互斥。
文档描述节点生成 PDF 内容，不渲染 HTML。
`PDF.children` 为已展示页面添加覆盖内容，不是文档输入。
文档内容使用渲染器样式布局，数字长度通常以 pt 表示，也支持 mm 等单位；
`PDF.style` 使用浏览器 CSS 控制容器。
任意浏览器 CSS 和 CSS 类名不能用于文档节点。

"""
    )
    generate = """```python
from dash import Dash
import dash_pdf_components as dpc

app = Dash(__name__)
app.layout = dpc.PDF(
    document=dpc.Document(
        dpc.Page(
            [
                dpc.Text("Hello PDF", style={"fontSize": 20}),
                dpc.Text(renderTemplate="{pageNumber} / {totalPages}", fixed=True),
            ],
            size="A4",
            style={"padding": 36},
        ),
        title="Report",
    ),
    fileName="report.pdf",
    style={"height": "70vh"},
)

if __name__ == "__main__":
    app.run(debug=True)
```"""
    controls = (
        """### Download and generation controls

`preview=True` displays the PDF by default. Set `preview=False` to generate a `document` without loading the viewer.
The generated `url` is a browser-local Blob URL: bind it to an `html.A` with `download="report.pdf"` for a direct
browser download. For a Dash `dcc.Download` callback, enable `returnBase64=True` and return `data` as
`{'content': data, 'filename': 'report.pdf', 'type': 'application/pdf', 'base64': True}` after the user clicks a button.
That path transfers PDF bytes through Dash; use it only when the server needs the result or Dash download handling.
Existing files on the server can be downloaded with `dcc.send_file` without generating them in the browser.

Generation runs automatically when `document` or generation settings change. For manual generation set
`autoGenerate=False` and change `n_generate`; changing scale, rotation or preview settings reuses the existing generated
result. Manual mode remains idle until requested. `generating`, `errorData`, `n_render`, `url`, `size` and `data` are
outputs; `error` is custom error UI.
"""
        if english
        else """### 下载与生成控制

`preview=True` 默认展示 PDF。设置 `preview=False` 可生成 `document` 而不加载阅读器。
生成后的 `url` 是当前浏览器的 Blob URL，可绑定到带有 `download="report.pdf"` 的 `html.A` 实现直接下载。
如果使用 Dash 的 `dcc.Download`，需启用 `returnBase64=True`，在用户点击按钮后将 `data` 作为
`{'content': data, 'filename': 'report.pdf', 'type': 'application/pdf', 'base64': True}` 返回。
这种方式会通过 Dash 传输 PDF 字节，适用于服务端需要处理结果或需要 Dash 下载流程的场景。
已有服务端文件可以直接通过 `dcc.send_file` 下载，无需在浏览器重新生成。

默认在 `document` 或生成配置变化时自动生成。
手动模式设置 `autoGenerate=False`，再修改 `n_generate` 触发；
调整缩放、旋转或预览设置会复用已有生成结果。
手动模式在收到请求前保持空闲。
`generating`、`errorData`、`n_render`、`url`、`size`、`data` 为输出属性；
`error` 用于提供自定义错误界面。

"""
    )
    manual = """```python
from dash import Dash, Input, Output, html
import dash_pdf_components as dpc

app = Dash(__name__)
app.layout = html.Div([
    html.Button("Generate PDF", id="generate"),
    dpc.PDF(
        id="output",
        document=dpc.Document(dpc.Page(dpc.Text("Report"))),
        preview=False,
        autoGenerate=False,
        returnBase64=True,
    ),
    html.Div(id="result"),
])

@app.callback(Output("output", "n_generate"), Input("generate", "n_clicks"),
              prevent_initial_call=True)
def generate(clicks):
    return clicks

@app.callback(Output("result", "children"), Input("output", "data"))
def receive(data):
    return f"Base64 characters: {len(data)}" if data else ""

if __name__ == "__main__":
    app.run(debug=True)
```"""
    notes = (
        """### Fonts, images and advanced nodes

Register fonts with `PDF.fonts=[{'family': 'ReportFont', 'src': get_asset_url('fonts/report.ttf')}]`, then set document
text `style={'fontFamily': 'ReportFont'}`. For Chinese and other scripts the font must contain the required glyphs.
`fontDescriptors` describes existing fonts; `fontAction` controls registration/clearing. `emojiSource` and
`hyphenationCallback` configure emoji and word splitting. Browser-accessible URLs are needed for fonts and images; use
`get_asset_url` for local resources.

Use `View` for layout, `Image`/`ImageBackground` for images, `Link` plus `pdfId` for internal navigation, `Svg` with
shapes and `Defs` for vectors, and `Canvas.operations=[{'method': 'rect', 'args': [0, 0, 100, 20]}, {'method': 'fill',
'args': ['blue']}]` for drawing. Forms describe editable fields inside the PDF; editing them in a viewer does not emit
Dash input events. `dpc.Select`, `dpc.Text` and `dpc.List` are document nodes, distinct from DAC UI components.

Python functions cannot cross the browser boundary. Advanced `render`, `layout`, `paint`, `onRender`, image sources and
hyphenation use `{'function': 'report.callback', 'options': {...}}`. Register the function in an assets JavaScript file
under `window.dashPdfComponentsFunctions.report.callback`. Renderer arguments are followed by the JSON-safe
options and a context object; dynamic render/layout return serialized document nodes. `Text.renderTemplate` avoids
JavaScript for page numbers. `Canvas.operations` and `paint` are mutually exclusive.

The public `url` is a browser-local Blob URL for generated documents. Use it in the same browser; it is not a server
download endpoint or a Python-accessible file path. URLs owned by the component are released when superseded or
unmounted. Use `data` with `returnBase64=True` to transfer bytes to Python. PDF.js loading uses `options.httpHeaders`
and `options.withCredentials` when needed.

### Examples and MCP

The examples below include a basic viewer, Ant Design reader controls, all 75 preserved generation documents, and
browser-link/Dash downloads. In “Generate PDF”, select a document and view its code to see only that document's
standalone example. The docs MCP endpoint `/_mcp` offers `dpc_list_components`, `dpc_get_component`, `dpc_search_props`
and `dpc_get_examples`; its DPC catalog is separate from DAC.
"""
        if english
        else """### 字体、图片与高级节点

通过 `PDF.fonts=[{'family': 'ReportFont', 'src': get_asset_url('fonts/report.ttf')}]`
注册字体，再给文档文本设置 `style={'fontFamily': 'ReportFont'}`。
中文及其他文字需要字体包含相应字形。
`fontDescriptors` 描述已有字体，`fontAction` 控制字体注册或清理；
`emojiSource`、`hyphenationCallback` 配置表情和断词。
字体与图片地址必须可由浏览器访问，本地资源使用 `get_asset_url`。

`View` 用于布局，`Image`/`ImageBackground` 用于图片，`Link` 配合 `pdfId` 实现文档内导航，`Svg` 配合形状和 `Defs` 描述矢量图。
`Canvas.operations=[{'method': 'rect', 'args': [0, 0, 100, 20]}, {'method': 'fill', 'args': ['blue']}]` 可描述绘图操作。
表单节点生成 PDF 内可编辑字段，但在阅读器中编辑不会发送 Dash 输入事件。
`dpc.Select`、`dpc.Text`、`dpc.List` 是文档节点，与 DAC 的界面组件不同。

Python 函数不能直接传入浏览器。
高级 `render`、`layout`、`paint`、`onRender`、图片来源和断词使用 `{'function': 'report.callback', 'options': {...}}` 引用。
将 JavaScript 文件放入 assets，并在 `window.dashPdfComponentsFunctions.report.callback` 注册函数。
函数先接收渲染器原始参数，再接收 JSON 安全的 options 和上下文对象；
动态 render/layout 返回序列化文档节点。
页码可使用 `Text.renderTemplate`，无需 JavaScript。
`Canvas.operations` 与 `paint` 互斥。

生成文档的 `url` 是当前浏览器内的 Blob URL，可在同一浏览器中使用，不是服务端下载接口或 Python 可读取的文件路径。
组件拥有的 URL 在结果替换或卸载后释放。
需要传回 Python 时，启用 `returnBase64=True` 并读取 `data`。
PDF.js 加载可通过 `options.httpHeaders`、`options.withCredentials` 配置请求。

### 示例与 MCP

下方包含基本展示、Ant Design 阅读工具栏、全部 75 个保留的生成文档和浏览器链接/Dash 下载示例。
在“生成PDF”中选择文档后，“查看示例代码”只展示该文档的独立示例。
docs 的 `/_mcp` 接口提供 `dpc_list_components`、`dpc_get_component`、`dpc_search_props`、`dpc_get_examples`；
dpc 目录与 DAC 分开维护。

"""
    )
    return "\n\n".join([introduction, display, generation, generate, controls, manual, notes])
