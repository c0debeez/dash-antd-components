import React, { useEffect, useMemo, useState } from "react";
import CheckOutlined from "@ant-design/icons/CheckOutlined";
import CopyOutlined from "@ant-design/icons/CopyOutlined";
import PrismJS from "prismjs";
import "prismjs/components/prism-bash";
import "prismjs/components/prism-css";
import "prismjs/components/prism-javascript";
import "prismjs/components/prism-json";
import "prismjs/components/prism-jsx";
import "prismjs/components/prism-python";
import "prismjs/components/prism-tsx";
import "prismjs/components/prism-typescript";
import "./Prism.css";
import { omit } from "ramda";
import { PrismProps } from "props/prism";
import { getLoadingState } from "utils/dash3";

type ResolvedPrismTheme = "light" | "dark";

const getSystemTheme = (): ResolvedPrismTheme => {
    if (typeof window === "undefined" || typeof document === "undefined") return "light";
    const root = document.documentElement;
    const usageTheme = root.dataset.usageTheme ?? root.dataset.theme;
    if (usageTheme === "dark" || root.classList.contains("dark")) return "dark";
    if (usageTheme === "light" || root.classList.contains("light")) return "light";

    const colorScheme = window.getComputedStyle(root).colorScheme;
    if (colorScheme === "dark") return "dark";
    if (colorScheme === "light") return "light";
    return window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light";
};

/** PrismJS code highlighter. */
const Prism = ({
    ariaLabel,
    code = "",
    copyable = false,
    dir = "ltr",
    language = "markup",
    loading_state,
    showLineNumbers = false,
    theme = "light",
    wrapLongLines = false,
    ...others
}: PrismProps) => {
    const [copied, setCopied] = useState(false);
    const [systemTheme, setSystemTheme] = useState<ResolvedPrismTheme>(getSystemTheme);
    useEffect(() => {
        if (theme !== "system" || typeof window === "undefined" || !window.matchMedia) return;
        const media = window.matchMedia("(prefers-color-scheme: dark)");
        const updateTheme = () => setSystemTheme(getSystemTheme());
        const observer = new MutationObserver(updateTheme);
        observer.observe(document.documentElement, {
            attributes: true,
            attributeFilter: ["class", "style", "data-theme", "data-usage-theme"],
        });
        updateTheme();
        media.addEventListener("change", updateTheme);
        return () => {
            observer.disconnect();
            media.removeEventListener("change", updateTheme);
        };
    }, [theme]);
    const resolvedTheme = theme === "system" ? systemTheme : theme;
    const normalizedLanguage = language.toLowerCase();
    const highlightedCode = useMemo(() => {
        const grammar = PrismJS.languages[normalizedLanguage] || PrismJS.languages.plain;
        return PrismJS.highlight(code, grammar, normalizedLanguage);
    }, [code, normalizedLanguage]);
    const lineCount = useMemo(() => Math.max(code.split("\n").length, 1), [code]);
    const copyCode = async () => {
        try {
            await navigator.clipboard.writeText(code);
        } catch {
            const textarea = document.createElement("textarea");
            textarea.value = code;
            textarea.style.position = "fixed";
            textarea.style.opacity = "0";
            document.body.appendChild(textarea);
            textarea.select();
            document.execCommand("copy");
            textarea.remove();
        }
        setCopied(true);
        window.setTimeout(() => setCopied(false), 1500);
    };

    return (
        <pre
            {...omit(["setProps", "key"], others)}
            aria-label={ariaLabel}
            className={`dac-prism language-${normalizedLanguage}${wrapLongLines ? " dac-prism-wrap" : ""}${others.className ? ` ${others.className}` : ""}`}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            data-copyable={copyable || undefined}
            data-line-numbers={showLineNumbers || undefined}
            data-theme={resolvedTheme}
            data-theme-preference={theme}
            dir={dir}
        >
            {copyable && (
                <button
                    type="button"
                    className="dac-prism-copy-button"
                    onClick={copyCode}
                    title={copied ? "已复制" : "复制代码"}
                    aria-label={copied ? "已复制" : "复制代码"}
                >
                    {copied ? <CheckOutlined /> : <CopyOutlined />}
                </button>
            )}
            {showLineNumbers && (
                <span aria-hidden className="dac-prism-line-numbers">
                    {Array.from({ length: lineCount }, (_, index) => (
                        <span key={index}>{index + 1}</span>
                    ))}
                </span>
            )}
            <code className={`language-${normalizedLanguage}`} dangerouslySetInnerHTML={{ __html: highlightedCode }} />
        </pre>
    );
};

export default Prism;
