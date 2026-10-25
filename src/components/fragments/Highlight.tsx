import CheckOutlined from "@ant-design/icons/CheckOutlined";
import CopyOutlined from "@ant-design/icons/CopyOutlined";
import { theme as antdTheme } from "antd";
import React, { useEffect, useMemo, useRef, useState } from "react";
import { HighlightProps } from "props/general/Highlight";
import { getLoadingState } from "utils/dash3";
import {
    getHighlightRootStyle,
    HighlightedCode,
    normalizeHighlightLanguage,
    resolveHighlightTheme,
} from "utils/highlight";
import { omit } from "utils/object";
import "./Highlight.css";

/** Syntax highlighter powered by prism-react-renderer. */
const Highlight = ({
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
}: HighlightProps) => {
    const { token } = antdTheme.useToken();
    const [copied, setCopied] = useState(false);
    const copiedResetTimer = useRef<number | undefined>(undefined);
    const mounted = useRef(true);
    const resolvedTheme = useMemo(() => resolveHighlightTheme(theme, token), [theme, token]);
    const normalizedLanguage = normalizeHighlightLanguage(language);
    const lineCount = useMemo(() => Math.max(code.split("\n").length, 1), [code]);
    const lineNumberDigits = Math.max(String(lineCount).length, 3);
    const rootStyle = {
        ...getHighlightRootStyle(token, resolvedTheme.theme, resolvedTheme.followsTokens),
        ...others.style,
        "--highlight-line-number-digits": lineNumberDigits,
    };

    useEffect(() => {
        mounted.current = true;
        return () => {
            mounted.current = false;
            window.clearTimeout(copiedResetTimer.current);
        };
    }, []);

    const copyCode = async () => {
        window.clearTimeout(copiedResetTimer.current);
        setCopied(false);

        try {
            await navigator.clipboard.writeText(code);
        } catch (clipboardError) {
            const textarea = document.createElement("textarea");
            try {
                textarea.value = code;
                textarea.style.position = "fixed";
                textarea.style.opacity = "0";
                document.body.appendChild(textarea);
                textarea.select();
                if (!document.execCommand("copy")) {
                    throw new Error("document.execCommand('copy') returned false");
                }
            } catch (fallbackError) {
                console.error("Failed to copy highlighted code.", { clipboardError, fallbackError });
                return;
            } finally {
                textarea.remove();
            }
        }

        if (!mounted.current) return;
        setCopied(true);
        copiedResetTimer.current = window.setTimeout(() => {
            if (mounted.current) setCopied(false);
        }, 1500);
    };

    return (
        <pre
            {...omit(["setProps", "key"], others)}
            aria-label={ariaLabel}
            className={`dac-highlight language-${normalizedLanguage}${wrapLongLines ? " dac-highlight-wrap" : ""}${others.className ? ` ${others.className}` : ""}`}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            data-copyable={copyable || undefined}
            data-line-numbers={showLineNumbers || undefined}
            data-theme={resolvedTheme.colorScheme}
            data-theme-preference={theme}
            dir={dir}
            style={rootStyle}
        >
            {copyable && (
                <button
                    type="button"
                    className="dac-highlight-copy-button"
                    onClick={copyCode}
                    title={copied ? "Copied" : "Copy code"}
                    aria-label={copied ? "Copied" : "Copy code"}
                >
                    {copied ? <CheckOutlined /> : <CopyOutlined />}
                </button>
            )}
            {showLineNumbers && (
                <span aria-hidden className="dac-highlight-line-numbers">
                    {Array.from({ length: lineCount }, (_, index) => (
                        <span key={index}>{index + 1}</span>
                    ))}
                </span>
            )}
            <HighlightedCode
                code={code}
                language={normalizedLanguage}
                style={{ backgroundColor: "transparent" }}
                theme={resolvedTheme.theme}
            />
        </pre>
    );
};

export default Highlight;
