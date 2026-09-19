"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output

THEME_CALLBACK_JS = """function (mode, docsTheme) {
    const triggered = dash_clientside.callback_context.triggered_id;
    const configuredAlgorithms = Array.isArray(docsTheme?.algorithm)
        ? docsTheme.algorithm
        : [docsTheme?.algorithm];
    const docsMode = configuredAlgorithms.includes("dark") ? "dark" : "light";
    const resolvedMode = triggered === "markdown-theme-mode" && ["light", "dark"].includes(mode)
        ? mode
        : docsMode;
    const dark = resolvedMode === "dark";
    return [
        { algorithm: dark ? "dark" : "default" },
        resolvedMode,
        {
            background: dark ? "#141414" : "#ffffff",
            border: dark ? "1px solid rgba(255, 255, 255, 0.14)" : "1px solid rgba(5, 5, 5, 0.06)",
            padding: 16,
            borderRadius: 6
        }
    ];
}"""

STREAM_SYNTAX_REQUEST_JS = """function (demo, rerender, preferences) {
    const locale = preferences?.locale === "en-us" ? "en-us" : "zh-cn";
    const requestId = `${Date.now()}-${rerender || 0}`;
    return [
        `/markdown-syntax-sse?demo=${encodeURIComponent(demo || "mixed")}&locale=${locale}&request=${requestId}`,
        ""
    ];
}"""

STREAM_SYNTAX_RENDER_JS = """function (content, status) {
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
        streaming
    ];
}"""

STREAM_START_JS = """function (nClicks) {
    return nClicks ? "open" : dash_clientside.no_update;
}"""

STREAM_RENDER_JS = """function (content, status, url) {
    const streaming = status === "CONNECTING" || status === "CONNECTED";
    const english = url?.includes("locale=en-us");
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
        streaming
    ];
}"""


def register_callbacks(app):
    app.clientside_callback(
        THEME_CALLBACK_JS,
        Output("markdown-theme-provider", "theme"),
        Output("markdown-theme-mode", "value"),
        Output("markdown-theme-container", "style"),
        Input("markdown-theme-mode", "value"),
        Input("usage-config-provider", "theme"),
    )
    app.clientside_callback(
        STREAM_SYNTAX_REQUEST_JS,
        Output("markdown-syntax-event-source", "url"),
        Output("markdown-syntax-event-source", "streamData"),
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
        Input("markdown-syntax-event-source", "streamData"),
        Input("markdown-syntax-event-source", "status"),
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
        Input("markdown-sse-source", "streamData"),
        Input("markdown-sse-source", "status"),
        Input("markdown-sse-source", "url"),
    )
