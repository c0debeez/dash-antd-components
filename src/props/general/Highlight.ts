import React from "react";
import { DashBaseProps } from "props/shared/dash";

export interface HighlightProps extends DashBaseProps {
    /** Source code to highlight. */
    code?: string;
    /** Whether to show a button that copies the source code. */
    copyable?: boolean;
    /** Supported language grammar. Unsupported values fall back to plain text. */
    language?:
        | "plain"
        | "markup"
        | "markdown"
        | "mermaid"
        | "css"
        | "javascript"
        | "typescript"
        | "jsx"
        | "tsx"
        | "json"
        | "bash"
        | "python";
    /** Highlight theme. System follows the current Ant Design ConfigProvider theme. Default: system */
    theme?:
        | "system"
        | "light"
        | "dark"
        | "dracula"
        | "duotoneDark"
        | "duotoneLight"
        | "github"
        | "gruvboxMaterialDark"
        | "gruvboxMaterialLight"
        | "jettwaveDark"
        | "jettwaveLight"
        | "nightOwl"
        | "nightOwlLight"
        | "oceanicNext"
        | "okaidia"
        | "oneDark"
        | "oneLight"
        | "palenight"
        | "shadesOfPurple"
        | "synthwave84"
        | "ultramin"
        | "vsDark"
        | "vsLight";
    /** Whether long lines wrap inside the code block. */
    wrapLongLines?: boolean;
    /** Whether to display line numbers. */
    showLineNumbers?: boolean;
    /** Accessible label for the highlighted source. */
    ariaLabel?: React.AriaAttributes["aria-label"];
}
