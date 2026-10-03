"""Complete bilingual parameter tables for the companion PDF package."""

import inspect
import json
import re
from functools import lru_cache
from importlib.resources import files

import dash_pdf_components as dpc

from ....utils.docgen import annotation_text, metadata_python_type
from .primitives import COMPONENTS, PROPERTIES

# Description, English description, and effective default (not the generated Python None).
PARAMETERS = {
    "id": (
        "Dash 回调使用的组件标识",
        "Component ID used by Dash callbacks",
        "未设置",
        "Not set",
    ),
    "key": (
        "组件重建使用的稳定标识",
        "Stable key controlling component identity",
        "未设置",
        "Not set",
    ),
    "style": (
        "外层容器 CSS 样式；不是 PDF 内容样式",
        "Root container CSS, not PDF content styling",
        "未设置",
        "Not set",
    ),
    "className": ("外层容器 CSS 类名", "Root container CSS class", "未设置", "Not set"),
    "tabIndex": ("键盘焦点顺序", "Keyboard focus order", "未设置", "Not set"),
    "role": ("容器的无障碍角色", "Container accessibility role", "未设置", "Not set"),
    "dir": ("界面文字方向", "Interface text direction", "继承", "Inherited"),
    "lang": (
        "界面语言标识，不翻译 PDF 内容",
        "Interface language tag; does not translate the PDF",
        "继承",
        "Inherited",
    ),
    "hidden": ("是否隐藏容器", "Whether to hide the container", "false", "false"),
    "loading_state": (
        "Dash 加载状态；旧版兼容参数，由 Dash 管理",
        "Dash loading state; legacy compatibility managed by Dash",
        "Dash 管理",
        "Managed by Dash",
    ),
    "data-*": (
        "自定义 HTML 数据属性",
        "Custom HTML data attributes",
        "未设置",
        "Not set",
    ),
    "aria-*": ("无障碍 HTML 属性", "Accessible HTML attributes", "未设置", "Not set"),
    "children": (
        "每个已展示页面上的附加内容；连续阅读时在每页重复",
        "Additional content repeated on each displayed page in continuous reading",
        "未设置",
        "Not set",
    ),
    "file": (
        "URL、上传数据 URI 或包含 url/data 的对象；None 清空文档",
        "URL, upload data URI, or url/data object; None clears the document",
        "None",
        "None",
    ),
    "pageNumber": (
        "从 1 开始的当前页；导航和连续阅读滚动时更新；all 已弃用，改用 pages='all'",
        "One-based current page, updated by navigation and continuous scrolling; all is deprecated, use pages='all'",
        "1",
        "1",
    ),
    "pages": (
        "省略显示当前页；all 显示全部；列表显示指定页，保留顺序并过滤重复和无效页码",
        "Omit for current page, all for every page, or an ordered list; duplicates and invalid pages are filtered",
        "-",
        "-",
    ),
    "fit": (
        "width 适配宽度；page 适配宽高，需要固定容器高度；覆盖 width/height",
        "width fits width; page fits both dimensions and needs a fixed container height; overrides width/height",
        "未启用",
        "Disabled",
    ),
    "width": (
        "页面基础宽度，单位为 CSS 像素",
        "Base page width in CSS pixels",
        "原始尺寸",
        "Intrinsic size",
    ),
    "height": (
        "页面基础高度，指定 width 时忽略",
        "Base page height; ignored when width is supplied",
        "原始尺寸",
        "Intrinsic size",
    ),
    "scale": (
        "页面缩放倍率；PDF 中也乘以 fit 适配后的尺寸",
        "Page scale multiplier; also multiplies the fitted size in PDF",
        "1",
        "1",
    ),
    "rotate": (
        "页面顺时针旋转角度，通常为 0/90/180/270",
        "Clockwise page rotation, usually 0/90/180/270",
        "0",
        "0",
    ),
    "renderTextLayer": (
        "是否渲染可选择的文字层",
        "Whether to render selectable text",
        "true",
        "true",
    ),
    "renderAnnotationLayer": (
        "是否渲染链接和批注层",
        "Whether to render links and annotations",
        "true",
        "true",
    ),
    "renderForms": (
        "是否渲染交互表单，需要开启批注层",
        "Whether to render interactive forms; annotations must be enabled",
        "false",
        "false",
    ),
    "renderMode": (
        "canvas 渲染页面；none 不绘制页面画布",
        "canvas renders the page; none disables the page canvas",
        "canvas",
        "canvas",
    ),
    "canvasBackground": (
        "画布背景色",
        "Canvas background color",
        "渲染器默认",
        "Renderer default",
    ),
    "devicePixelRatio": (
        "物理像素与 CSS 像素之比",
        "Physical-pixel to CSS-pixel ratio",
        "window.devicePixelRatio",
        "window.devicePixelRatio",
    ),
    "pageColors": (
        "页面前景色与背景色对象：foreground、background",
        "Page color overrides: foreground and background",
        "PDF 原始颜色",
        "Original PDF colors",
    ),
    "options": (
        "JSON 安全的文档加载配置，详见下表",
        "JSON-safe document loading options; see below",
        "本地资源配置",
        "Local asset configuration",
    ),
    "assetBaseUrl": (
        "与 PDF.js 版本匹配的辅助资源根地址，可替换为 CDN",
        "Version-matched PDF.js asset root; may use a CDN",
        "包内本地资源",
        "Packaged local assets",
    ),
    "workerSrc": (
        "PDF.js 模块 Worker 地址，优先于 assetBaseUrl",
        "PDF.js module Worker URL; overrides assetBaseUrl",
        "本地 Worker 或 assetBaseUrl 下的 Worker",
        "Local Worker or Worker under assetBaseUrl",
    ),
    "imageResourcesPath": (
        "批注图片资源路径",
        "Annotation image resource path",
        "文档辅助资源的 web/images/",
        "Document asset web/images/ directory",
    ),
    "externalLinkRel": (
        "外部链接的 rel 属性",
        "External link rel attribute",
        "noopener noreferrer nofollow",
        "noopener noreferrer nofollow",
    ),
    "externalLinkTarget": (
        "外部链接打开目标：_self/_blank/_parent/_top",
        "External link target: _self/_blank/_parent/_top",
        "当前窗口",
        "Current window",
    ),
    "password": (
        "加密文档密码；输入不会复制到事件输出中",
        "Encrypted document password; not copied into event outputs",
        "未设置",
        "Not set",
    ),
    "numPages": ("只读：文档总页数", "Read-only document page count", "None", "None"),
    "documentData": (
        "只读：页数和文档指纹，不是完整 PDF 元数据",
        "Read-only page count and fingerprints, not full PDF metadata",
        "None",
        "None",
    ),
    "pageData": (
        "只读：最近加载页面的页码及原始、渲染尺寸",
        "Read-only latest loaded page number and intrinsic/rendered dimensions",
        "None",
        "None",
    ),
    "loadProgress": (
        "只读：已加载字节 loaded 与总字节 total；总量可能未知",
        "Read-only loaded/total byte counts; total may be unknown",
        "None",
        "None",
    ),
    "sourceLoaded": (
        "只读：当前文档源是否已获取，不代表页面已渲染",
        "Read-only source retrieval status, not page render completion",
        "false",
        "false",
    ),
    "errorData": (
        "只读：最近错误的 stage、name、message",
        "Read-only latest error stage, name, and message",
        "None",
        "None",
    ),
    "passwordData": (
        "只读：need-password 或 incorrect-password 密码请求",
        "Read-only need-password or incorrect-password challenge",
        "None",
        "None",
    ),
    "itemClickData": (
        "只读：目标 pageNumber/pageIndex 和事件 timestamp，支持重复点击",
        "Read-only destination pageNumber/pageIndex and timestamp for repeated clicks",
        "None",
        "None",
    ),
    "renderData": (
        "只读：最近渲染完成页面的页码及尺寸",
        "Read-only latest rendered page number and dimensions",
        "None",
        "None",
    ),
    "annotationsData": (
        "只读：最近批注层结果，含 pageNumber、layer、count",
        "Read-only latest annotation result: pageNumber, layer, count",
        "None",
        "None",
    ),
    "textData": (
        "只读：最近文字层结果，含 pageNumber、layer、count",
        "Read-only latest text result: pageNumber, layer, count",
        "None",
        "None",
    ),
    "error": (
        "自定义加载或渲染失败时的内容",
        "Custom load/render failure content",
        "React-PDF 默认提示",
        "React-PDF default message",
    ),
    "noData": (
        "自定义未提供文档或页面时的内容",
        "Custom content when no document/page is provided",
        "React-PDF 默认提示",
        "React-PDF default message",
    ),
}

GENERATION_PARAMETERS = {
    "mode": (
        "生成结果输出模式：viewer 预览、download 下载链接、blob 仅生成结果；可用模式取决于安装的 PDF 包版本",
        "Generated output mode: viewer for preview, download for a download link, or blob for generation only; "
        "available modes depend on the installed PDF package version",
        "未设置",
        "Not set",
    ),
    "document": (
        "用于生成的 Document 文档树；与 file 互斥",
        "Document description to generate; mutually exclusive with file",
        "None",
        "None",
    ),
    "preview": (
        "是否展示 PDF；关闭时生成文档但不加载阅读器",
        "Whether to show the PDF; false generates a document without loading the viewer",
        "true",
        "true",
    ),
    "previewMode": (
        "pdfjs 绘制或 native 浏览器预览",
        "pdfjs rendering or native browser preview",
        "pdfjs",
        "pdfjs",
    ),
    "generating": (
        "只读：生成任务状态，与 Dash 加载不同",
        "Read-only generation activity, separate from Dash loading",
        "false",
        "false",
    ),
    "url": (
        "只读：当前生成结果的浏览器 Blob URL",
        "Read-only current generated browser Blob URL",
        "None",
        "None",
    ),
    "data": (
        "只读：开启 returnBase64 后返回 Base64",
        "Read-only Base64 when returnBase64 is enabled",
        "None",
        "None",
    ),
    "size": ("只读：生成结果字节数", "Read-only generated byte count", "0", "0"),
    "fileName": ("原生预览 iframe 标题", "Native preview iframe title", "document.pdf", "document.pdf"),
    "autoGenerate": (
        "文档或字体配置变化时自动生成",
        "Generate automatically on document or font changes",
        "true",
        "true",
    ),
    "n_generate": (
        "改变计数触发手动生成",
        "Change counter to trigger manual generation",
        "0",
        "0",
    ),
    "n_render": (
        "只读：成功生成次数，不随翻页增加",
        "Read-only successful generation count, unchanged by page drawing",
        "0",
        "0",
    ),
    "n_clicks": (
        "只读：下载链接被点击的次数",
        "Read-only number of download link clicks",
        "0",
        "0",
    ),
    "returnBase64": (
        "按需导出生成结果，不重新排版",
        "Export generated PDF without re-layout",
        "false",
        "false",
    ),
    "showDownload": (
        "是否在预览旁显示下载链接",
        "Whether to show a download link alongside the preview",
        "true",
        "true",
    ),
    "downloadLabel": (
        "下载链接文字",
        "Download link label",
        "Download PDF",
        "Download PDF",
    ),
    "showToolbar": (
        "原生浏览器预览工具栏提示；组合式示例另行提供阅读器控件",
        "Native browser toolbar hint; the composed example supplies reader controls separately",
        "true",
        "true",
    ),
    "frameId": (
        "原生预览 iframe 标识",
        "Native preview iframe ID",
        "未设置",
        "Not set",
    ),
    "rendererVersion": (
        "只读：生成引擎版本",
        "Read-only generation engine version",
        "None",
        "None",
    ),
    "fonts": (
        "生成使用的字体注册列表",
        "Generation font registrations",
        "未设置",
        "Not set",
    ),
    "fontAction": (
        "生成前字体操作",
        "Font action before generation",
        "未设置",
        "Not set",
    ),
    "fontDescriptors": (
        "字体诊断配置",
        "Font diagnostic descriptors",
        "未设置",
        "Not set",
    ),
    "emojiSource": (
        "生成表情资源配置",
        "Generation emoji resources",
        "未设置",
        "Not set",
    ),
    "hyphenationCallback": (
        "生成分词命名函数引用",
        "Named generation hyphenation function",
        "未设置",
        "Not set",
    ),
    "fontFamilies": (
        "只读：字体名称列表",
        "Read-only font family diagnostics",
        "None",
        "None",
    ),
    "fontInfo": (
        "只读：字体诊断信息",
        "Read-only font source diagnostics",
        "None",
        "None",
    ),
}
PARAMETERS.update(GENERATION_PARAMETERS)

OPTIONS = {
    "cMapUrl": (
        "字符映射目录地址",
        "Character map directory URL",
        "本地 cmaps/",
        "Local cmaps/",
    ),
    "cMapPacked": (
        "字符映射是否采用二进制格式",
        "Whether character maps are binary packed",
        "true",
        "true",
    ),
    "standardFontDataUrl": (
        "标准字体目录地址",
        "Standard font directory URL",
        "本地 standard_fonts/",
        "Local standard_fonts/",
    ),
    "wasmUrl": ("WASM 目录地址", "WASM directory URL", "本地 wasm/", "Local wasm/"),
    "iccUrl": (
        "ICC 色彩配置目录地址",
        "ICC profile directory URL",
        "本地 iccs/",
        "Local iccs/",
    ),
    "httpHeaders": (
        "请求文档时附加的 HTTP 请求头",
        "Additional HTTP headers for PDF requests",
        "未设置",
        "Not set",
    ),
    "withCredentials": (
        "跨域请求是否携带凭据",
        "Whether cross-origin requests include credentials",
        "false",
        "false",
    ),
    "password": (
        "初始密码；优先推荐组件的 password 参数",
        "Initial password; prefer the component password property",
        "未设置",
        "Not set",
    ),
    "isEvalSupported": (
        "是否允许表达式求值",
        "Whether expression evaluation is allowed",
        "false",
        "false",
    ),
}


COMMON_PROPERTIES = {
    "id",
    "key",
    "style",
    "className",
    "tabIndex",
    "role",
    "dir",
    "lang",
    "hidden",
    "loading_state",
    "data-*",
    "aria-*",
}


def parameter_table(locale, properties, definitions, component=None):
    english = locale == "en-us"
    description_index, default_index = (1, 3) if english else (0, 2)
    rows = [
        "| Property | Description | Type | Default |" if english else "| 属性 | 说明 | 类型 | 默认值 |",
        "| --- | --- | --- | --- |",
    ]
    parameters = inspect.signature(getattr(dpc, component or "PDF").__init__).parameters
    for name in properties:
        row = definitions[name]
        default = row[default_index]
        if default in {
            "未设置",
            "Not set",
            "None",
            "继承",
            "Inherited",
            "Dash 管理",
            "Managed by Dash",
            "未启用",
            "Disabled",
            "原始尺寸",
            "Intrinsic size",
            "渲染器默认",
            "Renderer default",
            "PDF 原始颜色",
            "Original PDF colors",
            "当前窗口",
            "Current window",
        }:
            default = "-"
        if name == "rotate":
            default = "0" if component == "PDF" else "-"
        if definitions is OPTIONS:
            type_text = (
                "bool"
                if name in {"cMapPacked", "withCredentials", "isEvalSupported"}
                else "dict[str, str]"
                if name == "httpHeaders"
                else "str"
            )
        else:
            type_text = annotation_text(parameters[name].annotation) if name in parameters else "str"
            type_text = re.sub(r"dash_pdf_components\.[A-Za-z_][A-Za-z0-9_]*\.", "", type_text)
        escaped_type = type_text.replace("|", "\\|")
        rows.append(f"| `{name}` | {row[description_index]} | {escaped_type} | {default} |")
    return "\n".join(rows)


@lru_cache(maxsize=1)
def primitive_metadata():
    metadata = json.loads(files(dpc).joinpath("metadata.json").read_text(encoding="utf-8"))
    return {item["displayName"]: item for item in metadata.values()}


def component_api_markdown(locale, component_name):
    """Build the API reference for one public dash-pdf-components component."""
    english = locale == "en-us"
    if component_name == "PDF":
        properties = dpc.PDF()._prop_names
        common = sorted(set(properties) & COMMON_PROPERTIES)
        specific = [prop for prop in properties if prop not in COMMON_PROPERTIES]
        sections = ["## dpc.PDF"]
        sections.append(
            (
                "PDF generates and optionally displays documents. Use a browser link or Dash dcc.Download to "
                "download. Document/Page/Text and other nodes describe generated content. file and document are "
                "mutually exclusive. Omit pages to display "
                "pageNumber, or use pages='all' for continuous reading. Defaults describe browser behavior rather "
                "than Python None. Output properties contain the latest event."
            )
            if english
            else (
                "PDF 负责生成和按需展示文档；使用浏览器链接或 Dash 的 dcc.Download 下载。Document/Page/Text "
                "等节点描述生成内容。file 与 document 互斥。"
                "省略 pages 时显示 pageNumber 指定页面，也可使用 pages='all' 连续展示全部页面。"
                "默认值表示浏览器中的实际行为，而不是 Python 构造函数中的 None；输出参数保存最近一次事件。"
            )
        )
        sections.extend(
            [
                "### Common Properties" if english else "### 公共参数",
                parameter_table(locale, common, PARAMETERS, "PDF"),
                "### PDF",
                parameter_table(locale, specific, PARAMETERS, "PDF"),
                "### options",
                parameter_table(locale, OPTIONS, OPTIONS, "PDF"),
            ]
        )
        return "\n\n".join(sections)

    if component_name not in COMPONENTS:
        raise KeyError(f"Unknown PDF component: {component_name}")
    exported = set(dpc.__all__) - {"PDF"}
    if exported != set(COMPONENTS):
        raise RuntimeError("PDF primitive descriptions do not match installed DPC components")
    index = 1 if english else 0
    metadata = primitive_metadata()[component_name]
    parameters = inspect.signature(getattr(dpc, component_name).__init__).parameters
    rows = [
        "| Property | Description | Type | Default |" if english else "| 属性 | 说明 | 类型 | 默认值 |",
        "| --- | --- | --- | --- |",
    ]
    for property_name, prop in metadata["props"].items():
        if property_name == "setProps":
            continue
        description = PROPERTIES[property_name][index]
        parameter = parameters.get(property_name)
        type_text = annotation_text(parameter.annotation) if parameter is not None else metadata_python_type(prop)
        type_text = re.sub(r"dash_pdf_components\.[A-Za-z_][A-Za-z0-9_]*\.", "", type_text).replace("|", "\\|")
        default = prop.get("defaultValue", {}).get("value", "-")
        rows.append(f"| `{property_name}` | {description} | {type_text} | {default} |")
    return "\n\n".join([f"## dpc.{component_name}", COMPONENTS[component_name][index], "\n".join(rows)])


def api_markdown(locale):
    """Build the complete API reference used by MCP and integrity checks."""
    sections = ["## API", component_api_markdown(locale, "PDF")]
    sections.extend(component_api_markdown(locale, name) for name in COMPONENTS)
    return "\n\n".join(sections)


def primitive_api_markdown(locale):
    """Document every public primitive and property using installed metadata."""
    return [component_api_markdown(locale, name) for name in COMPONENTS]
