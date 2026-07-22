import { DashBaseProps } from "props/dash";
import React from "react";
import type {
    ButtonProps as AntdButtonProps,
    FloatButtonProps as AntdFloatButtonProps,
    FloatButtonGroupProps as AntdFloatButtonGroupProps,
} from "antd";
import { CommonProps } from "props/common";

export interface FunctionReference {
    /** Safe own-property path under window.dashAntdFunctions, for example "button.safeNotify". Prototype-chain and accessor paths are rejected. */
    function: string;
    /** JSON-safe options passed to the JavaScript function. */
    options?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export type ButtonPresetColor =
    | "blue"
    | "purple"
    | "cyan"
    | "green"
    | "magenta"
    | "pink"
    | "red"
    | "orange"
    | "yellow"
    | "volcano"
    | "geekblue"
    | "lime"
    | "gold";

export type ButtonColor = "default" | "primary" | "danger" | ButtonPresetColor;
export type ButtonShape = "default" | "circle" | "round";
export type ButtonSize = "small" | "medium" | "large";
export type ButtonVariant = "outlined" | "dashed" | "solid" | "filled" | "text" | "link";
export type ButtonSemanticDOM = "root" | "icon" | "content";
export type ButtonClassNames = Partial<Record<ButtonSemanticDOM, string>> | FunctionReference;
export type ButtonStyles = Partial<Record<ButtonSemanticDOM, Record<string, unknown>>> | FunctionReference;

export interface ButtonConfigProps {
    /** Class name applied to every Button under this provider. */
    className?: string;
    /** Inline style applied to every Button under this provider. */
    style?: Record<string, unknown>;
    /** Semantic DOM class names or a named function reference. */
    classNames?: ButtonClassNames;
    /** Semantic DOM styles or a named function reference. */
    styles?: ButtonStyles;
    /** Whether to insert a space between two Chinese characters. */
    autoInsertSpace?: boolean;
    /** Global Button color. */
    color?: ButtonColor;
    /** Global Button shape. */
    shape?: ButtonShape;
    /** Global Button variant. */
    variant?: ButtonVariant;
    /** Loading icon used by Buttons under this provider. */
    loadingIcon?: React.ReactNode;
}

export interface FloatButtonBadgeProps {
    /** Number or content to show in the badge. */
    count?: React.ReactNode;
    /** Whether to show the badge when count is zero. */
    showZero?: boolean;
    /** Maximum count to display before using the overflow suffix. */
    overflowCount?: number;
    /** Whether to show a dot instead of the count. */
    dot?: boolean;
    /** Badge color. */
    color?: string;
    /** Badge size. */
    size?: "default" | "small";
    /** Badge offset as [horizontal, vertical]. */
    offset?: [number | string, number | string];
    /** Scroll number prefix class. */
    scrollNumberPrefixCls?: string;
    /** Semantic DOM class names for the badge. */
    classNames?: Record<string, string>;
    /** Semantic DOM styles for the badge. */
    styles?: Record<string, Record<string, unknown>>;
}

export interface ButtonProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Set false to remove space between two Chinese characters. Default: true */
    autoInsertSpace?: boolean;
    /** Option to fit button width to its parent width. Default: false */
    block?: boolean;
    /** Customize class for each semantic structure inside the component. Supports object or function reference. */
    classNames?: ButtonClassNames;
    /** Set the button color. Defaults to primary when variant is solid. */
    color?: ButtonColor;
    /** Set the danger status of button. Will follow color if provided. Default: false */
    danger?: boolean;
    /** If true, the button will be disabled. Default: false */
    disabled?: boolean;
    /** Make background transparent and invert text and border colors. Default: false */
    ghost?: boolean;
    /** Redirect url of link button. */
    href?: string;
    /** Set the original html type of button. Default: button. See https://developer.mozilla.org/en-US/docs/Web/HTML/Element/button#type.*/
    htmlType?: AntdButtonProps["htmlType"];
    /** Set the icon component of button. */
    icon?: React.ReactNode;
    /** Set the icon position. Default: start */
    iconPlacement?: "start" | "end";
    /** Deprecated. Set the icon position of button, please use iconPlacement instead. */
    iconPosition?: "start" | "end";
    /** Set the loading status of button. Default: false */
    loading?: boolean | { delay?: number; icon?: React.ReactNode };
    /** Set the button shape. Default: default */
    shape?: ButtonShape;
    /** Set the button size. Default: medium */
    size?: ButtonSize;
    /** Semantic DOM style. Supports object or function reference. */
    styles?: ButtonStyles;
    /** Same as target attribute of 'a', works when href is specified. */
    target?: string;
    /** Set button type. Will follow variant & color if provided. Default: default */
    type?: AntdButtonProps["type"];
    /** Set the button variant. */
    variant?: ButtonVariant;
    /** An integer that represents the number of times that this element has been clicked. */
    n_clicks?: number;
    /** Debounce property for the onClick event. If boolean true, uses default 300ms debounce time. If number, uses the provided number as debounce time in milliseconds. */
    debounce?: boolean | number;
    /** Named JavaScript function reference for the click event. The function is resolved from window.dashAntdFunctions and receives (payload, options, context). */
    onClick?: FunctionReference;
}

export interface FloatButtonProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The icon component of button */
    icon?: React.ReactNode;
    /** Customize class for each semantic structure inside the component. */
    classNames?: AntdFloatButtonProps["classNames"];
    /** Text and other */
    content?: React.ReactNode;
    /** Deprecated. Please use content instead. */
    description?: React.ReactNode;
    /** The text show in the tooltip */
    tooltip?: React.ReactNode;
    /** Set button type */
    type?: AntdFloatButtonProps["type"];
    /** Set button shape */
    shape?: AntdFloatButtonProps["shape"];
    /** Customize inline style for each semantic structure inside the component. */
    styles?: AntdFloatButtonProps["styles"];
    /** Set the target of hyperlink */
    href?: string;
    /** Same as target attribute of 'a', works when href is specified. */
    target?: React.HTMLAttributeAnchorTarget;
    /** Set the original html type of button. See https://developer.mozilla.org/en-US/docs/Web/HTML/Element/button#type.*/
    htmlType?: AntdButtonProps["htmlType"];
    /** Whether the button is disabled */
    disabled?: boolean;
    /** Attach Badge to FloatButton. Status and other props related are not supported */
    badge?: FloatButtonBadgeProps;
    /** An integer that represents the number of times that this element has been clicked */
    n_clicks?: number;
    /** Debounce property for the onClick event. If boolean true, uses default 300ms debounce time. If number, uses the provided number as debounce time in milliseconds. */
    debounce?: boolean | number;
}

export interface FloatButtonGroupProps extends Omit<FloatButtonProps, "icon"> {
    /** Whether the menu is visible or not, use it with trigger */
    open?: boolean;
    /** Customize close button icon */
    closeIcon?: React.ReactNode;
    /** Customize menu animation placement */
    placement?: "top" | "left" | "right" | "bottom";
    /** Set button shape of children */
    shape?: AntdFloatButtonProps["shape"];
    /** Which action can trigger menu open/close */
    trigger?: AntdFloatButtonGroupProps["trigger"];
}

export interface BackTopProps extends Omit<FloatButtonProps, "target">, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The BackTop button will not show until the scroll height reaches this value */
    visibilityHeight?: number;
    /** Specifies the scrollable area dom node, use querySelector to locate instead. */
    target?: string;
    /** Time to return to top（ms）*/
    duration?: number;
}
