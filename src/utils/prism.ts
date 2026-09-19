import PrismJS from "prismjs";
import "prismjs/components/prism-bash";
import "prismjs/components/prism-css";
import "prismjs/components/prism-javascript";
import "prismjs/components/prism-json";
import "prismjs/components/prism-jsx";
import "prismjs/components/prism-markdown";
import "prismjs/components/prism-markup";
import "prismjs/components/prism-python";
import "prismjs/components/prism-tsx";
import "prismjs/components/prism-typescript";

export const SUPPORTED_PRISM_LANGUAGES = [
    "plain",
    "markup",
    "markdown",
    "css",
    "javascript",
    "typescript",
    "jsx",
    "tsx",
    "json",
    "bash",
    "python",
] as const;

export type PrismLanguage = (typeof SUPPORTED_PRISM_LANGUAGES)[number];

const LANGUAGE_ALIASES: Record<string, PrismLanguage> = {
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

const SUPPORTED_LANGUAGE_SET = new Set<string>(SUPPORTED_PRISM_LANGUAGES);

export const normalizePrismLanguage = (language = "plain"): PrismLanguage => {
    const requested = language
        .trim()
        .split(/\s+/, 1)[0]
        .replace(/^language-/, "")
        .toLowerCase();
    const normalized = LANGUAGE_ALIASES[requested] || requested;
    return SUPPORTED_LANGUAGE_SET.has(normalized) ? (normalized as PrismLanguage) : "plain";
};

export const highlightCode = (code: string, language?: string) => {
    const normalizedLanguage = normalizePrismLanguage(language);
    const grammar = PrismJS.languages[normalizedLanguage] || PrismJS.languages.plain;
    return {
        language: normalizedLanguage,
        html: PrismJS.highlight(code, grammar, normalizedLanguage),
    };
};
