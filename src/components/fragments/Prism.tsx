import CheckOutlined from "@ant-design/icons/CheckOutlined";
import CopyOutlined from "@ant-design/icons/CopyOutlined";
import { theme as antdTheme } from "antd";
import React, { useMemo, useState } from "react";
import { PrismProps } from "props/general/Prism";
import { getLoadingState } from "utils/dash3";
import { omit } from "utils/object";
import { highlightCode } from "utils/prism";
import { isDarkColor } from "utils/theme";
import "./Prism.css";

type ResolvedPrismTheme = "light" | "dark";
type PrismStyle = React.CSSProperties & Record<`--${string}`, string | number>;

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
    const highlighted = useMemo(() => highlightCode(code, language), [code, language]);
    const lineCount = useMemo(() => Math.max(code.split("\n").length, 1), [code]);
    const lineNumberDigits = Math.max(String(lineCount).length, 3);
    const prismStyle: PrismStyle = {
        ...(theme === "system" ? { "--prism-bg": token.colorBgContainer } : {}),
        ...others.style,
        "--prism-line-number-digits": lineNumberDigits,
    };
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
            className={`dac-prism language-${highlighted.language}${wrapLongLines ? " dac-prism-wrap" : ""}${others.className ? ` ${others.className}` : ""}`}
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
                    title={copied ? "Copied" : "Copy code"}
                    aria-label={copied ? "Copied" : "Copy code"}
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
            <code
                className={`language-${highlighted.language}`}
                dangerouslySetInnerHTML={{ __html: highlighted.html }}
            />
        </pre>
    );
};

export default Prism;
