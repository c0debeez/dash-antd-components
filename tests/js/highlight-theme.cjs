const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const ts = require("typescript");
const { theme: antdTheme } = require("antd");
const { Prism, themes } = require("prism-react-renderer");

const load = (path, dependencies = {}) => {
    const compiled = ts.transpileModule(fs.readFileSync(path, "utf8"), {
        compilerOptions: {
            module: ts.ModuleKind.CommonJS,
            jsx: ts.JsxEmit.React,
            esModuleInterop: true,
        },
    }).outputText;
    const context = {
        exports: {},
        require: (name) => dependencies[name] || require(name),
    };
    vm.runInNewContext(compiled, context);
    return context.exports;
};
const utilities = load("src/utils/highlight.tsx", {
    "./theme": load("src/utils/theme.ts"),
    "./fonts": load("src/utils/fonts.ts", { "antd/es/theme": antdTheme }),
});

assert.equal(utilities.normalizeHighlightLanguage("language-Mermaid"), "mermaid");
assert.equal(utilities.normalizeHighlightLanguage("unknown"), "plain");
const mermaidSource = [
    '%%{init: {"theme":"base"}}%%',
    "flowchart TD",
    "  %% Review first",
    '  Review{"Approved?"} -->|Yes| Publish["Publish"]',
    '  Review -.->|No| Edit["Revise"]',
    "  Publish:::approved",
    "  classDef approved fill:#eee;",
].join("\n");
const mermaidTokens = Prism.tokenize(mermaidSource, Prism.languages.mermaid);
assert.equal(mermaidTokens.map((token) => (typeof token === "string" ? token : token.content)).join(""), mermaidSource);
for (const [type, content] of [
    ["comment", '%%{init: {"theme":"base"}}%%'],
    ["comment", "%% Review first"],
    ["keyword", "flowchart"],
    ["constant", "TD"],
    ["function", "Review"],
    ["operator", "-->"],
    ["operator", "-.->"],
    ["operator", ":::"],
    ["string", "|Yes|"],
    ["string", '"Approved?"'],
    ["keyword", "classDef"],
    ["property", "fill"],
]) {
    assert.ok(
        mermaidTokens.some((token) => token.type === type && token.content === content),
        `${type}: ${content}`
    );
}

const channels = (color) => {
    if (color.startsWith("#")) {
        return color
            .slice(1)
            .match(/../g)
            .map((channel) => parseInt(channel, 16) / 255);
    }
    return color
        .match(/[\d.]+/g)
        .map(Number)
        .map((channel, index) => (index < 3 ? channel / 255 : channel));
};
const luminance = (rgb) =>
    rgb
        .slice(0, 3)
        .map((channel) => (channel <= 0.04045 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4))
        .reduce((total, value, index) => total + value * [0.2126, 0.7152, 0.0722][index], 0);
const contrast = (foreground, background) => {
    const fg = channels(foreground);
    const bg = channels(background);
    const alpha = fg[3] ?? 1;
    const fgL = luminance(fg.slice(0, 3).map((channel, index) => channel * alpha + bg[index] * (1 - alpha)));
    const bgL = luminance(bg);
    return (Math.max(fgL, bgL) + 0.05) / (Math.min(fgL, bgL) + 0.05);
};

for (const tokenOverrides of [
    {},
    {
        colorPrimary: "#2f81f7",
        colorBgBase: "#040609",
        colorBgContainer: "#101723",
        colorText: "#e6ecf4",
        colorTextSecondary: "#aab9cb",
        colorTextTertiary: "#8193ac",
    },
]) {
    const token = antdTheme.getDesignToken({ algorithm: antdTheme.darkAlgorithm, token: tokenOverrides });
    for (const preference of ["system", "dark"]) {
        const resolved = utilities.resolveHighlightTheme(preference, token);
        assert.equal(resolved.followsTokens, true);
        assert.equal(resolved.theme.plain.backgroundColor, token.colorBgContainer);
        for (const entry of resolved.theme.styles) {
            const ratio = contrast(entry.style.color, token.colorBgContainer);
            assert.ok(ratio >= 4.5, `${entry.types}: ${entry.style.color} contrast ${ratio.toFixed(2)} < 4.5`);
        }
        const root = utilities.getHighlightRootStyle(token, resolved.theme, true);
        assert.ok(contrast(root["--highlight-muted"], token.colorBgContainer) >= 4.5);
    }
    for (const name of utilities.HIGHLIGHT_THEME_NAMES) {
        assert.equal(utilities.resolveHighlightTheme(name, token).theme, themes[name]);
    }
    assert.equal(utilities.resolveHighlightTheme("light", token).theme, themes.vsLight);
}

const defaults = antdTheme.getDesignToken();
const defaultStack = utilities.getHighlightRootStyle(defaults, themes.vsLight, false).fontFamily;
assert.match(defaultStack, /Consolas[\s\S]*PingFang SC.*Microsoft YaHei.*Noto Sans CJK SC.*sans-serif/);

const token = antdTheme.getDesignToken({
    token: { fontFamily: '"AlibabaSans", sans-serif' },
});
const resolved = utilities.resolveHighlightTheme("system", token);
const fontFamily = utilities.getHighlightRootStyle(token, resolved.theme, true).fontFamily;
assert.ok(fontFamily.indexOf("Consolas") < fontFamily.indexOf("AlibabaSans"));
assert.ok(fontFamily.indexOf("AlibabaSans") < fontFamily.indexOf("monospace"));
assert.match(fontFamily, /AlibabaSans.*PingFang SC.*Microsoft YaHei.*Noto Sans CJK SC.*Source Han Sans SC.*sans-serif/);
const custom = { ...token, fontFamilyCode: 'var(--editor, "Custom Mono", monospace), monospace' };
assert.ok(
    utilities
        .getHighlightRootStyle(custom, resolved.theme, true)
        .fontFamily.startsWith('var(--editor, "Custom Mono", monospace), "AlibabaSans"')
);
assert.equal(utilities.resolveHighlightTheme("dark", token).theme, themes.vsDark);

const docsToken = { ...token, fontFamily: "var(--font-sans)", fontFamilyCode: "var(--font-mono)" };
const stack = utilities.getHighlightRootStyle(docsToken, resolved.theme, true).fontFamily;
assert.match(stack, /^var\(--font-mono, .*Consolas.*\), var\(--font-sans, .*Arial[\s\S]*PingFang SC/);
