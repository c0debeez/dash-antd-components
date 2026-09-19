import React from "react";
import { DashBaseProps } from "props/shared/dash";
import type { PrismLanguage } from "utils/prism";

export interface PrismProps extends DashBaseProps {
    /** Source code to highlight. */
    code?: string;
    /** Whether to show a button that copies the source code. */
    copyable?: boolean;
    /** Registered Prism grammar. Unsupported values fall back to plain text. */
    language?: PrismLanguage;
    /** Highlight theme. System follows the current Ant Design ConfigProvider theme. Default: system */
    theme?: "light" | "dark" | "system";
    /** Whether long lines wrap inside the code block. */
    wrapLongLines?: boolean;
    /** Whether to display line numbers. */
    showLineNumbers?: boolean;
    /** Accessible label for the highlighted source. */
    ariaLabel?: React.AriaAttributes["aria-label"];
}
