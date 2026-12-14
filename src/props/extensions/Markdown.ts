import type React from "react";
import type { FunctionProps } from "props/shared/compound";
import type { DashBaseProps, DashStyle } from "props/shared/dash";

export type MarkdownDefaultStyleTag = "p" | "ul" | "ol" | "li" | "pre" | "code" | "table" | "th" | "td" | "img" | "hr";

export interface MarkdownAnimationConfig {
    /** Fade-in duration in milliseconds. Default: 200 */
    fadeDuration?: number;
    /** CSS easing function used by the streaming animation. Default: ease-in-out */
    easing?: string;
}

export interface MarkdownTailConfig {
    /** Content displayed by the streaming tail. Default: ▋ */
    content?: string;
    /** Named component function registered below window.dashAntdFunctions. Takes precedence over content. */
    component?: FunctionProps;
}

export interface MarkdownStreamingConfig {
    /** Whether more content chunks are expected. Default: false */
    hasNextChunk?: boolean;
    /** Whether block elements use a fade-in animation. Default: false */
    enableAnimation?: boolean;
    /** Streaming text animation configuration. Default: { fadeDuration: 200, easing: ease-in-out } */
    animationConfig?: MarkdownAnimationConfig;
    /** Whether to show a streaming tail, or its custom configuration. Default: false */
    tail?: boolean | MarkdownTailConfig;
    /** Custom tags used for incomplete Markdown tokens while streaming. Default: {} */
    incompleteMarkdownComponentMap?: Record<string, string>;
}

export interface MarkdownProps extends DashBaseProps {
    /** Markdown content. Alias for content. */
    children?: string;
    /** Markdown content to render. */
    content?: string;
    /** Render closed Mermaid fences as diagrams. Set false for highlighted source only. Default: true */
    mermaid?: boolean;
    /** HTML tag replacements. Values may be intrinsic tag names or named component functions. */
    components?: Record<string, string | FunctionProps>;
    /** Streaming rendering configuration. */
    streaming?: MarkdownStreamingConfig;
    /** Marked configuration. Nested JavaScript functions use named function references. */
    config?: Record<string, unknown> | FunctionProps;
    /** Additional class name applied to the XMarkdown root. */
    rootClassName?: string;
    /** Class name applied to the XMarkdown root. */
    className?: string;
    /** HTML tag used for paragraphs. Default: p */
    paragraphTag?: string;
    /** Inline style applied to the XMarkdown root. */
    style?: DashStyle;
    /** CSS class name prefix. */
    prefixCls?: string;
    /** Whether links open in a new browser tab. Default: false */
    openLinksInNewTab?: boolean;
    /** DOMPurify configuration used when sanitizing rendered HTML. */
    dompurifyConfig?: Record<string, unknown>;
    /** Whether blank-line paragraph breaks inside custom tags are protected. Default: false */
    protectCustomTagNewlines?: boolean;
    /** Whether block Markdown parsing is disabled inside custom tags. Default: false */
    disableCustomTagBlockMarkdown?: boolean;
    /** Whether raw HTML is escaped and displayed as text. Default: false */
    escapeRawHtml?: boolean;
    /** Whether to display the XMarkdown debug panel. Default: false */
    debug?: boolean;
    /** Disable all or selected built-in tag styles. Default: false */
    disableDefaultStyles?: boolean | MarkdownDefaultStyleTag[];
    /** Accessible label applied to the Dash wrapper element. */
    ariaLabel?: React.AriaAttributes["aria-label"];
}
