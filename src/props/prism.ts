import React from "react";
import { DashBaseProps } from "props/dash";

export interface PrismProps extends DashBaseProps {
    /** Source code to highlight. */
    code?: string;
    /** Whether to show a button that copies the source code. */
    copyable?: boolean;
    /** Prism grammar name, for example python, javascript, json, css, or markup. */
    language?: string;
    /** Highlight theme. System follows the active document theme and falls back to the browser color-scheme preference. */
    theme?: "light" | "dark" | "system";
    /** Whether long lines wrap inside the code block. */
    wrapLongLines?: boolean;
    /** Whether to display line numbers. */
    showLineNumbers?: boolean;
    /** Accessible label for the highlighted source. */
    ariaLabel?: React.AriaAttributes["aria-label"];
}
