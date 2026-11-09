/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import { DashBaseProps, PersistenceProps } from "props/shared/dash";
import type { DirectionType } from "antd/es/config-provider";
import type { GetProps } from "antd";
import type AntdTypography from "antd/es/typography";
import { CommonProps, FunctionProps } from "props/shared/common";

type TypographyBaseType = NonNullable<GetProps<typeof AntdTypography.Text>["type"]>;

export interface AutoSizeType {
    minRows?: number;
    maxRows?: number;
}

export type TypographyFunctionProps = FunctionProps;

export interface TypographySemanticClassNames {
    root?: string;
    actions?: string;
    action?: string;
    textarea?: string;
}

export interface TypographySemanticStyles {
    root?: React.CSSProperties;
    actions?: React.CSSProperties;
    action?: React.CSSProperties;
    textarea?: React.CSSProperties;
}

export interface TypographyProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Set the direction of typography */
    direction?: DirectionType;
    /** HTML element rendered by the Typography root */
    component?: string;
    /** Semantic DOM class names, or a named function reference */
    classNames?: Record<string, any> | TypographyFunctionProps;
    /** Semantic DOM inline styles, or a named function reference */
    styles?: Record<string, any> | TypographyFunctionProps;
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
    /** Set tabIndex of the edit button */
    tabIndex?: number;
}

export interface EllipsisConfig {
    /** Max rows of content */
    rows?: number;
    /** Whether to be expandable */
    expandable?: boolean | "collapsible";
    /** Suffix of ellipsis content */
    suffix?: string;
    /** Custom expand/collapse description or a named render function. */
    symbol?: React.ReactNode | TypographyFunctionProps;
    /** Default expand or collapse */
    defaultExpanded?: boolean;
    /** Expand or Collapse */
    expanded?: boolean;
    /** Show tooltip when ellipsis. Accepts content or an Ant Design Tooltip configuration object. */
    tooltip?: React.ReactNode | Record<string, any>;
}

export interface CopyConfig {
    /** The text to copy */
    text?: string | TypographyFunctionProps;
    /** Custom copy icon: [copyIcon, copiedIcon] */
    icon?: React.ReactNode[];
    /** Custom tooltip text, hide when it is false */
    tooltips?: React.ReactNode;
    /** The Mime Type of the text */
    format?: "text/plain" | "text/html";
    /** Set tabIndex of the copy button */
    tabIndex?: number;
}

export interface TypographyActionsConfig {
    /** Placement of typography actions. */
    placement?: "start" | "end";
}

export interface BlockProps extends TypographyProps, PersistenceProps {
    /** Animate a text shimmer. Duration is seconds, or [motionTime, waitTime]. */
    shimmer?: boolean | { duration?: number | [number, number] };
    /** The children of this component */
    children?: React.ReactNode;
    /** Set the title of typography. */
    title?: string;
    /** If editable. Can control edit state when is object. */
    editable?:
        | boolean
        | {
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
              autoSize?: boolean | { minRows?: number; maxRows?: number };
              /** Edit mode trigger - icon, text or both */
              triggerType?: ("icon" | "text")[];
              /** Custom "enter" icon in the edit field */
              enterIcon?: React.ReactNode;
              /** Set tabIndex of the edit button */
              tabIndex?: number;
          };
    /** Whether to be copyable, customize it via setting an object. */
    copyable?:
        | boolean
        | {
              /** The text to copy */
              text?: string | TypographyFunctionProps;
              /** Custom copy icon: [copyIcon, copiedIcon] */
              icon?: React.ReactNode[];
              /** Custom tooltip text, hide when it is false */
              tooltips?: React.ReactNode;
              /** The Mime Type of the text */
              format?: "text/plain" | "text/html";
              /** Set tabIndex of the copy button */
              tabIndex?: number;
          };
    /** Typography action placement config. */
    actions?: TypographyActionsConfig;
    /** Content type */
    type?: TypographyBaseType;
    /** Disabled content */
    disabled?: boolean;
    /** Display ellipsis when text overflows, can configure rows and expandable by using object. */
    ellipsis?:
        | boolean
        | {
              /** Max rows of content */
              rows?: number;
              /** Whether to be expandable */
              expandable?: boolean | "collapsible";
              /** Suffix of ellipsis content */
              suffix?: string;
              /** Custom expand/collapse description or a named render function. */
              symbol?: React.ReactNode | TypographyFunctionProps;
              /** Default expand or collapse */
              defaultExpanded?: boolean;
              /** Expand or Collapse */
              expanded?: boolean;
              /** Show tooltip when ellipsis. Accepts content or an Ant Design Tooltip configuration object. */
              tooltip?: React.ReactNode | Record<string, any>;
          };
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
    /** Number of times the content has been copied. Read-only. */
    n_copy?: number;
    /** Whether the component is currently being edited. Read-only. */
    editing?: boolean;
    /** Whether the content is currently visually truncated by ellipsis. */
    ellipsisVisible?: boolean;
    /** Current text emitted after editing is committed. */
    editableText?: string;
    /** Current expanded state emitted when expandable ellipsis changes. */
    ellipsisExpanded?: boolean;
}

export interface TitleProps extends Omit<BlockProps, "strong" | "keyboard"> {
    /** Set content importance. Match with h1, h2, h3, h4, h5 */
    level?: 1 | 2 | 3 | 4 | 5;
}

export interface TextProps extends Omit<BlockProps, "ellipsisExpanded"> {
    /** Display ellipsis when text overflows, can't configure expandable、rows and onExpand by using object. Diff with Typography.Paragraph, Text do not have 100% width style which means it will fix width on the first ellipsis. If you want to have responsive ellipsis, please set width manually. */
    ellipsis?:
        | boolean
        | {
              /** Suffix of ellipsis content */
              suffix?: string;
              /** Custom expand/collapse description or a named render function. */
              symbol?: React.ReactNode | TypographyFunctionProps;
              /** Default expand or collapse */
              defaultExpanded?: boolean;
              /** Expand or Collapse */
              expanded?: boolean;
              /** Show tooltip when ellipsis. Accepts content or an Ant Design Tooltip configuration object. */
              tooltip?: React.ReactNode | Record<string, any>;
          };
}

export interface LinkProps extends Omit<BlockProps, "ellipsisExpanded" | "ellipsisVisible"> {
    /** Display ellipsis when text overflows, can't configure expandable、rows and onExpand by using object. Diff with Typography.Paragraph, Text do not have 100% width style which means it will fix width on the first ellipsis. If you want to have responsive ellipsis, please set width manually. */
    ellipsis?: boolean;
    /** Set the target of hyperlink */
    href?: string;
    /** Same as target attribute of 'a', works when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Whether to refresh the page when navigating */
    refresh?: boolean;
}
