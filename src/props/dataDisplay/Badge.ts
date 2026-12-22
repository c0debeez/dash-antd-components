import React from "react";
import { ChildrenProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface BadgeProps extends DataDisplayBaseProps, ChildrenProps, SemanticDOMProps {
    /** Customize Badge dot color */
    color?: string;
    /** Number to show in badge */
    count?: React.ReactNode;
    /** Whether to display a red dot instead of count */
    dot?: boolean;
    /** Set offset of the badge dot */
    offset?: Array<number | string>;
    /** Max count to show */
    overflowCount?: number;
    /** CSS class prefix for the count display */
    scrollNumberPrefixCls?: string;
    /** Whether to show badge when count is zero */
    showZero?: boolean;
    /** Component size. */
    size?: "small" | "medium";
    /** Component status. */
    status?: "success" | "processing" | "default" | "error" | "warning";
    /** If status is set, text sets the display text of the status dot */
    text?: React.ReactNode;
    /** Title content. */
    title?: string | false | null;
}
