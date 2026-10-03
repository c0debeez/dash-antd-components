"""Shared clientside helpers for Markdown documentation demos."""

THEME_CALLBACK_JS = """function (mode, docsTokenTheme, docsTheme) {
    const triggered = dash_clientside.callback_context.triggered_id;
    if (!["light", "dark"].includes(docsTokenTheme)) {
        return [dash_clientside.no_update, dash_clientside.no_update];
    }
    const docsMode = docsTokenTheme;
    const resolvedMode = triggered === "markdown-theme-mode" && ["light", "dark"].includes(mode)
        ? mode
        : docsMode;
    const dark = resolvedMode === "dark";
    const matchingDocsTheme = resolvedMode === docsMode;
    const fontFamily = docsTheme?.token?.fontFamily;
    const fontFamilyCode = docsTheme?.token?.fontFamilyCode;
    return [
        matchingDocsTheme
            ? docsTheme
            : {
                algorithm: dark ? "dark" : "default",
                inherit: false,
                token: {
                    ...(fontFamily ? { fontFamily } : {}),
                    ...(fontFamilyCode ? { fontFamilyCode } : {})
                }
            },
        resolvedMode
    ];
}"""

THEME_STYLE_CALLBACK_JS = """function (token) {
    if (!token) {
        return { padding: 16 };
    }
    return {
        background: token.colorBgContainer,
        border: `1px solid ${token.colorBorderSecondary}`,
        padding: 16,
        borderRadius: token.borderRadius
    };
}"""
