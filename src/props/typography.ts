import React from "react";
import { DashBaseProps } from "props/dash";
import type { DirectionType } from "antd/es/config-provider";
import type { BaseType } from "antd/es/typography/Base";
import type { AutoSizeType } from "rc-textarea";
import type { TooltipProps } from "antd/es/tooltip";
import { CommonProps } from "props/common";

export interface TypographyProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Set the direction of typography */
    direction?: DirectionType;
}

export interface EditConfig {
    /** Edit text, specify the editing content instead of using the children implicitly */
    text?: string;
    /** Whether to be editable */
    editing?: boolean;
    /** Custom editable icon */
    icon?: React.ReactNode;
    /** Custom tooltip text, hide when it is false */
    tooltip?: React.ReactNode;
    /** maxLength attribute of textarea */
    maxLength?: number;
    /** autoSize attribute of textarea */
    autoSize?: boolean | AutoSizeType;
    /** Edit mode trigger - icon, text or both (not specifying icon as trigger hides it) */
    triggerType?: ("icon" | "text")[];
    /** Custom "enter" icon in the edit field (passing null removes the icon) */
    enterIcon?: React.ReactNode;
}

export interface EllipsisConfig {
    /** Max rows of content */
    rows?: number;
    /** Whether to be expandable */
    expandable?: boolean | "collapsible";
    /** Suffix of ellipsis content */
    suffix?: string;
    /** Custom description of ellipsis */
    symbol?: React.ReactNode | ((expanded: boolean) => React.ReactNode);
    /** Default expand or collapse */
    defaultExpanded?: boolean;
    /** Expand or Collapse */
    expanded?: boolean;
    /** Show tooltip when ellipsis */
    tooltip?: React.ReactNode | TooltipProps;
}

export interface CopyConfig {
    /** The text to copy */
    text?: string | (() => string | Promise<string>);
    /** Custom copy icon: [copyIcon, copiedIcon] */
    icon?: React.ReactNode;
    /** Custom tooltip text, hide when it is false */
    tooltips?: React.ReactNode;
    /** The Mime Type of the text */
    format?: "text/plain" | "text/html";
}

export interface BlockProps extends TypographyProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Set the title of typography. */
    title?: string;
    /** If editable. Can control edit state when is object. */
    editable?: boolean | EditConfig;
    /** Whether to be copyable, customize it via setting an object. */
    copyable?: boolean | CopyConfig;
    /** Content type */
    type?: BaseType;
    /** Disabled content */
    disabled?: boolean;
    /** Display ellipsis when text overflows, can configure rows and expandable by using object. */
    ellipsis?: boolean | EllipsisConfig;
    /** code style */
    code?: boolean;
    /** Marked style */
    mark?: boolean;
    /** Underlined style */
    underline?: boolean;
    /** Deleted line style */
    delete?: boolean;
    /** Bold style */
    strong?: boolean;
    /** Keyboard style */
    keyboard?: boolean;
    /** Italic style */
    italic?: boolean;
    /** An integer that represents the number of times that this element has been clicked. */
    n_clicks?: number;
}

export interface TitleProps extends BlockProps {
    /** Set content importance. Match with h1, h2, h3, h4, h5 */
    level?: 1 | 2 | 3 | 4 | 5;
}

export interface TextProps extends BlockProps {
    /** Display ellipsis when text overflows, can't configure expandable、rows and onExpand by using object. Diff with Typography.Paragraph, Text do not have 100% width style which means it will fix width on the first ellipsis. If you want to have responsive ellipsis, please set width manually. */
    ellipsis?: boolean | Omit<EllipsisConfig, "expandable" | "rows" | "onExpand">;
}

export interface LinkProps extends BlockProps {
    /** Display ellipsis when text overflows, can't configure expandable、rows and onExpand by using object. Diff with Typography.Paragraph, Text do not have 100% width style which means it will fix width on the first ellipsis. If you want to have responsive ellipsis, please set width manually. */
    ellipsis?: boolean;
    /** Set the target of hyperlink */
    href?: string;
    /** Same as target attribute of 'a', works when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Whether to refresh the page when navigating */
    refresh?: boolean;
}
