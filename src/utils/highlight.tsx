import type { GlobalToken } from "antd";
import { Highlight as PrismHighlight, Prism, themes, type PrismTheme, type RenderProps } from "prism-react-renderer";
import React from "react";
import { isDarkColor } from "./theme";

export const SUPPORTED_HIGHLIGHT_LANGUAGES = [
    "plain",
    "markup",
    "markdown",
    "mermaid",
    "css",
    "javascript",
    "typescript",
    "jsx",
    "tsx",
    "json",
    "bash",
    "python",
] as const;

export const HIGHLIGHT_THEME_NAMES = [
    "dracula",
    "duotoneDark",
    "duotoneLight",
    "github",
    "gruvboxMaterialDark",
    "gruvboxMaterialLight",
    "jettwaveDark",
    "jettwaveLight",
    "nightOwl",
    "nightOwlLight",
    "oceanicNext",
    "okaidia",
    "oneDark",
    "oneLight",
    "palenight",
    "shadesOfPurple",
    "synthwave84",
    "ultramin",
    "vsDark",
    "vsLight",
] as const;

export type HighlightLanguage = (typeof SUPPORTED_HIGHLIGHT_LANGUAGES)[number];
export type HighlightThemeName = (typeof HIGHLIGHT_THEME_NAMES)[number];
export type HighlightTheme = "system" | "light" | "dark" | HighlightThemeName;
export type HighlightColorScheme = "light" | "dark";
export type HighlightRootStyle = React.CSSProperties & Record<`--${string}`, string | number | undefined>;

const LANGUAGE_ALIASES: Record<string, HighlightLanguage> = {
    html: "markup",
    js: "javascript",
    md: "markdown",
    py: "python",
    shell: "bash",
    sh: "bash",
    text: "plain",
    ts: "typescript",
    txt: "plain",
};

const SUPPORTED_LANGUAGE_SET = new Set<string>(SUPPORTED_HIGHLIGHT_LANGUAGES);
const HIGHLIGHT_THEME_SET = new Set<string>(HIGHLIGHT_THEME_NAMES);

Prism.languages.mermaid ??= {
    comment: [
        { pattern: /(^[^\S\r\n]*)%%\{[\s\S]*?\}%%/m, lookbehind: true, greedy: true },
        { pattern: /(^[^\S\r\n]*)%%[^\r\n]*/m, lookbehind: true, greedy: true },
    ],
    string: [{ pattern: /"(?:\\[^\r\n]|[^"\\\r\n])*"/, greedy: true }, /\|[^|\r\n]+\|/],
    constant: {
        pattern: /(\b(?:flowchart|graph|direction)[^\S\r\n]+)(?:TB|TD|BT|RL|LR)\b/,
        lookbehind: true,
    },
    keyword: {
        pattern:
            /(^[^\S\r\n]*)(?:flowchart|graph|subgraph|direction|end|classDef|class|style|linkStyle|click)(?=\s|;|$)/m,
        lookbehind: true,
    },
    operator: /[<ox]?(?:-\.+-+>?|-{2,}[>ox]?|={2,}>?)|~{3,}|:::/,
    function: /\b[A-Za-z_]\w*(?=[^\S\r\n]*(?:[[({]|@\{))/,
    property: /\b[A-Za-z_]\w*(?:-[A-Za-z]\w*)*(?=[^\S\r\n]*:(?!:))/,
    punctuation: /[{}[\]();,.:]/,
};

if (!Prism.languages.bash) {
    Prism.languages.bash = {
        comment: {
            pattern: /(^|[^"{\\])#.*/,
            lookbehind: true,
            greedy: true,
        },
        string: [
            {
                pattern: /((?:^|[^<])<<-?\s*)["']?\w+["']?[\s\S]*?(?:\r?\n|\r)\w+/,
                lookbehind: true,
                greedy: true,
            },
            {
                pattern: /(^|[^\\](?:\\\\)*)"(?:\\[\s\S]|\$\([^)]+\)|`[^`]+`|[^"\\])*"/,
                lookbehind: true,
                greedy: true,
            },
            {
                pattern: /(^|[^$\\])'[^']*'/,
                lookbehind: true,
                greedy: true,
            },
        ],
        variable: /\$(?:[\w#?*!@-]+|\{[^{}]+\})/,
        function: {
            pattern: /(^|[\s;|&])(?:function\s+)?[a-z_]\w*(?=\s*\(\s*\)\s*\{)/i,
            lookbehind: true,
        },
        keyword: /\b(?:case|coproc|do|done|elif|else|esac|fi|for|function|if|in|select|then|time|until|while)\b/,
        builtin:
            /\b(?:alias|bg|bind|break|builtin|caller|cd|command|compgen|complete|continue|declare|dirs|disown|echo|enable|eval|exec|exit|export|fc|fg|getopts|hash|help|history|jobs|kill|let|local|logout|mapfile|popd|printf|pushd|pwd|read|readarray|readonly|return|set|shift|shopt|source|suspend|test|times|trap|type|typeset|ulimit|umask|unalias|unset|wait)\b/,
        boolean: /\b(?:false|true)\b/,
        operator: /&&?|\|\|?|==?|!=?|<<-?|>>?|[&|^~]/,
        punctuation: /\$?\(\(?|\)\)?|\.\.|[{}[\];\\]/,
    };
}

export const normalizeHighlightLanguage = (language = "plain"): HighlightLanguage => {
    const requested = language
        .trim()
        .split(/\s+/, 1)[0]
        .replace(/^language-/, "")
        .toLowerCase();
    const normalized = LANGUAGE_ALIASES[requested] || requested;
    return SUPPORTED_LANGUAGE_SET.has(normalized) ? (normalized as HighlightLanguage) : "plain";
};

const getTokenTheme = (token: GlobalToken, dark: boolean): PrismTheme => ({
    plain: {
        color: token.colorText,
        backgroundColor: token.colorBgContainer,
    },
    styles: [
        {
            types: ["comment", "prolog", "doctype", "cdata"],
            style: { color: dark ? token.colorTextSecondary : token.colorTextTertiary, fontStyle: "italic" },
        },
        {
            types: ["punctuation", "operator"],
            style: { color: token.colorText },
        },
        {
            types: ["property", "tag", "boolean", "number", "constant", "symbol"],
            style: { color: dark ? token.colorInfoTextHover : token.colorInfo },
        },
        {
            types: ["selector", "attr-name", "string", "char", "builtin", "regex", "important", "variable"],
            style: { color: dark ? token.colorSuccessTextHover : token.colorSuccess },
        },
        {
            types: ["keyword", "atrule", "attr-value"],
            style: { color: dark ? token.colorErrorTextHover : token.colorError },
        },
        {
            types: ["function", "class-name"],
            style: { color: (dark ? token.purple9 : token.purple6) || token.colorPrimaryTextHover },
        },
    ],
});

export const resolveHighlightTheme = (theme: HighlightTheme, token: GlobalToken) => {
    const systemScheme: HighlightColorScheme = isDarkColor(token.colorBgBase) ? "dark" : "light";

    if (theme === "system" || theme === systemScheme) {
        return {
            colorScheme: systemScheme,
            followsTokens: true,
            theme: getTokenTheme(token, systemScheme === "dark"),
        };
    }

    if (theme === "light" || theme === "dark") {
        return {
            colorScheme: theme,
            followsTokens: false,
            theme: theme === "light" ? themes.vsLight : themes.vsDark,
        };
    }

    const resolvedTheme = HIGHLIGHT_THEME_SET.has(theme) ? themes[theme as HighlightThemeName] : themes.vsLight;
    const background = resolvedTheme.plain.backgroundColor || resolvedTheme.plain.background || token.colorBgBase;

    return {
        colorScheme: isDarkColor(background) ? ("dark" as const) : ("light" as const),
        followsTokens: false,
        theme: resolvedTheme,
    };
};

export const getHighlightRootStyle = (
    token: GlobalToken,
    theme: PrismTheme,
    followsTokens: boolean
): HighlightRootStyle => ({
    "--highlight-bg": theme.plain.backgroundColor || theme.plain.background || token.colorBgContainer,
    "--highlight-text": theme.plain.color || token.colorText,
    "--highlight-border": followsTokens ? token.colorBorderSecondary : undefined,
    "--highlight-muted": followsTokens
        ? isDarkColor(token.colorBgBase)
            ? token.colorTextSecondary
            : token.colorTextTertiary
        : undefined,
    "--highlight-focus": token.colorPrimary,
    fontFamily: [
        ...token.fontFamilyCode
            .split(",")
            .map((font) => font.trim())
            .filter((font) => font !== "monospace" && font !== "ui-monospace"),
        token.fontFamily,
        "monospace",
    ].join(", "),
    fontSize: token.fontSizeSM,
    borderRadius: token.borderRadius,
});

interface HighlightedCodeProps {
    className?: string;
    code: string;
    language?: string;
    style?: React.CSSProperties;
    theme: PrismTheme;
}

const renderTokens = ({ getLineProps, getTokenProps, tokens }: RenderProps) =>
    tokens.map((line, lineIndex) => {
        const lineProps = getLineProps({ line });
        return (
            <span
                {...lineProps}
                className={`dac-highlight-line${lineProps.className ? ` ${lineProps.className}` : ""}`}
                key={lineIndex}
            >
                {line.map((token, tokenIndex) => (
                    <span {...getTokenProps({ token })} key={tokenIndex} />
                ))}
            </span>
        );
    });

export const HighlightedCode = ({ className, code, language, style, theme }: HighlightedCodeProps) => {
    const normalizedLanguage = normalizeHighlightLanguage(language);

    return (
        <PrismHighlight prism={Prism} code={code} language={normalizedLanguage} theme={theme}>
            {({ className: rendererClassName, style: rendererStyle, ...renderProps }) => (
                <code
                    className={`${rendererClassName} language-${normalizedLanguage}${className ? ` ${className}` : ""}`}
                    style={{ ...rendererStyle, ...style }}
                >
                    {renderTokens(renderProps as RenderProps)}
                </code>
            )}
        </PrismHighlight>
    );
};
