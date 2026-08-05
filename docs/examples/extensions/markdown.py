from __future__ import annotations

import time

from dash import Input, Output, html
from flask import Response, request, stream_with_context

import dash_antd_components as dac

from ..spec import DemoSpec

SSE_URL = "/markdown-sse?locale=zh-cn"
SYNTAX_SSE_URL = "/markdown-syntax-sse?demo=mixed&locale=zh-cn"
STREAM_PLACEHOLDER = "点击按钮开始接收流式 Markdown 内容。"

BASIC_CONTENT = """# Markdown 示例

`Markdown` 支持常用 Markdown 语法，并会对原始 HTML 进行安全处理。

## 功能

- 标题、列表和引用
- **粗体**、*斜体*与行内代码
- 表格和代码块

| 组件 | 用途 |
| --- | --- |
| Markdown | 渲染文档内容 |
| EventSource | 接收 SSE 流 |

```python
dac.Markdown(content="# Hello")
```
"""

THEME_CONTENT = """# 主题演示

用于演示 **主题切换** 与 `CSS 变量` 自定义。

- 统一字体与颜色
- 统一间距与边框
- 统一链接与引用风格

> 通过覆盖变量即可快速定制外观。

| Token | 用途 |
| --- | --- |
| --primary-color | 链接/主色 |
| --text-color | 正文文字 |
"""

STREAM_DEMOS = {
    "mixed": """## Dash Ant Design

组件、流式 Markdown 和 Dash 回调可以在同一应用中使用。

- `dash-antd-components` - 组件
- `Markdown` - 安全流式渲染
- `EventSource` - SSE 客户端

### 快速开始

查看 [Markdown 文档](/components/markdown)。

| Package | Description |
| --- | --- |
| dash-antd-components | Dash UI component library |
| @ant-design/x-markdown | Streaming Markdown |

<welcome
  data-icon="/assets/logo.svg"
  title="你好，我是 Dash Ant Design"
  data-description="基于 Ant Design 的 Dash 组件库"
></welcome>
""",
    "link": "了解更多：[Dash Ant Design](https://github.com/ant-design/ant-design)",
    "image": "![Dash Ant Design](/assets/logo.svg)",
    "html": (
        '<welcome data-icon="/assets/logo.svg" title="你好，我是 Dash Ant Design" '
        'data-description="基于 Ant Design 的 Dash 组件库"></welcome>'
    ),
    "table": """| Package | Description |
| --- | --- |
| dash-antd-components | Dash UI component library |
| @ant-design/x-markdown | Streaming Markdown |""",
    "emphasis": "**粗体**、*斜体*与***粗斜体***。",
    "inline-code": "运行 `uv add dash-antd-components`。",
}

STREAM_DEMOS_EN = {
    "mixed": """## Dash Ant Design

Components, streaming Markdown, and Dash callbacks can be used in one application.

- `dash-antd-components` - components
- `Markdown` - safe streaming rendering
- `EventSource` - SSE client

### Get started

See the [Markdown documentation](/components/markdown).

| Package | Description |
| --- | --- |
| dash-antd-components | Dash UI component library |
| @ant-design/x-markdown | Streaming Markdown |

<welcome
  data-icon="/assets/logo.svg"
  title="Hello, I'm Dash Ant Design"
  data-description="Dash components based on Ant Design"
></welcome>
""",
    "link": "Learn more: [Dash Ant Design](https://github.com/ant-design/ant-design).",
    "image": "![Dash Ant Design](/assets/logo.svg)",
    "html": (
        '<welcome data-icon="/assets/logo.svg" title="Hello, I\'m Dash Ant Design" '
        'data-description="Dash components based on Ant Design"></welcome>'
    ),
    "table": """| Package | Description |
| --- | --- |
| dash-antd-components | Dash UI component library |
| @ant-design/x-markdown | Streaming Markdown |""",
    "emphasis": "**bold**, *italic*, and ***both***.",
    "inline-code": "Run `uv add dash-antd-components`.",
}

THEME_CALLBACK_JS = """function (mode, preferences) {
    const triggered = dash_clientside.callback_context.triggered_id;
    const selected = preferences?.theme || "light";
    const systemDark = selected === "system"
        ? window.matchMedia("(prefers-color-scheme: dark)").matches
        : selected === "dark";
    const resolvedMode = !triggered || triggered === "usage-preferences"
        ? (systemDark ? "dark" : "light")
        : mode;
    const dark = resolvedMode === "dark";
    return [
        dark ? "x-markdown-dark" : "x-markdown-light",
        {
            background: dark ? "#141414" : "#ffffff",
            border: dark ? "1px solid rgba(255, 255, 255, 0.14)" : "1px solid rgba(5, 5, 5, 0.06)",
            padding: 16,
            borderRadius: 6
        },
        resolvedMode
    ];
}"""

STREAM_SYNTAX_REQUEST_JS = """function (demo, rerender, preferences) {
    const locale = preferences?.locale === "en-us" ? "en-us" : "zh-cn";
    const requestId = `${Date.now()}-${rerender || 0}`;
    return `/markdown-syntax-sse?demo=${encodeURIComponent(demo || "mixed")}&locale=${locale}&request=${requestId}`;
}"""

STREAM_SYNTAX_RENDER_JS = """function (content, status, preferences) {
    const selected = preferences?.theme || "light";
    const dark = document.documentElement.classList.contains("dark") || selected === "dark" || (
        selected === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches
    );
    const streaming = status === "CONNECTING" || status === "CONNECTED";
    const partial = content || "";

    return [
        partial,
        partial,
        {
            hasNextChunk: streaming,
            incompleteMarkdownComponentMap: {
                image: "incomplete-image",
                link: "incomplete-link",
                table: "incomplete-table",
                html: "incomplete-html",
                emphasis: "incomplete-emphasis",
                "inline-code": "incomplete-inline-code"
            },
            enableAnimation: true,
            animationConfig: { fadeDuration: 200, easing: "ease-in-out" },
            tail: streaming
        },
        streaming,
        `x-markdown-auto-theme ${dark ? "x-markdown-dark" : "x-markdown-light"}`
    ];
}"""

MARKDOWN_COMPONENTS_JS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
var dac = window.dash_antd_components;
dacfuncs.markdown = dacfuncs.markdown || {};

dacfuncs.markdown.incompleteImage = function () {
    return React.createElement(dac.SkeletonImage, {
        active: true,
        style: { width: 60, height: 60 }
    });
};

dacfuncs.markdown.incompleteLink = function (props) {
    const raw = decodeURIComponent(String(props["data-raw"] || ""));
    const match = raw.match(/^\\[([^\\]]*)\\]/);
    return React.createElement(
        "a",
        { href: "#", style: { pointerEvents: "none" } },
        match ? match[1] : raw.slice(1)
    );
};

dacfuncs.markdown.incompleteTable = function () {
    return React.createElement(dac.SkeletonNode, { active: true, style: { width: 160 } });
};

dacfuncs.markdown.incompleteHtml = function () {
    return React.createElement(dac.SkeletonNode, {
        active: true,
        style: { width: 320, height: 96 }
    });
};

dacfuncs.markdown.incompleteEmphasis = function (props) {
    const raw = decodeURIComponent(String(props["data-raw"] || ""));
    const match = raw.match(/^([*_]{1,3})([^*_]*)/);
    if (!match || !match[2]) return null;
    const content = match[2];
    if (match[1].length === 1) return React.createElement("em", null, content);
    if (match[1].length === 2) return React.createElement("strong", null, content);
    return React.createElement("em", null, React.createElement("strong", null, content));
};

dacfuncs.markdown.incompleteInlineCode = function (props) {
    const raw = decodeURIComponent(String(props["data-raw"] || ""));
    return raw ? React.createElement("code", { className: "inline-code" }, raw.slice(1)) : null;
};

dacfuncs.markdown.welcome = function (props) {
    return React.createElement(
        dac.Card,
        { size: "small", title: props.title },
        React.createElement(
            dac.Flex,
            { align: "center", gap: "small" },
            React.createElement("img", {
                src: props["data-icon"],
                alt: "",
                style: { width: 40, height: 40, flexShrink: 0 }
            }),
            props["data-description"]
        )
    );
};"""

STREAM_START_JS = """function (nClicks) {
    return nClicks ? "open" : dash_clientside.no_update;
}"""

STREAM_RENDER_JS = """function (content, status, url, preferences) {
    const streaming = status === "CONNECTING" || status === "CONNECTED";
    const english = url?.includes("locale=en-us");
    const selected = preferences?.theme || "light";
    const dark = document.documentElement.classList.contains("dark") || selected === "dark" || (
        selected === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches
    );
    return [
        content || dash_clientside.no_update,
        {
            hasNextChunk: streaming,
            enableAnimation: true,
            tail: streaming
        },
        streaming
            ? (english ? "Running..." : "运行中...")
            : (english ? "Start" : "开始"),
        streaming,
        [
            "x-markdown-auto-theme",
            dark ? "x-markdown-dark" : "x-markdown-light",
            "min-h-56 rounded-md border border-solid border-slate-200",
            "bg-white p-4 dark:border-[#303030] dark:bg-[#141414]"
        ].join(" ")
    ];
}"""

SYNTAX_CALLBACKS = f'''app.clientside_callback(
    """{STREAM_SYNTAX_REQUEST_JS}""",
    Output("markdown-syntax-event-source", "url"),
    Input("markdown-syntax-demo", "value"),
    Input("markdown-syntax-rerender", "n_clicks"),
    Input("usage-preferences", "data"),
)

app.clientside_callback(
    """{STREAM_SYNTAX_RENDER_JS}""",
    Output("markdown-syntax-source", "code"),
    Output("markdown-syntax-output", "content"),
    Output("markdown-syntax-output", "streaming"),
    Output("markdown-syntax-rerender", "loading"),
    Output("markdown-syntax-output", "className"),
    Input("markdown-syntax-event-source", "streamData"),
    Input("markdown-syntax-event-source", "status"),
    Input("usage-preferences", "data"),
)

@app.server.get("/markdown-syntax-sse")
def markdown_syntax_sse():
    demo = request.args.get("demo", "mixed")
    locale = request.args.get("locale", "zh-cn")
    content = STREAM_DEMOS_EN.get(demo, STREAM_DEMOS_EN["mixed"]) if locale == "en-us" else STREAM_DEMOS.get(
        demo, STREAM_DEMOS["mixed"]
    )

    def generate():
        for index in range(0, len(content), 16):
            chunk = content[index : index + 16]
            data = "\\n".join(f"data: {{line}}" for line in chunk.split("\\n"))
            yield f"id: {{index // 16}}\\n{{data}}\\n\\n"
            time.sleep(0.06)

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={{"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}},
    )'''

STREAM_CALLBACKS = f'''app.clientside_callback(
    """{STREAM_START_JS}""",
    Output("markdown-sse-source", "operation"),
    Input("markdown-sse-start", "n_clicks"),
    prevent_initial_call=True,
)

app.clientside_callback(
    """{STREAM_RENDER_JS}""",
    Output("markdown-sse-output", "content"),
    Output("markdown-sse-output", "streaming"),
    Output("markdown-sse-start", "children"),
    Output("markdown-sse-start", "loading"),
    Output("markdown-sse-output", "className"),
    Input("markdown-sse-source", "streamData"),
    Input("markdown-sse-source", "status"),
    Input("markdown-sse-source", "url"),
    Input("usage-preferences", "data"),
)

@app.server.get("/markdown-sse")
def markdown_sse():
    chunks = [
        "# SSE 流式 Markdown\\n\\n",
        "内容由 `EventSource` 逐块接收，并实时传递给 `Markdown`。\\n\\n",
        "## 实时内容\\n\\n",
        "- 第一段已经到达\\n",
        "- 第二段正在渲染\\n\\n",
        "```python\\n",
        "dac.EventSource(url='/markdown-sse')\\n",
        "```\\n",
    ]

    def generate():
        for index, chunk in enumerate(chunks):
            data = "\\n".join(f"data: {{line}}" for line in chunk.split("\\n"))
            yield f"id: {{index}}\\n{{data}}\\n\\n"
            time.sleep(0.12)

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={{"Cache-Control": "no-cache", "X-Accel-Buffering": "no"}},
    )'''


def basic():
    return dac.Markdown(
        content=BASIC_CONTENT,
        id="markdown-basic-output",
        className="x-markdown-auto-theme",
        openLinksInNewTab=True,
    )


def theme_switching():
    return dac.Flex(
        [
            dac.Segmented(
                id="markdown-theme-mode",
                options=[
                    {"label": "亮色", "value": "light"},
                    {"label": "暗色", "value": "dark"},
                ],
                className="self-start",
            ),
            html.Div(
                dac.Markdown(
                    id="markdown-theme-output",
                    content=THEME_CONTENT,
                    className="x-markdown-light",
                ),
                id="markdown-theme-container",
                style={
                    "background": "#ffffff",
                    "border": "1px solid rgba(5, 5, 5, 0.06)",
                    "padding": 16,
                    "borderRadius": 6,
                },
            ),
        ],
        vertical=True,
        gap="small",
    )


def streaming_syntax():
    options = [
        {"label": "混合语法", "value": "mixed"},
        {"label": "链接", "value": "link"},
        {"label": "图片", "value": "image"},
        {"label": "HTML", "value": "html"},
        {"label": "表格", "value": "table"},
        {"label": "强调", "value": "emphasis"},
        {"label": "行内代码", "value": "inline-code"},
    ]
    components = {
        "incomplete-image": {"function": "markdown.incompleteImage"},
        "incomplete-link": {"function": "markdown.incompleteLink"},
        "incomplete-table": {"function": "markdown.incompleteTable"},
        "incomplete-html": {"function": "markdown.incompleteHtml"},
        "incomplete-emphasis": {"function": "markdown.incompleteEmphasis"},
        "incomplete-inline-code": {"function": "markdown.incompleteInlineCode"},
        "welcome": {"function": "markdown.welcome"},
    }
    return dac.Flex(
        [
            dac.EventSource(
                id="markdown-syntax-event-source",
                url=SYNTAX_SSE_URL,
                autoReconnect=False,
                streamDataThrottle=30,
            ),
            dac.Segmented(
                id="markdown-syntax-demo",
                value="mixed",
                options=options,
                block=True,
            ),
            html.Div(
                [
                    dac.Card(
                        dac.Prism(
                            "",
                            id="markdown-syntax-source",
                            className="m-0 h-full overflow-auto whitespace-pre-wrap break-words text-xs",
                            language="markdown",
                            theme="system",
                        ),
                        title="Markdown 源码",
                        size="small",
                        className="min-w-0 flex-1",
                        styles={"body": {"height": 320, "overflow": "auto"}},
                    ),
                    dac.Card(
                        dac.Markdown(
                            id="markdown-syntax-output",
                            content="",
                            className="x-markdown-auto-theme x-markdown-light",
                            paragraphTag="div",
                            openLinksInNewTab=True,
                            dompurifyConfig={"ADD_ATTR": ["icon", "description"]},
                            components=components,
                            streaming={"hasNextChunk": False},
                        ),
                        title="渲染结果",
                        extra=dac.Button(
                            "重新渲染",
                            id="markdown-syntax-rerender",
                            size="small",
                            autoInsertSpace=False,
                        ),
                        size="small",
                        className="min-w-0 flex-1",
                        styles={"body": {"height": 320, "overflow": "auto"}},
                    ),
                ],
                className="flex flex-col gap-4 lg:flex-row",
            ),
        ],
        vertical=True,
        gap="medium",
    )


def sse_streaming():
    return dac.Flex(
        [
            dac.EventSource(
                id="markdown-sse-source",
                url=SSE_URL,
                immediate=False,
                autoReconnect=False,
                streamDataThrottle=50,
            ),
            dac.Button("开始", id="markdown-sse-start", type="primary", autoInsertSpace=False),
            dac.Markdown(
                id="markdown-sse-output",
                content=STREAM_PLACEHOLDER,
                streaming={
                    "hasNextChunk": False,
                    "enableAnimation": True,
                    "tail": False,
                },
                className=(
                    "x-markdown-auto-theme x-markdown-light min-h-56 rounded-md border border-solid border-slate-200 "
                    "bg-white p-4 dark:border-[#303030] dark:bg-[#141414]"
                ),
            ),
        ],
        vertical=True,
        gap="medium",
    )


def _stream_chunks(locale: str):
    if locale == "en-us":
        return [
            "# SSE streaming Markdown\n\n",
            "Content is received chunk by chunk by `EventSource` and passed to `Markdown` in real time.\n\n",
            "## Live content\n\n",
            "- The first chunk has arrived\n",
            "- The second chunk is rendering\n\n",
            "```python\n",
            "dac.EventSource(url='/markdown-sse')\n",
            "```\n",
        ]
    return [
        "# SSE 流式 Markdown\n\n",
        "内容由 `EventSource` 逐块接收，并实时传递给 `Markdown`。\n\n",
        "## 实时内容\n\n",
        "- 第一段已经到达\n",
        "- 第二段正在渲染\n\n",
        "```python\n",
        "dac.EventSource(url='/markdown-sse')\n",
        "```\n",
    ]


def _markdown_sse_response():
    chunks = _stream_chunks(request.args.get("locale", "zh-cn"))

    def generate():
        for index, chunk in enumerate(chunks):
            data = "\n".join(f"data: {line}" for line in chunk.split("\n"))
            yield f"id: {index}\n{data}\n\n"
            time.sleep(0.12)

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


def _markdown_syntax_sse_response():
    demo = request.args.get("demo", "mixed")
    locale = request.args.get("locale", "zh-cn")
    demos = STREAM_DEMOS_EN if locale == "en-us" else STREAM_DEMOS
    content = demos.get(demo, demos["mixed"])

    def generate():
        for index in range(0, len(content), 16):
            chunk = content[index : index + 16]
            data = "\n".join(f"data: {line}" for line in chunk.split("\n"))
            yield f"id: {index // 16}\n{data}\n\n"
            time.sleep(0.06)

    return Response(
        stream_with_context(generate()),
        mimetype="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


DEMOS = (
    DemoSpec(
        "markdown-basic",
        "markdown",
        "基本用法",
        "渲染标题、列表、表格和代码块",
        basic,
        wide=True,
    ),
    DemoSpec(
        "markdown-theme",
        "markdown",
        "主题切换",
        "切换内置亮色与暗色主题样式",
        theme_switching,
        javascript=THEME_CALLBACK_JS,
        wide=True,
    ),
    DemoSpec(
        "markdown-streaming-syntax",
        "markdown",
        "流式语法处理",
        "使用 SSE 逐块传输 Markdown，并展示未完成语法的占位渲染",
        streaming_syntax,
        javascript=MARKDOWN_COMPONENTS_JS,
        python_callback=SYNTAX_CALLBACKS,
        source="dash",
        wide=True,
    ),
    DemoSpec(
        "markdown-sse",
        "markdown",
        "SSE 流式渲染",
        "使用 EventSource 接收服务端事件，并在浏览器端持续更新 Markdown",
        sse_streaming,
        python_callback=STREAM_CALLBACKS,
        source="dash",
        wide=True,
    ),
)


def register_callbacks(app):
    endpoint = "markdown_sse"
    if endpoint not in app.server.view_functions:
        app.server.add_url_rule("/markdown-sse", endpoint, _markdown_sse_response, methods=["GET"])
    syntax_endpoint = "markdown_syntax_sse"
    if syntax_endpoint not in app.server.view_functions:
        app.server.add_url_rule(
            "/markdown-syntax-sse",
            syntax_endpoint,
            _markdown_syntax_sse_response,
            methods=["GET"],
        )

    app.clientside_callback(
        THEME_CALLBACK_JS,
        Output("markdown-theme-output", "className"),
        Output("markdown-theme-container", "style"),
        Output("markdown-theme-mode", "value"),
        Input("markdown-theme-mode", "value"),
        Input("usage-preferences", "data"),
    )
    app.clientside_callback(
        STREAM_SYNTAX_REQUEST_JS,
        Output("markdown-syntax-event-source", "url"),
        Input("markdown-syntax-demo", "value"),
        Input("markdown-syntax-rerender", "n_clicks"),
        Input("usage-preferences", "data"),
    )
    app.clientside_callback(
        STREAM_SYNTAX_RENDER_JS,
        Output("markdown-syntax-source", "code"),
        Output("markdown-syntax-output", "content"),
        Output("markdown-syntax-output", "streaming"),
        Output("markdown-syntax-rerender", "loading"),
        Output("markdown-syntax-output", "className"),
        Input("markdown-syntax-event-source", "streamData"),
        Input("markdown-syntax-event-source", "status"),
        Input("usage-preferences", "data"),
    )
    app.clientside_callback(
        STREAM_START_JS,
        Output("markdown-sse-source", "operation"),
        Input("markdown-sse-start", "n_clicks"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        STREAM_RENDER_JS,
        Output("markdown-sse-output", "content"),
        Output("markdown-sse-output", "streaming"),
        Output("markdown-sse-start", "children"),
        Output("markdown-sse-start", "loading"),
        Output("markdown-sse-output", "className"),
        Input("markdown-sse-source", "streamData"),
        Input("markdown-sse-source", "status"),
        Input("markdown-sse-source", "url"),
        Input("usage-preferences", "data"),
    )

    app.clientside_callback(
        """function (preferences) {
            const selected = preferences?.theme || "system";
            const dark = selected === "dark" || (
                selected === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches
            );
            const themeClass = dark ? "x-markdown-dark" : "x-markdown-light";
            return `x-markdown-auto-theme ${themeClass}`;
        }""",
        Output("markdown-basic-output", "className"),
        Input("usage-preferences", "data"),
    )
