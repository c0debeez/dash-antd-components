import { XMarkdown } from "@ant-design/x-markdown";
import type { ComponentProps, XMarkdownProps } from "@ant-design/x-markdown";
import "@ant-design/x-markdown/themes/light.css";
import "@ant-design/x-markdown/themes/dark.css";
import { theme as antdTheme } from "antd";
import React, { useMemo } from "react";
import type { MarkdownProps } from "props/extensions/Markdown";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import {
    getHighlightRootStyle,
    HighlightedCode,
    normalizeHighlightLanguage,
    resolveHighlightTheme,
} from "utils/highlight";
import { isDarkColor } from "utils/theme";
import Mermaid from "../extensions/Mermaid";
import "./Highlight.css";
import "./Markdown.css";

type MarkdownThemeStyle = React.CSSProperties & Record<`--${string}`, string | number>;

const MermaidEnabled = React.createContext(true);

const MarkdownDiagram = ({ code }: { code: string }) => {
    const [view, setView] = React.useState<"diagram" | "source">("diagram");
    return <Mermaid code={code} view={view} setProps={({ view }) => setView(view)} />;
};

const MarkdownCode = (props: ComponentProps) => {
    const { block, children, className, lang } = props;
    const mermaid = React.useContext(MermaidEnabled);
    const { token } = antdTheme.useToken();

    if (!block) {
        return <code className={className}>{children}</code>;
    }

    const source = React.Children.toArray(children).join("").replace(/\n$/, "");
    const requestedLanguage = lang || className?.match(/(?:^|\s)language-([^\s]+)/)?.[1];
    const language = normalizeHighlightLanguage(requestedLanguage);
    if (mermaid && language === "mermaid" && props.streamStatus === "done" && source.trim()) {
        return <MarkdownDiagram code={source} />;
    }
    const resolvedTheme = resolveHighlightTheme("system", token);

    return (
        <HighlightedCode
            className="dac-highlight dac-markdown-code"
            code={source}
            language={language}
            style={getHighlightRootStyle(token, resolvedTheme.theme, true)}
            theme={resolvedTheme.theme}
        />
    );
};

const splitWildcardAttributes = (props: Record<string, unknown>) => {
    const attributes: Record<string, unknown> = {};
    const markdownProps: Record<string, unknown> = {};

    Object.entries(props).forEach(([name, value]) => {
        if (name.startsWith("aria-") || name.startsWith("data-")) {
            attributes[name] = value;
        } else {
            markdownProps[name] = value;
        }
    });

    return { attributes, markdownProps };
};

const Markdown = (props: MarkdownProps) => {
    const { token } = antdTheme.useToken();
    const {
        ariaLabel,
        children,
        components,
        config,
        content,
        dir,
        hidden,
        id,
        key: _key,
        lang,
        loading_state,
        mermaid = true,
        role,
        streaming,
        tabIndex,
        ...markdownProps
    } = props;
    void _key;

    const { attributes, markdownProps: resolvedMarkdownProps } = splitWildcardAttributes(
        markdownProps as Record<string, unknown>
    );
    const functionContext = useMemo(() => ({ props }), [props]);
    const resolvedComponents = useMemo(
        () => resolveProp(components, functionContext) as XMarkdownProps["components"],
        [components, functionContext]
    );
    const mergedComponents = useMemo(() => ({ code: MarkdownCode, ...resolvedComponents }), [resolvedComponents]);
    const resolvedConfig = useMemo(
        () => resolveProp(config, functionContext) as XMarkdownProps["config"],
        [config, functionContext]
    );
    const resolvedStreaming = useMemo(
        () => resolveProp(streaming, functionContext) as XMarkdownProps["streaming"],
        [streaming, functionContext]
    );
    const sourceClassName = String(resolvedMarkdownProps.className || "");
    const autoTheme = sourceClassName.split(/\s+/).includes("x-markdown-auto-theme");
    const tokenDark = isDarkColor(token.colorBgBase);
    const explicitTheme = /\bx-markdown-(?:light|dark)\b/.test(sourceClassName);
    const followsTokenTheme = autoTheme || !explicitTheme;
    const cleanedClassName = (
        autoTheme ? sourceClassName.replace(/\bx-markdown-(?:auto-theme|light|dark)\b/g, "") : sourceClassName
    )
        .replace(/\s+/g, " ")
        .trim();
    const resolvedClassName = followsTokenTheme
        ? `${cleanedClassName} ${tokenDark ? "x-markdown-dark" : "x-markdown-light"}`.trim()
        : cleanedClassName;
    const themeStyle = useMemo<MarkdownThemeStyle>(
        () => ({
            ...(followsTokenTheme
                ? {
                      "--font-size": `${token.fontSize}px`,
                      "--primary-color": token.colorLink,
                      "--primary-color-hover": token.colorLinkHover,
                      "--heading-color": token.colorTextHeading,
                      "--text-color": token.colorText,
                      "--border-color": token.colorBorderSecondary,
                      "--line-color": token.colorSplit,
                      "--light-bg": token.colorFillTertiary,
                      "--dark-bg": token.colorFillTertiary,
                      "--table-head-bg": token.colorFillAlter,
                      "--table-body-bg": token.colorBgContainer,
                      "--cite-bg": token.colorFillSecondary,
                      "--cite-hover-bg": token.colorFill,
                      "--border-radius-middle": `${token.borderRadius}px`,
                      "--border-radius-small": `${token.borderRadiusSM}px`,
                      "--xmd-tail-color": token.colorText,
                  }
                : {}),
            ...((resolvedMarkdownProps.style as React.CSSProperties | undefined) || {}),
        }),
        [followsTokenTheme, resolvedMarkdownProps.style, token]
    );

    return (
        <div
            {...(attributes as React.HTMLAttributes<HTMLDivElement>)}
            id={id}
            aria-label={ariaLabel}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            dir={dir}
            hidden={hidden}
            lang={lang}
            role={role}
            tabIndex={tabIndex}
        >
            <MermaidEnabled.Provider value={mermaid}>
                <XMarkdown
                    {...(resolvedMarkdownProps as XMarkdownProps)}
                    components={mergedComponents}
                    className={resolvedClassName || undefined}
                    config={resolvedConfig}
                    content={content}
                    style={themeStyle}
                    streaming={resolvedStreaming}
                >
                    {children}
                </XMarkdown>
            </MermaidEnabled.Provider>
        </div>
    );
};

export default Markdown;
