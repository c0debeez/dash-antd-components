import React from "react";
import { SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface BadgeProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** Ant Design color configuration. */
    color?: string;
    /** Ant Design count configuration. */
    count?: React.ReactNode;
    /** Ant Design dot configuration. */
    dot?: boolean;
    /** Ant Design offset configuration. */
    offset?: Array<number | string>;
    /** Ant Design overflowCount configuration. */
    overflowCount?: number;
    /** Ant Design scrollNumberPrefixCls configuration. */
    scrollNumberPrefixCls?: string;
    /** Ant Design showZero configuration. */
    showZero?: boolean;
    /** Component size. */
    size?: "small" | "medium";
    /** Component status. */
    status?: "success" | "processing" | "default" | "error" | "warning";
    /** Ant Design text configuration. */
    text?: React.ReactNode;
    /** Title content. */
    title?: string | false | null;
}
