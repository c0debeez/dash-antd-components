import { XMarkdown } from "@ant-design/x-markdown";
import type { ComponentProps, XMarkdownProps } from "@ant-design/x-markdown";
import "@ant-design/x-markdown/themes/light.css";
import "@ant-design/x-markdown/themes/dark.css";
import PrismJS from "prismjs";
import "prismjs/components/prism-bash";
import "prismjs/components/prism-css";
import "prismjs/components/prism-javascript";
import "prismjs/components/prism-json";
import "prismjs/components/prism-jsx";
import "prismjs/components/prism-markup";
import "prismjs/components/prism-python";
import "prismjs/components/prism-tsx";
import "prismjs/components/prism-typescript";
import React, { useEffect, useMemo, useState } from "react";
import type { MarkdownProps } from "props/markdown";
import { getLoadingState } from "utils/dash3";
import { resolveProp } from "utils/funcs";
import "./Prism.css";
import "./Markdown.css";

const LANGUAGE_ALIASES: Record<string, string> = {
    html: "markup",
    js: "javascript",
    py: "python",
    shell: "bash",
    sh: "bash",
    ts: "typescript",
};

const MarkdownCode = (props: ComponentProps) => {
    const { block, children, className, lang } = props;

    if (!block) {
        return <code className={className}>{children}</code>;
    }

    const source = React.Children.toArray(children).join("").replace(/\n$/, "");
    const requestedLanguage = (lang || className?.match(/(?:^|\s)language-([^\s]+)/)?.[1] || "plain")
        .split(/\s+/, 1)[0]
        .toLowerCase();
    const language = LANGUAGE_ALIASES[requestedLanguage] || requestedLanguage;
    const grammar = PrismJS.languages[language] || PrismJS.languages.plain;
    const highlightedCode = PrismJS.highlight(source, grammar, language);

    return (
        <code
            className={`dac-prism dac-markdown-code language-${language}`}
            dangerouslySetInnerHTML={{ __html: highlightedCode }}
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
    const [rootDark, setRootDark] = useState(() => document.documentElement.classList.contains("dark"));

    useEffect(() => {
        if (!autoTheme) return undefined;
        const root = document.documentElement;
        const syncTheme = () => setRootDark(root.classList.contains("dark"));
        syncTheme();
        const observer = new MutationObserver(syncTheme);
        observer.observe(root, { attributes: true, attributeFilter: ["class"] });
        return () => observer.disconnect();
    }, [autoTheme]);

    const resolvedClassName = autoTheme
        ? sourceClassName
              .replace(/\bx-markdown-(?:light|dark)\b/g, "")
              .replace(/\s+/g, " ")
              .trim()
              .concat(rootDark ? " x-markdown-dark" : " x-markdown-light")
              .trim()
        : sourceClassName;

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
            <XMarkdown
                {...(resolvedMarkdownProps as XMarkdownProps)}
                components={mergedComponents}
                className={resolvedClassName || undefined}
                config={resolvedConfig}
                content={content}
                streaming={resolvedStreaming}
            >
                {children}
            </XMarkdown>
        </div>
    );
};

export default Markdown;
