import React, { useMemo, useState } from "react";
import CheckOutlined from "@ant-design/icons/CheckOutlined";
import CopyOutlined from "@ant-design/icons/CopyOutlined";
import { theme as antdTheme } from "antd";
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
import { omit } from "utils/object";
import { PrismProps } from "props/general/Prism";
import { getLoadingState } from "utils/dash3";
import { isDarkColor } from "utils/theme";

type ResolvedPrismTheme = "light" | "dark";

/** PrismJS code highlighter. */
const Prism = ({
    ariaLabel,
    code = "",
    copyable = false,
    dir = "ltr",
    language = "markup",
    loading_state,
    showLineNumbers = false,
    theme = "system",
    wrapLongLines = false,
    ...others
}: PrismProps) => {
    const { token } = antdTheme.useToken();
    const [copied, setCopied] = useState(false);
    const systemTheme: ResolvedPrismTheme = isDarkColor(token.colorBgBase) ? "dark" : "light";
    const resolvedTheme = theme === "system" ? systemTheme : theme;
    const normalizedLanguage = language.toLowerCase();
    const highlightedCode = useMemo(() => {
        const grammar = PrismJS.languages[normalizedLanguage] || PrismJS.languages.plain;
        return PrismJS.highlight(code, grammar, normalizedLanguage);
    }, [code, normalizedLanguage]);
    const lineCount = useMemo(() => Math.max(code.split("\n").length, 1), [code]);
    const lineNumberDigits = Math.max(String(lineCount).length, 3);
    const prismStyle = {
        ...others.style,
        "--prism-line-number-digits": lineNumberDigits,
    } as React.CSSProperties;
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
            style={prismStyle}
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
